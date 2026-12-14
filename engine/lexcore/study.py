"""Portable, stateless vocabulary material. Preserve the source of each prompt."""
import re

from .explanations import circular
from .comparison import select
from .ranking import tokens
from .study_prompts import PROMPTS
from .vocabulary import example_forms
from .usage import guidance

PREPOSITIONS = set("about against at by for from in into of on over through to toward towards under with without".split())


def passage(db, word, sense):
    """Mask every occurrence, retaining the exact matched forms and source."""
    forms = example_forms(db, {"key": word, "groups": [{"senses": [sense]}]})
    pattern = re.compile(r"(?<![\w-])" + r"\s+".join(
        "(?:" + "|".join(map(re.escape, alternatives)) + ")" for alternatives in forms
    ) + r"(?![\w-])", re.I)
    patterns = {}
    prompt = None
    for line in sense["examples"]:
        if len(line) > 160 or re.search(r"\[|…|\.\.\.|\n|ſ", line):
            continue
        matches = list(pattern.finditer(line))
        if not matches:
            continue
        if sense["exampleSources"][line] != "lexcore-ai":
            for match in matches:
                following = re.match(r"\s+([a-z]+)\b", line[match.end():].lower())
                if following and following[1] in PREPOSITIONS:
                    patterns.setdefault(word + " " + following[1], line)
        if (prompt is None and 4 <= len(line.split()) <= 26
                and line.rstrip('”"').endswith((".", "!", "?"))):
            prompt = dict(text=pattern.sub("____", line), answers=[m[0] for m in matches],
                          source=sense["exampleSources"][line], sentence=line)
    # A dedicated study question stays stable when display examples change.
    dedicated = PROMPTS.get(sense.get("id"))
    if dedicated and dedicated[0] == word:
        line = dedicated[1]
        matches = list(pattern.finditer(line))
        if len(matches) == 1 and matches[0][0].casefold() == word:
            prompt = dict(text=pattern.sub("____", line), answers=[matches[0][0]],
                          source="lexcore-ai", sentence=line)
    return prompt, [{"pattern": k, "example": v} for k, v in patterns.items()]


def alternatives(engine, word, pos, sense):
    """Compare a linked reading, never blindly take a synonym's first sense."""
    found = []
    seen = set()
    for label in (sense["synonyms"] + sense.get("peers", []))[:10]:
        term = sense["relationTargets"].get(label, label).casefold()
        if term in seen or term == word:
            continue
        seen.add(term)
        # A missing comparison is not a spelling request. Avoid the fuzzy index.
        if not engine.db.execute("select 1 from entries where key=? limit 1", (term,)).fetchone():
            continue
        other = engine.lookup(term, pos=pos, exact=True, example_limit=1)
        if other.get("key") != term:
            continue
        readings = [s for group in other["groups"] for s in group["senses"]]
        best = select(word, sense, term, readings)
        if best is None:
            continue
        found.append(dict(word=term, senseId=best["id"], definition=best["definition"],
                          tags=best["tags"], usageLabels=best["usageLabels"], examples=best["examples"],
                          exampleSources=best["exampleSources"], source=best["source"]))
        if len(found) == 3:
            break
    return found


def recall(word, sense, forms):
    """A definition cue stays tied to the selected sense even without an example."""
    reading = sense.get("reference", sense)
    terms = [re.escape(t) for t in [word, *forms, reading.get("word"), sense.get("sourceSpelling")] if t]
    pattern = re.compile(r"(?<!\w)(?:" + "|".join(terms) + r")(?!\w)", re.I)
    text, source = reading.get("displayDefinition") or reading["definition"], reading["source"]
    aid = sense.get("explanation")
    if (aid and reading is sense
            and (circular(word, text) or text.lower().startswith(("synonym of ", "alternative form of ")))
            and not circular(word, aid["text"]) and not pattern.search(aid["text"])):
        text, source = aid["text"], aid["source"]
    text = pattern.sub("____", text)
    informative = tokens(text) - {"one", "work", "act", "form", "the", "who", "which"}
    if not informative or sense.get("inflection") or re.search(
            r"^(?:alternative|obsolete|archaic|misspelling|synonym of)", text, re.I):
        return None
    return dict(text=text, answer=word, source=source)


def material(engine, result, group, sense):
    word = result["key"]
    if group.get("spelling", word) != word:
        # A folded key can describe a different common word, including its forms.
        spelling = group["spelling"]
        return dict(word=spelling, pos=group["pos"], level=None, sense=sense,
                    recall=recall(spelling, sense, []), grammar=guidance(sense["tags"]),
                    patterns=[], combinations=[], family=[], expressions=[], prompt=None,
                    phrases=[], inflections=[], alternatives=[])
    forms = result.get("inflections", [])
    if group["pos"] != result["groups"][0]["pos"]:
        forms = engine.language_links(word, group["pos"])["inflections"]
    prompt, patterns = passage(engine.db, word, sense)
    family = []
    for term in dict.fromkeys(sense.get("derivatives", []) + result["family"]):
        if term == word or not term.isalpha():
            continue
        parts = engine.analyze(term)["parts"]
        if parts:
            family.append(dict(word=term, parts=parts, senseLinked=term in sense.get("derivatives", [])))
        if len(family) == 12:
            break
    return dict(word=word, pos=group["pos"], level=group.get("level"), sense=sense,
                recall=recall(word, sense, forms),
                grammar=guidance(sense["tags"]),
                patterns=patterns, combinations=result["combinations"], family=family,
                expressions=result.get("expressions", []), expression=result.get("expression"), prompt=prompt,
                phrases=result.get("phrases", []), inflections=forms,
                alternatives=alternatives(engine, word, group["pos"], sense))
