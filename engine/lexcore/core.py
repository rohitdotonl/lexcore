"""Assemble dictionary entries.

lookup() runs the stages in order: find the entry, gather its readings, rank
them, apply defaults and build the response. The names imported below are also
the module's public interface for existing clients.
"""
from dataclasses import dataclass, field
import json
import re
import zlib

from . import (
    capitalization, case_alias, context_evidence, contextual, defaults, example_review,
    explanations, objects, plurals, pronunciation, register, syntax, vocabulary,
)
from .alignment import align
from .confusables import CONFUSED, usage_note
from .entries import decoded_entries, entry_rows
from .examples import EVIDENCE_EXAMPLES
from .grammar import adjustments, refine_usage
from .phrase_ranking import (
    gap_priority, group_expression, phrase_example, phrase_target, rank_phrase, reconsider_older_phrase,
)
from .ranking import identifier, order
from .regional import (
    FIXED_PARTNERS, REGIONAL, attested_ipa, counterpart_entry, form_regions, offence_stress,
    pronunciation_rows, qualified_readings, regional_variants, spelling_candidate, spelling_pair,
    spelling_redirect,
)
from .sentences import (
    EXAMPLE_METADATA, LESS_READABLE, RELATION_ANNOTATION, example_quality, normalize_examples,
    normalize_relations, reading_examples,
)
from .spelling import correct, lemmas, phrase_context, resolve
from .text import LOW_PRIORITY, PART_OF_SPEECH_ORDER, keywords, normalized



def prefix(db, key, limit=8):
    return [
        row[0]
        for row in db.execute(
            "SELECT entries.key FROM entries LEFT JOIN usage_hints USING(key) "
            "WHERE entries.key >= ? AND entries.key < ? GROUP BY entries.key "
            "ORDER BY (entries.key = ?) DESC, usage_hints.key IS NULL, length(entries.key), entries.key LIMIT ?",
            (key, key + chr(0x10FFFF), key, limit),
        )
    ]


def suggestions(db, words):
    labels = {}
    for word in words:
        if " " in word:
            labels[word] = [g["pos"] for g in lookup(db, word).get("groups", [])[:3]]
        else:
            entries = decoded_entries(entry_rows(db, word))
            labels[word] = list(dict.fromkeys(e["pos"] for e in entries))[:3]
    labels = {word: parts for word, parts in labels.items() if parts}
    return {"suggestions": list(labels), "parts": labels}


# Short readings for a few ambiguous entries, guarded by the source gloss.
# Each tuple identifies the corresponding first Simple English sense as well.
READINGS = {
    ("affection", "noun"): (
        "A feeling of love or strong attachment",
        "A feeling of fondness or love.",
    ),
    ("decision", "noun"): (
        "A choice or judgement",
        "A choice made after thinking about the possibilities.",
    ),
    ("effect", "noun"): ("The result or outcome", ""),
    ("actually", "adv"): ("In act or in fact", "In fact or in reality."),
    ("borrow", "verb"): (
        "To receive (something) from somebody temporarily",
        "To take and use something with the intention of returning it.",
    ),
    ("subtle", "adj"): (
        "Of an action or movement",
        "So slight or delicate that it is hard to notice.",
    ),
    ("in spite of", "phrase"): (
        "If x happens in spite of y",
        "Despite something that might have prevented it.",
    ),
    ("kick the bucket", "verb"): ("Pass from physical life", "To die (informal)."),
    ("fair", "adj"): ("Just.", "Treating people equally and without favouritism."),
    ("right", "adj"): (
        "Complying with justice",
        "Correct or in accordance with the facts.",
    ),
    ("charge", "verb"): (
        "To require payment",
        "To ask someone to pay a particular price.",
    ),
    ("run", "verb"): (
        "To move forward quickly upon two feet",
        "To move quickly on foot, with both feet briefly off the ground between steps.",
    ),
    ("bank", "noun"): (
        "An institution where",
        "An institution where people keep and borrow money.",
    ),
    ("light", "noun"): (
        "Electromagnetic radiation in the wavelength range visible",
        "The form of energy that makes things visible.",
    ),
    ("lead", "verb"): (
        "To guide or conduct in",
        "To guide someone or show them the way.",
    ),
    ("ephemeral", "adj"): ("Lasting for a short period", ""),
    ("anxious", "adj"): ("Nervous and worried", ""),
    ("nice", "adj"): ("Pleasant, satisfactory", ""),
    ("serendipity", "noun"): (
        "The phenomenon of making an unplanned",
        "The chance discovery of something valuable or pleasant.",
    ),
}

# Exact WordNet sense guards for meanings whose glosses use different vocabulary.
WN_READINGS = {
    ("bank", "noun"): "a financial institution that accepts deposits",
    ("charge", "verb"): "set or ask for a certain price",
    ("borrow", "verb"): "get temporarily",
}


def supplement(db, word):
    if db.execute("PRAGMA user_version").fetchone()[0] not in (2, 3):
        return [], [], None, []
    row = db.execute("SELECT data FROM supplements WHERE key=?", (word,)).fetchone()
    combos = db.execute(
        "SELECT words FROM combinations WHERE key=?", (word,)
    ).fetchone()
    items, corpus, note = json.loads(zlib.decompress(row[0])) if row else ([], [], None)
    return items, corpus, note, json.loads(combos[0]) if combos else []


def rank_senses(word, pos, senses, items, corpus, single):
    start, summary = READINGS.get((word, pos), (None, None))
    candidates = [
        (src, g, ex, syn, fam, keywords(g, word))
        for src, p, g, ex, syn, fam in items
        if p == pos
    ]
    simple = next((g for src, g, *_ in candidates if src == "simple"), None)

    aligned = align(senses, candidates, keywords, word)
    for index, (sense, entry) in enumerate(senses):
        text = sense["definition"]
        reviewed = bool(start and text.startswith(start))
        if reviewed and summary:
            sense["summary"] = summary
        extra = []
        sense["exampleSources"] = {}
        sense.setdefault("source", entry["provider"])
        terms = keywords(text, word)
        priority = 0
        for j, (src, gloss, examples, synonyms, family, tokens) in enumerate(candidates):
            supported = aligned.get(j) == index
            overlap = len(tokens & terms)
            same = text.lower().rstrip(".") == gloss.lower().rstrip(".")
            linked = bool(set(synonyms).intersection(sense["synonyms"]))
            strong = (
                same
                or (overlap >= 2 and overlap * 2 >= max(len(terms), len(tokens)))
                or (linked and overlap >= 1)
            )
            matched = reviewed and (
                (src == "simple" and gloss == simple)
                or (
                    src == "wn"
                    and (word, pos) in WN_READINGS
                    and gloss.startswith(WN_READINGS[word, pos])
                )
            )
            if supported:
                if (src == "simple" and gloss == simple and not sense.get("inflection")
                        and not senses[0][0].get("examples") and index < 6
                        and not LOW_PRIORITY.intersection(sense["tags"])):
                    priority = 2
                if src == "wn":
                    sense["peers"] = synonyms
                    sense["derivatives"] = family
                if (src == "simple" and len(gloss) <= 160 and gloss.endswith(".")
                        and not re.search(r"[<>\[\]{}]|\b[xy]\b", gloss)):
                    sense.setdefault("learnerDefinition", gloss)
            if not (supported or strong or matched):
                continue
            if (
                src == "simple"
                and gloss == simple
                and strong
                and index < 6
                and not text.startswith(("Of ", "In ", "For ", "Used ", "Clipping "))
                and not set(sense["tags"])
                - {"transitive", "intransitive", "countable", "uncountable"}
                and (same or linked)
                and not senses[0][0].get("examples")
            ):
                priority = max(priority, 1)
            for line in examples:
                if not re.search(
                    r"(?<!\w)" + re.escape(word) + r"(?:s|ed|ing|d|es)?(?!\w)",
                    line.casefold(),
                ):
                    continue
                if (
                    len(line) > 145
                    or "—" in line
                    or line.startswith(("Mayfly are ", "A person sees two roads."))
                ):
                    continue
                if src == "wn":
                    if not matched and (
                        len(line.split()) < 5
                        or not re.search(
                            r"\b(is|are|was|were|had|he|she|it|they|we|you)\b",
                            line,
                            re.IGNORECASE,
                        )
                    ):
                        continue
                    line = (
                        line[0].upper() + line[1:].rstrip(".") + "."
                        if not line.endswith(("!", "?", "."))
                        else line
                    )
                extra.append(line)
                sense["exampleSources"].setdefault(line, src)
            if (
                not sense.get("summary")
                and overlap >= 3
                and len(text) > 115
                and 24 <= len(gloss) < min(110, len(text) * 0.72)
                and not re.search(r"\b[xy]\b|[\[\]{}]", gloss)
                and not gloss.startswith("(")
            ):
                sense["summary"] = gloss[0].upper() + gloss[1:].rstrip(".") + "."
        if reviewed and word == "decision":
            extra.extend(
                x
                for x in corpus
                if any(
                    t in x
                    for t in ("best decision", "decision to be made", "Tom's decision")
                )
            )
        if reviewed and word in ("serendipity", "affection", "borrow"):
            extra.extend(corpus[:2])
        if (
            single
            and not sense.get("inflection")
            and not LOW_PRIORITY.intersection(sense["tags"])
        ):
            extra.extend(corpus[:3])
        for (term, fragment), lines in EVIDENCE_EXAMPLES.items():
            if word != term:
                continue
            fragments = (fragment,) if isinstance(fragment, str) else fragment
            if any(part in text for part in fragments):
                extra.extend(lines)
                sense["exampleSources"].update(dict.fromkeys(lines, "editorial"))
        for line in extra:
            if line not in sense["examples"]:
                sense["exampleSources"].setdefault(line, "tatoeba")
        sense["examples"].extend(extra)
        normalize_examples(sense, word)
        normalize_relations(sense)
        sense["_priority"] = (
            bool(sense.get("inflection")),
            bool(LOW_PRIORITY.intersection(sense["tags"])),
            not reviewed,
            -priority,
        )


def sentence_form(db, word, text):
    """Anchor local evidence at a single attested occurrence of the headword."""
    if not text or not word.isalpha():
        return text
    matches = list(re.finditer(r"\b[^\W\d_]+\b", text))
    terms = {m[0].casefold() for m in matches}
    if word in terms or not 3 <= len(matches) <= 100:
        return text
    slots = ",".join("?" for _ in terms)
    args = (word, *terms)
    forms = {form for form, in db.execute(
        f"select form from forms where lemma=? and form in ({slots}) "
        f"union select form from exceptions where lemma=? and form in ({slots})", args + args)}
    hits = [m for m in matches if m[0].casefold() in forms]
    if len(hits) != 1:
        return text
    hit = hits[0]
    return text[:hit.start()] + word + text[hit.end():]


def select_supplement(groups, supplements, context, source):
    # Reverse search can return a Wordnet or Simple English gloss. A verified
    # match supplies the part of speech even if the primary wording differs.
    matches = [row for row in supplements if row[2] == context and row[1] in groups]
    selected_pos = matches[0][1] if len({row[1] for row in matches}) == 1 else None
    if selected_pos:
        pairs = groups[selected_pos]
        if pairs[0][0]["definition"] != context:
            candidates = [(src, text, ex, peers, family, keywords(text, source))
                          for src, _, text, ex, peers, family in matches]
            links = set(align(pairs, candidates, keywords, source).values())
            if len(links) == 1:
                pairs.insert(0, pairs.pop(links.pop()))
    return selected_pos


def paired_sentence(source, partner, context):
    """Rewrite only a single whole headword in an otherwise unchanged sentence."""
    if not partner or not source.isalpha() or not partner.isalpha():
        return ""
    if re.search(r"\b" + re.escape(partner) + r"\b", context, re.I):
        return ""
    text, count = re.subn(r"\b" + re.escape(source) + r"\b", partner, context, flags=re.I)
    return text if count == 1 else ""


def share_scores(pos, pairs, other):
    """Average sentence evidence only across identical lists of meanings."""
    if not other or other["pos"] != pos or len(pairs) != len(other["senses"]):
        return
    scores = {s["definition"]: s["contextScore"] for s in other["senses"]}
    if scores.keys() != {s["definition"] for s, _ in pairs}:
        return
    for sense, _ in pairs:
        total = sense["contextScore"] + scores[sense["definition"]]
        sense["contextScore"] = round(total / 2, 4)
    pairs.sort(key=lambda pair: -pair[0]["contextScore"])


# Domain labels are evidence only when the source explicitly supplies them.
SPECIALIZED = LOW_PRIORITY | {
    "dialectal", "regional", "medicine", "anatomy", "biology", "computing",
    "law", "mathematics", "physics", "chemistry", "linguistics", "botany",
}

GRAMMATICAL = {"transitive", "intransitive", "ambitransitive", "countable",
               "uncountable", "not-comparable", "comparable"}


def modern_reading(word, pairs):
    """Find a supported replacement within the leading part of speech."""
    first = pairs[0][0]
    if len(pairs) < 2 or first.get("inflection"):
        return None
    marked = SPECIALIZED.intersection(first["tags"])
    # A short cognate gloss may still name the normal meaning. Require
    # stronger evidence and protect reviewed explanations in that case.
    if not marked and (first["examples"] or first["id"] in explanations.PARAPHRASES
                       or not explanations.circular(word, first["definition"])):
        return None
    for index, (sense, _) in enumerate(pairs[1:], 1):
        if not marked and index > 1:
            break
        gloss = sense["definition"]
        if (sense.get("inflection") or set(sense["tags"]) - GRAMMATICAL
                or explanations.circular(word, gloss)
                or gloss.lower().startswith(("alternative ", "synonym of ", "abbreviation of ", "plural of "))):
            continue
        if re.search(r"\b(?:dated|offensive|obsolete|archaic|derogatory|slur)\b", gloss, re.I):
            continue
        examples = sum(
            not any(example_quality(line, sense["exampleSources"], display=True)[:2])
            and bool(re.search(r"\b" + re.escape(word) + r"\b", line, re.I))
            for line in sense["examples"]
        )
        if examples >= (1 if marked else 3) or sense.get("wordnetCount", 0) >= (1 if marked else 5):
            return index
    return None


@dataclass(frozen=True, slots=True, kw_only=True)
class Request:
    """What the caller asked for, and the optional evidence available to answer it."""

    query: str
    context: str = ""
    exact: bool = False
    allow_correction: bool = True
    compare_spelling: bool = True
    requested_pos: str | None = None
    spelling_hint: str = ""
    follow_case: bool = True
    separated: bool = False
    span: tuple | None = None
    vectors: object = None
    grammar_weights: dict | None = None
    sense_model: object = None
    syntax_model: object = None
    cluster_ids: object = None
    on_preview: object = None

    def is_definition(self, sense):
        """Following a definition must open that reading, not rank it as a sentence."""
        return sense["definition"] == self.context


@dataclass(slots=True)
class Entry:
    """The headword chosen for a request, completed stage by stage."""

    key: str
    strategy: str
    rows: list
    original: list
    source: str
    language: tuple | None = None
    alias: tuple | None = None
    alias_pos: str = ""
    preferred_pos: str = ""
    # Filled by gather().
    own: list = field(default_factory=list)
    alternates: list = field(default_factory=list)
    partner: str = ""
    partner_region: str = ""
    groups: dict = field(default_factory=dict)
    origins: list = field(default_factory=list)
    family: list = field(default_factory=list)
    supplements: list = field(default_factory=list)
    combinations: list = field(default_factory=list)
    confused: dict = field(default_factory=dict)
    # Filled by rank() and later stages. evidence is the sentence as scored.
    # ordered holds (pos, pairs) by preference.
    evidence: str = ""
    levels: dict = field(default_factory=dict)
    ordered: list = field(default_factory=list)
    selected_pos: str | None = None
    compared: tuple = ()
    names: list = field(default_factory=list)


def lookup(db, key, allow_correction=True, context="", exact=False, model=None,
           grammar_weights=None, *, compare_spelling=True, sense_model=None, requested_pos=None,
           syntax_model=None, spelling_hint="", follow_case=True, separated=False, span=None, cluster_ids=None,
           on_preview=None):
    """Resolve a headword, rank its readings and assemble the response."""
    request = Request(
        query=key, context=context, exact=exact, allow_correction=allow_correction,
        compare_spelling=compare_spelling, requested_pos=requested_pos, spelling_hint=spelling_hint,
        follow_case=follow_case, separated=separated, span=span, vectors=model,
        grammar_weights=grammar_weights, sense_model=sense_model, syntax_model=syntax_model,
        cluster_ids=cluster_ids, on_preview=on_preview,
    )
    entry = find_entry(db, request)
    if not entry.rows:
        options = correct(db, entry.key)
        if " " in entry.key:
            options = [w for w in options if " " in w]
        return {"query": entry.key, **suggestions(db, options)}
    entry.own = entry.original if entry.source == entry.key else decoded_entries(entry.rows)
    if not entry.own:
        return {"query": key, "suggestions": [], "parts": {}}
    if corrected := follow_misspelling(db, request, entry):
        return corrected
    gather(db, request, entry)
    rank(db, request, entry)
    if not context:
        apply_defaults(db, request, entry)
    order_capitalised(db, request, entry)
    add_names(db, request, entry)
    return respond(db, request, entry)


def related_lookup(db, request, word, **options):
    """Look up another spelling with the same evidence, without its span or preview."""
    return lookup(
        db, word, model=request.vectors, grammar_weights=request.grammar_weights,
        sense_model=request.sense_model, syntax_model=request.syntax_model,
        requested_pos=request.requested_pos, cluster_ids=request.cluster_ids, **options,
    )


# Finding the entry


def find_entry(db, request):
    query, exact = request.query, request.exact
    key, strategy = (query, "exact") if exact else resolve(db, query, original=request.spelling_hint)
    language = capitalization.language_rows(
        db, key, request.spelling_hint, request.context, request.requested_pos) if key == query else None
    rows = language[0] if language else entry_rows(db, key)
    entry = Entry(key, strategy, rows, decoded_entries(rows), key, language)
    if request.follow_case and not language and key == query:
        entry.alias = case_alias.resolve(db, key, entry.original)
    if entry.alias:
        entry.rows, entry.original, entry.alias_pos = entry.alias
        if not request.context:
            entry.language = capitalization.language_rows(
                db, key, entry.rows[0][0], "", request.requested_pos)
    if not exact:
        follow_phrase_form(db, entry)
        follow_word_form(db, request, entry)
    return entry


def follow_phrase_form(db, entry):
    """Open the base phrase when the entry only names one of its forms."""
    original = entry.original
    if " " not in entry.source or len(original) != 1 or len(original[0]["senses"]) != 1:
        return
    target = re.fullmatch(
        r"(?:the )?(?:simple past|past tense|past participle|present participle|plural) of ([a-z '-]+)[.]?",
        original[0]["senses"][0]["definition"],
        re.IGNORECASE,
    )
    if target and (lemma := normalized(target[1])) and (rows := entry_rows(db, lemma)):
        entry.source, entry.rows = lemma, rows


# For high-frequency forms, prefer the ordinary reading over slang or abbreviations.
IRREGULAR = {
    "mice": "mouse",
    "teeth": "tooth",
    "drank": "drink",
    "ate": "eat",
    "ran": "run",
    "sat": "sit",
    "women": "woman",
    "men": "man",
    "feet": "foot",
    "dogs": "dog",
    "bought": "buy",
    "geese": "goose",
}
SAW = re.compile(r"\b(?:we|i|she|he|they|you) saw\b", re.IGNORECASE)


def is_modern(sense):
    return not sense.get("inflection") and not LOW_PRIORITY.intersection(sense["tags"])


def preferred_lemma(db, request, entry):
    """Name the everyday base of a form that also has a reading of its own."""
    key = entry.key
    if key == "saw" and request.context and SAW.search(request.context):
        return "see"
    if key in IRREGULAR:
        return IRREGULAR[key]
    # Agreement between the local usage hint and WordNet is stronger than
    # a secondary modern reading in a different part of speech.
    if any(is_modern(s) for e in entry.original for s in e["senses"]):
        hint = db.execute("select pos from usage_hints where key=?", (key,)).fetchone()
        if hint and not any(e["pos"] == hint[0] and any(map(is_modern, e["senses"]))
                            for e in entry.original):
            roots = db.execute(
                "select lemma from exceptions where form=? and pos=?", (key, hint[0])).fetchall()
            if len(roots) == 1:
                return roots[0][0]
    return None


def follow_word_form(db, request, entry):
    """Open the base word when a form has no modern meaning of its own."""
    key, original = entry.key, entry.original
    if entry.source != key:
        return
    root = preferred_lemma(db, request, entry)
    if root is None and any(is_modern(s) for e in original for s in e["senses"]):
        return
    if vocabulary.split_form(db, key, original):
        return
    preferred = [(lemma, item["pos"]) for item in original for lemma in item.get("commonLemmas", [])]
    if root is not None:
        preferred = [item for item in preferred if item[0] == root]
    if not original:
        preferred.extend((item["lemma"], "") for item in lemmas(db, key))
    for lemma, pos in preferred[:12]:
        if rows := entry_rows(db, lemma):
            entry.rows, entry.source, entry.preferred_pos = rows, lemma, pos
            return


def follow_misspelling(db, request, entry):
    """Answer with the intended word when the entry is only a known misspelling."""
    if request.exact or not request.allow_correction:
        return None
    typo = re.fullmatch(
        r"Misspelling of ([-'\w]+)\.?", entry.own[0]["senses"][0]["definition"], re.IGNORECASE)
    # The first POS can be a misspelling while another is a valid phrase.
    if not typo or any(not s.get("inflection") and "misspelling" not in s["tags"]
                       and not s["definition"].lower().startswith("misspelling of ")
                       for e in entry.own for s in e["senses"]):
        return None
    target = normalized(typo[1])
    if not target or target == entry.key:
        return None
    corrected = related_lookup(db, request, target, allow_correction=False, context=request.context,
                               compare_spelling=request.compare_spelling)
    if corrected.get("word"):
        return dict(corrected, query=request.query, correction=True, match="correction")
    return None


# Collecting readings


def gather(db, request, entry):
    """Collect readings by part of speech, with supplements and the regional spelling."""
    source, groups = entry.source, entry.groups
    for item in entry.own:
        item["provider"] = item.get("provider") or (
            "englishcue"
            if item["pos"] in ("idiom", "phrasal", "collocation") and " " in source
            else ("simple/wn" if " " in source else "wiktionary")
        )
        groups.setdefault(item["pos"], []).extend((sense, item) for sense in item["senses"])
        if item["etymology"] and item["etymology"] not in entry.origins:
            entry.origins.append(item["etymology"])
    if " " in source:
        group_expression(groups)
    entry.supplements, corpus, note, entry.combinations = supplement(db, source)
    entry.confused = usage_note(source) or note or {}
    entry.family = word_family(db, source, entry.supplements)
    entry.partner, entry.partner_region, entry.alternates = spelling_pair(db, source, entry.own)
    if entry.alternates:
        inherit_readings(db, entry)
    defaults.restore(source, groups, entry.supplements)
    single = (
        len(groups) == 1
        and sum(item[0] == "wn" for item in entry.supplements) == 1
        and sum(item[0] == "simple" for item in entry.supplements) <= 1
    )
    for pos, senses in groups.items():
        rank_senses(source, pos, senses, entry.supplements, corpus, single and len(senses) == 1)
        example_review.apply(source, pos, senses)


def word_family(db, source, supplements):
    candidates = list(dict.fromkeys(
        w for item in supplements for w in item[5]
        if w.isalpha() and w.startswith(source[:2]) and w != source
    ))
    if not candidates:
        return []
    slots = ",".join("?" for _ in candidates)
    present = {row[0] for row in db.execute(f"SELECT key FROM entries WHERE key IN ({slots})", candidates)}
    return [w for w in candidates if w in present]


def inherit_readings(db, entry):
    """Replace a bare spelling pointer with the meanings it points to."""
    source, partner, groups = entry.source, entry.partner, entry.groups
    alternate_groups = {}
    for item in entry.alternates:
        item.setdefault("provider", "wiktionary")
        alternate_groups.setdefault(item["pos"], []).extend(
            (sense, item) for sense in item["senses"] if not spelling_redirect(sense, source))
    inherited = set()
    for pos, senses in groups.items():
        if not alternate_groups.get(pos):
            continue
        local = [(s, e) for s, e in senses if not spelling_redirect(s, partner)]
        if len(local) == len(senses):
            continue
        # A spelling pointer can coexist with an independent local sense.
        # Keep both meanings, but do not expand a qualified reference into
        # every sense of an unrelated homograph.
        if local and not spelling_redirect(senses[0][0], partner):
            continue
        alternatives = alternate_groups[pos]
        if local:
            alternatives = qualified_readings(senses, alternatives, partner)
            if not alternatives:
                continue
        if not local and len(alternatives) == 1:
            target, origin = alternatives[0]
            for pointer, source_entry in senses:
                if source_entry["provider"] == origin["provider"]:
                    target["examples"].extend(pointer["examples"])
        groups[pos] = alternatives + local
        if not local:
            inherited.add(pos)
    if not entry.preferred_pos and inherited == set(groups):
        hint = db.execute("select pos from usage_hints where key=?", (partner,)).fetchone()
        if hint and hint[0] in inherited:
            entry.preferred_pos = hint[0]


# Ranking


def rank(db, request, entry):
    """Order the readings, then the parts of speech, using any sentence supplied."""
    source, groups, context = entry.source, entry.groups, request.context
    entry.evidence, phrase_model = sentence_evidence(db, request, entry)
    evidence = entry.evidence
    for pos, senses in groups.items():
        order(db, source, pos, senses, evidence, request.vectors)
    choose_default_pos(db, entry)

    # An object inside a phrase, as in "took it for granted", needs a separable reading.
    split_object = (entry.strategy == "phrase" and not context
                    and len(request.query.split()) > len(source.split()))
    if split_object:
        for pos, pairs in groups.items():
            pairs.sort(key=lambda pair: gap_priority(pos, pair[0]))
    if context:
        entry.selected_pos = select_supplement(groups, entry.supplements, context, source)
    span_text = context if request.span is not None else evidence
    grammar_scores = adjustments(db, request.grammar_weights, source, span_text, groups, span=request.span)
    entry.levels = dict(db.execute("select pos,level from levels where word=?", (source,)))
    predicted, margin = syntax.preferred_with_margin(
        request.syntax_model, source, context, evidence, groups, grammar_scores, span=request.span)

    def preference(group):
        pos, pairs = group
        first = pairs[0][0]
        return (
            not request.is_definition(first),
            pos != entry.selected_pos,
            pos != predicted,
            -(first.get("contextScore", 0) + grammar_scores.get(pos, 0)),
            first.get("inflection", False),
            bool(LOW_PRIORITY.intersection(first["tags"])),
            pos != entry.preferred_pos if entry.preferred_pos else False,
            PART_OF_SPEECH_ORDER.get(pos, 10),
        )

    entry.ordered = sorted(groups.items(), key=preference)
    if (request.grammar_weights and evidence and not entry.selected_pos
            and not any(request.is_definition(pairs[0][0]) for _, pairs in entry.ordered)):
        compare_in_context(db, request, entry, span_text, predicted, margin)

    if request.separated:
        # Start with explicitly separable senses. Other transitive readings
        # can compete when there is enough sentence context to score them.
        for pos, pairs in entry.ordered:
            pairs.sort(key=lambda pair: gap_priority(pos, pair[0]))
        entry.ordered.sort(key=lambda group: gap_priority(group[0], group[1][0][0]))
    if phrase_model and not entry.selected_pos and entry.ordered:
        rank_phrase(db, phrase_model, source, context, entry.ordered)
    if split_object:
        entry.ordered.sort(key=lambda group: gap_priority(group[0], group[1][0][0]))


def sentence_evidence(db, request, entry):
    """Return the sentence as scored, and the model when it should read a phrase.

    Only a copy is normalised. Reverse lookup can supply an exact gloss, and the
    original text must still identify that reading.
    """
    context, source = request.context, entry.source
    model = request.sense_model if " " in source and context else None
    if not context or not (request.grammar_weights or model):
        return context, model
    if (any(request.is_definition(s) for pairs in entry.groups.values() for s, _ in pairs)
            or any(row[2] == context for row in entry.supplements)):
        return context, None
    if model:
        return phrase_context(db, source, context), model
    return sentence_form(db, source, context), model


REVIEWED_POS = {"better": "adj", "lead": "verb", "does": "verb"}


def choose_default_pos(db, entry):
    """Pick the usual part of speech, for use when nothing stronger decides."""
    if not entry.preferred_pos:
        hint = db.execute("SELECT pos FROM usage_hints WHERE key = ?", (entry.source,)).fetchone()
        entry.preferred_pos = hint[0] if hint else ""
    if " " in entry.source and not entry.preferred_pos and "phrase" in entry.groups:
        entry.preferred_pos = "phrase"
    entry.preferred_pos = REVIEWED_POS.get(entry.source, entry.preferred_pos)


def compare_in_context(db, request, entry, span_text, predicted, margin):
    """Refine the leading readings with grammar, vectors and the sentence model."""
    ordered, source, span = entry.ordered, entry.source, request.span
    refine_usage(ordered, source, span_text, span=span)
    if request.vectors:
        request.vectors.refine_definitions(ordered, source, span_text, span=span)
    protected = context_evidence.refine(
        ordered, source, span_text, span, request.syntax_model, request.requested_pos)
    if request.sense_model is not None:
        compare_definitions(db, request, entry, span_text, protected, predicted, margin)
    # Keep local IDs, examples and audio. An exact counterpart lookup cannot
    # trigger another spelling comparison or a fuzzy spelling correction.
    pos, pairs = ordered[0]
    if request.compare_spelling and len(pairs) > 1 and entry.partner and entry.alternates:
        if paired := paired_sentence(source, entry.partner, entry.evidence):
            other = related_lookup(db, request, entry.partner, context=paired, exact=True,
                                   compare_spelling=False)
            if other.get("variant") == source and other.get("groups"):
                share_scores(pos, pairs, other["groups"][0])


def compare_definitions(db, request, entry, span_text, protected, predicted, margin):
    """Let the sentence model compare readings and, if unsure, parts of speech."""
    ordered, groups, source = entry.ordered, entry.groups, entry.source
    context, span, requested_pos = request.context, request.span, request.requested_pos
    model, evidence = request.sense_model, entry.evidence
    selected = groups.get(requested_pos) if requested_pos else ordered[0][1]
    if not selected:
        # The word has no reading in the requested part of speech.
        return
    # Only the requested entry may emit a gloss, never related lookups.
    if request.on_preview is not None and isinstance(model, contextual.LocalModel):
        model = contextual.Progressive(model, selected, request.on_preview)
    clusters = request.cluster_ids(source) if request.cluster_ids else None

    def compare(pairs):
        moved = None
        if len(pairs) > 8 and evidence == context and len(context.split()) <= 80:
            moved = context_evidence.shortlist_example(pairs, source, span_text, span)
        accepted = contextual.rank_sentence(model, pairs, source, evidence, context, span, clusters)
        if moved is not None and not accepted:
            pairs.insert(moved, pairs.pop(7))
        return accepted

    def base_candidates(pos, sense):
        # Compare a verified participle via its lemma without replacing its form link.
        base = vocabulary.form_reference(db, source, pos, sense)
        if not base:
            return []
        return [(s, None) for item in decoded_entries(entry_rows(db, base))
                if item["pos"] == pos for s in item["senses"] if not s.get("inflection")]

    ranked = compare(selected)
    uncertain_pos = not ranked or predicted is None or (margin is not None and margin < 1.5)
    if uncertain_pos and not protected and not requested_pos and len(ordered) >= 2:
        # A third category adds competing definitions to the same prompt.
        threshold = 2.5 if ranked else (2.0 if len(ordered) >= 3 else 1.5)
        if contextual.rescue_pos(
            model, ordered, source, evidence, context, span=span, threshold=threshold,
            base_candidates=base_candidates,
        ):
            selected = ordered[0][1]
            ranked = compare(selected)
    if not ranked:
        return
    context_evidence.collocations(selected, source, span_text, span)
    register.refine(model, selected, source, evidence, LOW_PRIORITY)
    if selected is groups.get("verb"):
        objects.refine(request.syntax_model, selected, source, span_text, span=span)
    elif selected is groups.get("noun"):
        plurals.refine(db, source, context, evidence, selected, LOW_PRIORITY)
    entry.compared = tuple(s["id"] for s, _ in selected[:2])


def apply_defaults(db, request, entry):
    """Choose the most useful first reading for a bare word."""
    source, query, ordered = entry.source, request.query, entry.ordered
    if request.syntax_model and source == query:
        defaults.prefer_form(db, source, ordered, request.syntax_model[0], entry.levels)
        if not entry.partner:
            defaults.prefer_common_category(
                source, ordered, request.syntax_model[0], entry.levels, SPECIALIZED)
    defaults.prefer(query, ordered)
    if not query.isalpha() or query in defaults.FIRST:
        return
    if ordered and source == query:
        pairs = ordered[0][1]
        if index := modern_reading(query, pairs):
            pairs.insert(0, pairs.pop(index))
    if source != query and entry.key == query:
        plurals.prefer_plural(source, entry.original, ordered, LOW_PRIORITY)


def order_capitalised(db, request, entry):
    if entry.source != request.query:
        return
    if entry.alias and entry.alias_pos and not request.context:
        entry.ordered.sort(key=lambda item: item[0] != entry.alias_pos)
    if entry.language and not entry.selected_pos:
        capitalization.prefer_language(
            db, entry.ordered, entry.language[1], request.context, entry.language[2],
            entry.source, request.syntax_model)


def add_names(db, request, entry):
    """Isolate case-specific readings from the common word's examples and IPA.

    Its grammatical choices and relations also stay separate. The ordinary
    groups remain available.
    """
    source, context = entry.source, request.context
    if source != request.query or source != entry.rows[0][0] or "name" in entry.groups:
        return
    entry.names, prefer = capitalization.find(
        db, source, request.spelling_hint, context, request.requested_pos, request.syntax_model)
    if not entry.names:
        return
    pairs = []
    for item in entry.names:
        item.setdefault("provider", "wiktionary")
        pairs.extend((s, item) for s in item["senses"])
    rank_senses(source, "name", pairs, [], [], False)
    order(db, source, "name", pairs, context, request.vectors)
    if entry.selected_pos or any(request.is_definition(s) for g in entry.groups.values() for s, _ in g):
        prefer = False
    if prefer and context and request.sense_model is not None and not request.is_definition(pairs[0][0]):
        contextual.rank_sentence(
            request.sense_model, pairs, source, context, context,
            clusters=request.cluster_ids(source) if request.cluster_ids else None)
    entry.ordered.insert(0 if prefer else len(entry.ordered), ("name", pairs))


# Building the response


def respond(db, request, entry):
    source, ordered = entry.source, entry.ordered
    ipa_lookup = {
        spelling: dict(db.execute("select region,ipa from ipa where word=?", (spelling,)))
        for spelling in (source, entry.partner) if spelling
    }
    ambiguous = len({tuple(sorted(e["sounds"].items())) for e in entry.own if e["sounds"]}) > 1
    primary_regions = None
    groups = []
    for pos, items in ordered:
        senses = []
        for sense, item in items:
            if pos == "noun" and (text := plurals.standalone(sense, item)):
                sense["displayDefinition"] = text
            label_spelling(entry, sense, item)
            regions, linked = sense_regions(entry, pos, sense, item, ipa_lookup, ambiguous)
            if primary_regions is None:
                spoken = any(row["ipa"] or row["recording"] for row in regions)
                primary_regions = regions if spoken or linked else []
            sense["regions"] = regions
            if not senses:
                summarise(source, pos, sense)
            senses.append(sense)
        group = {
            "id": identifier(source, pos),
            "level": entry.levels.get(pos),
            "pos": pos,
            "regions": senses[0]["regions"] if senses else [],
            "senses": senses,
        }
        if entry.compared and tuple(s["id"] for s in senses[:2]) == entry.compared:
            if contextual.close_readings(senses[0], senses[1], LOW_PRIORITY):
                group["alternativeId"] = entry.compared[1]
        groups.append(group)
    names = entry.names
    if names or entry.language or entry.alias:
        for group in groups:
            group["spelling"] = names[0]["spelling"] if names and group["pos"] == "name" else entry.rows[0][0]
    offer_participle(db, request, entry, groups)
    drop_missing_phrases(db, groups)
    return {
        "variant": entry.partner,
        "family": entry.family,
        "combinations": entry.combinations,
        "query": request.query,
        "match": entry.strategy if entry.key == source else "lemma",
        "word": groups[0].get("spelling", entry.rows[0][0]),
        "key": source,
        "groups": groups,
        "regions": primary_regions or [],
        "origins": entry.origins,
        "confused": entry.confused,
    }


def uses_alternate(entry, item):
    return normalized(item["spelling"]) == entry.partner


def label_spelling(entry, sense, item):
    """Keep usage labels that describe this meaning, not the spelling that supplied it."""
    sense["tags"] = [tag for tag in sense["tags"] if tag not in ("alt-of", "misspelling", "form-of")]
    if not uses_alternate(entry, item):
        return
    sense["sourceSpelling"] = entry.partner
    # Preserve source metadata without labelling the user's local
    # spelling as belonging to the other region.
    labels = {"US", "American"} if entry.partner_region == "US" else {"UK", "British", "Commonwealth"}
    if labels.intersection(sense["tags"]):
        labels.update({"Ireland", "Canada", "alternative", "standard"})
        sense["sourceTags"] = sense["tags"]
        sense["tags"] = [t for t in sense["tags"] if t not in labels]


def sense_regions(entry, pos, sense, item, ipa_lookup, ambiguous):
    """Return UK and US pronunciations, and whether a linked spelling contributed."""
    source, partner = entry.source, entry.partner
    using_alternate = uses_alternate(entry, item)
    others = entry.own if using_alternate else entry.alternates
    counterpart = counterpart_entry(item, sense, others)
    if not counterpart and partner and source not in FIXED_PARTNERS:
        # Only one entry on each side survived the same-POS link.
        if any(e["pos"] == pos for e in entry.alternates):
            counterpart = next(e for e in others if e["pos"] == pos)
    region = ("UK" if entry.partner_region == "US" else "US") if using_alternate else entry.partner_region
    regions = pronunciation_rows(item, counterpart, region)
    if counterpart and source not in FIXED_PARTNERS:
        # Preserve unlabeled IPA on the spelling that supplied it.
        # A variant without audio or IPA must not erase local evidence.
        original = counterpart if using_alternate else item
        for index, local_row in enumerate(pronunciation_rows(original, None, "")):
            row = regions[index]
            if (not row["ipa"] and local_row["ipa"]
                    and (not row["recording"] or row["recording"] == local_row["recording"])
                    and not ipa_lookup.get(row["spelling"].casefold(), {}).get(row["region"])):
                regions[index] = local_row
    named = entry.names and pos == "name"
    for row in regions:
        extra = "" if entry.language or named else ipa_lookup.get(
            row["spelling"].casefold(), {}).get(row["region"], "")
        if row["ipa"]:
            row["ipaSource"] = item["provider"]
        elif source == "affect" and row["region"] == "UK" and pos in ("verb", "noun"):
            row.update(ipa="/əˈfekt/" if pos == "verb" else "/ˈæfekt/", ipaSource="reviewed")
        elif not ambiguous and extra and "," not in extra:
            row.update(ipa=extra, ipaSource="ipa-dict")
        elif not ambiguous and extra and (variants := regional_variants(extra)):
            row.update(ipa=variants[0], ipaSource="ipa-dict", ipaAlternatives=variants[1:])
        elif source == "read" and "past" in sense["tags"] and row["region"] == "UK":
            row.update(ipa="/ɹɛd/", ipaSource="reviewed")
        elif (extra and not row["recording"] and row["spelling"] == item["spelling"]
              and (matched := attested_ipa(extra, item["sounds"]))):
            row.update(ipa=matched, ipaSource="ipa-dict")
        if not named:
            pronunciation.refine(source, pos, sense, row)
        if source in ("offense", "offence") and pos == "noun":
            offence_stress(sense["definition"], row)
    return regions, bool(counterpart)


def summarise(source, pos, sense):
    """Shorten a long leading gloss using the learner definition or its first clause."""
    gloss = sense["definition"]
    plain = sense.get("learnerDefinition")
    if (plain and len(plain) < 0.8 * len(gloss) and not sense.get("summary")
            and not READINGS.get((source, pos))):
        sense.update(summary=plain, summarySource="simple")
    if not sense.get("summary") and len(gloss) > 165:
        clause = re.split(r"; |(?<=\.) ", gloss, maxsplit=1)[0]
        if 22 <= len(clause) < len(gloss) and clause.count("(") == clause.count(")"):
            sense["summary"] = clause.rstrip(".") + "."


def offer_participle(db, request, entry, groups):
    """Keep the leading definition and offer a confirmed competing form separately."""
    source, context = entry.source, request.context
    # A sentence rewritten to the headword no longer shows the selected form.
    if (not context or source != request.query or request.requested_pos or entry.selected_pos
            or entry.ordered[0][0] not in ("noun", "adj", "adv")
            or request.is_definition(groups[0]["senses"][0])
            or entry.evidence != context):
        return
    if syntax.participle(request.syntax_model, source, context, entry.groups, entry.levels):
        groups[0]["formAlternativeId"] = entry.groups["verb"][0][0]["id"]


def drop_missing_phrases(db, groups):
    """Phrases become links only when the dictionary can resolve them."""
    for group in groups:
        for sense in group["senses"]:
            targets = sense["relationTargets"]
            for label, term in list(targets.items()):
                if " " in term and not db.execute("SELECT 1 FROM entries WHERE key=?", (term,)).fetchone():
                    del targets[label]
