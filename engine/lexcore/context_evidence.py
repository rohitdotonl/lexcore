"""Bounded English construction and domain evidence for sentence lookups."""

import re

from . import contextual, syntax

OBJECTS = set("me him her it us them you".split())
DETERMINERS = set("the a an this that these those our my their your his her its".split())
LINKS = set("am is are was were be been seem seems seemed appear appears appeared remain remains remained".split())
MODALS = set("should could would must shall will might".split())
PREPOSITIONS = set("to with of for on from into about against at in by over".split())
EVENTS = set("wait period time journey experience ordeal delay meeting night day moment ride flight trip".split())

# A domain needs corroboration on both sides. Never use the target itself as a clue.
DOMAINS = [
    (set(context.split()), set(gloss.split()))
    for context, gloss in (
        ("pitcher batter outfield shortstop inning innings dugout baseball bullpen homer",
         "baseball outfield batter pitcher infield outs homer shortstop"),
        ("wicket bowler batsman cricket overs batsmen wickets stumps",
         "cricket batsman wicket bowler wickets"),
        ("suit suits spades hearts clubs diamonds trump trick hand bridge trumps dealer",
         "trick trump card cards bridge poker"),
        ("court judge defendant plaintiff claim statute property contract deed purchaser legal appeal",
         "law legal judicial court title ownership notice lawsuit"),
        ("fund funds investment invested surplus balance credit debit accounts payment capital budget",
         "account money sum amount financial debt payment finance"),
        ("server software code file files disk computer network program browser database password data",
         "software data computing computer program code file digital internet"),
        ("priest church theology gospel faith bishop christian doctrine sermon divine",
         "theology church religion christian religious god"),
        ("hospital doctor patient surgery medicine symptoms diagnosis disease treatment infection",
         "medical disease patient medicine illness surgical organ infection"),
        ("ship vessel navigation course sailor boat harbour harbor nautical crew voyage",
         "nautical ship vessel navigation sailing sea boat"),
    )
]


# Selectional restrictions for direct objects. Require a determiner to
# distinguish the object from a particle or an adverb following the verb.
SELECTION = [
    (set(verbs.split()), re.compile(r"\b(?:" + nouns + r")\b"))
    for verbs, nouns in (
        ("drive drove driving park parked parking", "vehicle|car|truck|automobile|forklift|motorcycle|van|bus"),
        ("wear wears wore wearing", "clothing|garment|shoe|hat|dress|jewellery|jewelry"),
        ("drink drank drinking sip sipped", "liquid|beverage|drink|juice|beer|wine"),
        ("eat ate eating cooked cook", "edible|food|meat|fruit|vegetable|dish"),
        ("read reading publish published", "book|text|document|newspaper|novel|article"),
    )
]


def window(word, text, span):
    if not word.isascii() or not word.isalpha() or contextual.RESERVED.search(text):
        return None
    span = span or contextual.unique_span(word, text)
    if span is None:
        return None
    text, span = contextual.focus_window(text, span)
    folded = text.casefold()
    if len(folded) != len(text):
        return None
    i = contextual.token_index(syntax.WORD, folded, span)
    words = syntax.terms(text)
    if i < 0 or len(words) < 3:
        return None
    left, right = words[:i], words[i + 1:]
    # Stop construction and subject evidence at clause boundaries.
    start = next((n + 1 for n in range(i - 1, -1, -1) if words[n] in ".,:;!?"), 0)
    end = next((n for n, w in enumerate(right) if w in ".,:;!?"), len(right))
    return left[start:], right[:end]


def constructed(gloss, word, prep):
    return bool(re.search(r"\b(?:constructed as|usually|often) " + re.escape(word + " " + prep) + r"\b", gloss))


def category(left, right, groups, hints, word):
    """Give a narrow local construction precedence over a weak lexical prior."""
    b, c = ([""] * 2 + left)[-2:]
    d, f = (right + ["", ""])[:2]
    if b in {"let", "lets", "make", "makes", "made", "help", "helped"} and c in OBJECTS:
        # 'made her happy' and 'made him captain' can take a complement.
        if "adj" not in groups and (b not in {"make", "makes", "made"} or not d):
            return "verb"
    if c in MODALS and b in {"i", "he", "she", "it", "we", "they", "you"}:
        return "verb"
    if (c == "and" and len(left) >= 3 and left[-3] == "to"
            and hints.get(b) == "VERB" and not d):
        return "verb"
    if not left and d in {"me", "him", "us", "them"}:
        return "verb"
    if not left and d in DETERMINERS and hints.get(f) == "NOUN" and "verb" in groups:
        return "verb"
    if d in {"is", "was", "has"} and (not left or c in DETERMINERS):
        return "noun"
    if c in DETERMINERS and hints.get(d) == "VERB" and d.endswith("ed") and hints.get(f) != "NOUN":
        return "noun"
    if c in LINKS and d in PREPOSITIONS and "adj" in groups:
        if any(constructed(s["definition"].casefold(), word, d) for s, _ in groups["adj"]):
            return "adj"
    if c in DETERMINERS and d == "and" and hints.get(f) == "ADJ" and hints.get(
            right[2] if len(right) > 2 else "") == "NOUN":
        return "adj"
    return None


def frame_bonus(pos, gloss, left, right, word):
    """Check argument structure and explicit restrictions in the definition."""
    before = left[-1] if left else ""
    after = right[0] if right else ""
    if after in PREPOSITIONS and constructed(gloss, word, after):
        return 12
    if pos == "verb":
        # An extracted object leaves an apparently intransitive infinitive.
        if before == "to" and len(left) > 1 and left[-2] in {"nothing", "something", "anything", "everything"}:
            if "oneself" in gloss:
                return -8
            if "something" in gloss:
                return 6
        if (after in OBJECTS | {"this", "that"} and right[1:2] == ["to"]
                and re.search(r"\b(account|debit|expense|payment|cost)\b", gloss)):
            return 7
    if pos == "adj":
        if after in EVENTS and re.search(r"\b(causing|producing|inducing|arousing|evoking)\b", gloss):
            return 8
        if before in LINKS or (before == "not" and len(left) > 1 and left[-2] in LINKS):
            if {"he", "she", "they", "we", "i", "you"}.intersection(left[-3:]):
                if re.match(r"(of a person|committed to|willing to|disposed to|inclined to)\b", gloss):
                    return 6
    if pos == "noun" and before in DETERMINERS and len(left) > 1:
        for verbs, nouns in SELECTION:
            if left[-2] in verbs and nouns.search(gloss):
                return 8
    return 0


def refine(groups, word, text, span, model, requested):
    """Return a protected category, if any. Keep explicit choices and form links."""
    local = window(word, text, span)
    if local is None:
        return None
    left, right = local
    available = dict(groups)
    preferred = None
    if not requested and len(groups) > 1 and not groups[0][1][0][0].get("inflection"):
        pos = category(left, right, available, model[0] if model else {}, word)
        if pos in available and not available[pos][0][0].get("inflection"):
            groups.sort(key=lambda group: group[0] != pos)
            preferred = pos

    neighbourhood = set(left[-12:] + right[:12]) - {word}
    domains = [terms for cues, terms in DOMAINS if len(cues & neighbourhood) >= 2]
    for pos, pairs in groups:
        if len(pairs) < 2 or pairs[0][0].get("inflection") or (requested and requested != pos):
            continue
        changed = False
        for sense, _ in pairs:
            if sense.get("inflection"):
                continue
            gloss = sense["definition"].casefold()
            bonus = frame_bonus(pos, gloss, left, right, word)
            if domains:
                terms = set(re.findall("[a-z]+", gloss)) - {word}
                if any(terms & domain for domain in domains):
                    bonus += 5
            if bonus:
                sense["contextScore"] = round(sense["contextScore"] + bonus, 4)
                changed = True
        if changed:
            pairs.sort(key=lambda pair: -pair[0]["contextScore"])
    return preferred


def collocations(pairs, word, text, span):
    """Break a near tie with a distinctive two-token frame in another example."""
    if len(pairs) < 2 or pairs[0][0].get("inflection"):
        return
    lead = pairs[0][0]["contextScore"]
    close = [s for s, _ in pairs[:5] if lead - s["contextScore"] < 4 and not s.get("inflection")]
    if len(close) < 2:
        return
    local = window(word, text, span)
    if local is None:
        return
    left, right = local
    if not left or not right:
        return
    before, after = left[-1], right[0]
    if before in DETERMINERS or after in DETERMINERS or not (before.isalpha() and after.isalpha()):
        return
    # Match both neighbours in the same example. Do not combine evidence
    # from two different sentences or reuse the sentence being queried.
    pattern = re.compile(r"\b" + r"\s+".join(map(re.escape, (before, word, after))) + r"\b")
    matches = [
        s for s in close
        if any(line.casefold() != text.casefold() and pattern.search(line.casefold())
               for line in s["examples"])
    ]
    if len(matches) == 1 and matches[0] is not close[0]:
        matches[0]["contextScore"] = round(matches[0]["contextScore"] + 4, 4)
        pairs.sort(key=lambda pair: -pair[0]["contextScore"])


# Require lexical content in addition to any grammatical frame. A determiner,
# auxiliary or preposition on its own cannot identify a reading.
FUNCTION = (OBJECTS | DETERMINERS | LINKS | MODALS | PREPOSITIONS |
            set("i he she we they who that did do does not and but or had have has "
                "will would been when if than then which as very just so there here".split()))


def shortlist_example(pairs, word, text, span):
    """Give a distinctive attested phrase a slot without deciding the winner."""
    if len(pairs) <= 8 or pairs[0][0].get("inflection"):
        return
    local = window(word, text, span)
    if not local:
        return
    left, right = local
    frames = []
    for side, following in ((left[-2:], False), (right[:2], True)):
        if len(side) != 2 or not all(w.isalpha() for w in side):
            continue
        if not any(len(w) >= 3 and w not in FUNCTION for w in side):
            continue
        phrase = [word, *side] if following else [*side, word]
        frames.append(re.compile(r"\b" + r"\s+".join(map(re.escape, phrase)) + r"\b", re.I))
    if not frames:
        return
    query = " ".join(text.casefold().split()).strip(".!? ")
    winner = None
    for sense, _ in pairs:
        if sense.get("inflection"):
            continue
        for line in sense["examples"]:
            if (sense.get("exampleSources", {}).get(line) == "lexcore-ai"
                    or not any(frame.search(line) for frame in frames)):
                continue
            evidence = " ".join(line.casefold().split()).strip(".!? ")
            if evidence == query:
                continue
            if winner is not None:
                return
            winner = sense
            break
    if winner is None:
        return
    # Preserve priors and the leader. The model still has to pick the sense.
    for i in range(8, len(pairs)):
        if pairs[i][0] is winner:
            pairs.insert(7, pairs.pop(i))
            return i
