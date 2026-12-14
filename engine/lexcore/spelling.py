"""Candidate indexes and deterministic, bounded spelling suggestions."""

import json
import re
from difflib import SequenceMatcher

from . import codec


def phonetic(word):
    # A light English Soundex variant for suggestions only.
    word = (
        word.replace("ph", "f")
        .replace("ght", "t")
        .replace("kn", "n")
        .replace("wr", "r")
    )
    if not word.isascii() or not word.isalpha():
        return ""
    groups = ("bfpv", "cgjkqsxz", "dt", "l", "mn", "r")
    prev = None
    code = word[0]
    for i, c in enumerate(word):
        k = next((str(j) for j, g in enumerate(groups) if c in g), "")
        if i and k and k != prev:
            code += k
        prev = k
    return code[:6]


def grams(word):
    padded = "^" + word + "$"
    return sorted({padded[i : i + 3] for i in range(len(padded) - 2)})


def deletions(word):
    return {word} | {word[:i] + word[i + 1 :] for i in range(len(word))}


def transposed(a, b):
    if len(a) != len(b) or a == b:
        return False
    diffs = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
    return (
        len(diffs) == 2
        and diffs[1] == diffs[0] + 1
        and a[diffs[0]] == b[diffs[1]]
        and a[diffs[1]] == b[diffs[0]]
    )


def nearby(db, key):
    """Offer common insertions for rare valid words without overriding the entry."""
    rows = db.execute(
        "SELECT word, score FROM edits JOIN vocab USING(id) "
        "WHERE short=? AND length(word)=? AND score>=300 "
        "ORDER BY score DESC, word LIMIT 24", (key, len(key) + 1))
    phone = phonetic(key)
    # SQL already orders ties by frequency and spelling.
    candidates = [word for word, _ in rows if word.isalpha()]
    return sorted(candidates, key=lambda word: phonetic(word) != phone)[:2]


def single_edit(key, candidate):
    """A single substitution or insertion/deletion, including doubled letters."""
    if len(key) == len(candidate):
        return sum(a != b for a, b in zip(key, candidate)) == 1
    if abs(len(key) - len(candidate)) != 1:
        return False
    short, long = sorted((key, candidate), key=len)
    i = next((i for i, (a, b) in enumerate(zip(short, long)) if a != b), len(short))
    return short[i:] == long[i + 1:]


def correct(db, key, limit=8):
    if not key or len(key) > 60:
        return []
    hits = {}

    def collect(sql, args):
        for w, f in db.execute(sql, args):
            if w != key and abs(len(key) - len(w)) <= max(3, len(key) // 4):
                hits[w] = f

    if len(key) <= 22:
        edits = sorted(deletions(key))
        names = ",".join("?" for _ in edits)
        collect(
            f"select word,score from edits join vocab using(id) where short in ({names}) order by score desc,id limit 500",
            edits,
        )
    phone = phonetic(key)
    if phone:
        collect(
            "select word,score from vocab where phone=? order by score desc,id limit 80",
            (phone,),
        )
    if len(key) >= 4:
        triples = grams(key)
        names = ",".join("?" for _ in triples)
        collect(
            f"""select word,score from (select id,count(*) n from grams where gram in ({names})
        group by id order by n desc,id limit 120) join vocab using(id)""",
            triples,
        )

    def score(w):
        ratio = SequenceMatcher(None, key, w, autojunk=False).ratio()
        return (
            ratio
            + 0.16 * transposed(key, w)
            + 0.08 * (len(key) >= 5 and single_edit(key, w))
            + 0.00042 * min(600, hits[w])
            + 0.11 * bool(phone and phone == phonetic(w))
            + 0.035 * (key[:2] == w[:2])
        )

    return sorted(hits, key=lambda w: (-score(w), w))[:limit]


def frequency(db, w):
    row = db.execute("select zipf from frequency where word=?", (w,)).fetchone()
    return row[0] if row else 0


def lemmas(db, key):
    known = {
        w: "wiktionary"
        for (w,) in db.execute("select lemma from forms where form=?", (key,))
    }
    for (w,) in db.execute("select lemma from exceptions where form=?", (key,)):
        known[w] = "wordnet"
    guesses = []
    if key.endswith("'s"):
        guesses.append(key[:-2])
    for ending in ("s", "es", "ing", "ed", "er", "est", "ies", "ied", "ier", "iest"):
        if not key.endswith(ending):
            continue
        stem = key[: -len(ending)]
        if len(stem) < 2:
            continue
        if ending.startswith("i") and ending != "ing":
            guesses.append(stem + "y")
        elif ending in ("s", "es"):
            guesses.append(stem)
        else:
            guesses.extend([stem, stem + "e"])
            if stem[-1] == stem[-2]:
                guesses.append(stem[:-1])
    known.pop(key, None)

    def valid(w):
        return (
            w != key
            and db.execute("select 1 from entries where key=?", (w,)).fetchone()
        )

    candidates = [w for w in known if valid(w)]
    if not candidates and not db.execute("SELECT 1 FROM entries WHERE key=?", (key,)).fetchone():
        for w in dict.fromkeys(guesses):
            if valid(w) and frequency(db, w) >= 300:
                candidates.append(w)
                known[w] = "rule"
    return [
        {"lemma": w, "source": known[w]}
        for w in sorted(candidates, key=lambda w: (-frequency(db, w), w))
    ]


OBJECTS = set("it them him her us me you something someone this that these those".split())
DETERMINERS = set("a an the my your his her its our their some this that these those".split())
PARTICLES = set("up down on off in out apart away back through around over across along together forward aside into about".split())


# A transitive reading is weaker evidence than a separation label.
# Require a bounded object and evidence that the particle ends the span.
OBJECT_PRONOUNS = frozenset("me you him her it us them".split())
RESULT_PARTICLES = frozenset("up down off out away back apart".split())
INFERRED_PARTICLES = RESULT_PARTICLES | {"on", "in", "over"}
REFLEXIVES = frozenset("myself yourself himself herself itself ourselves yourselves themselves oneself".split())
SINGLE_OBJECTS = OBJECT_PRONOUNS | REFLEXIVES | {"this", "that", "these", "those"}
PREPOSITIONS = frozenset("on off in over into through around down up".split())

FOLLOWERS = frozenset("""
and but or nor yet so if because although when while before after until unless then
to by for with from as at into about without during despite since
""".split())


def particle_boundary(next_token, following=""):
    return (not next_token or next_token in ".!?;:,\n" or next_token in FOLLOWERS
            or next_token in {"last", "next", "this", "every"}
            and following in {"morning", "evening", "night", "week", "month", "year"})


def separation(db, phrase):
    """Check the dictionary's own usage labels before allowing a gap."""
    labels = set()
    transitive = False
    for raw, in db.execute("select entry from entries where key=?", (phrase,)):
        entry = json.loads(codec.unpack(raw))
        for sense in entry["senses"]:
            labels.update(sense["tags"])
            if entry["pos"] in {"verb", "phrasal"} and {"transitive", "ambitransitive"}.intersection(sense["tags"]):
                transitive = True
    for label in ("separable", "inseparable"):
        if label in labels:
            return label
    return "transitive" if transitive else ""


def named_object(db, tokens, particle, boundary):
    """Require both capitalization and a dictionary name before a final particle."""
    if not boundary or particle not in RESULT_PARTICLES or len(tokens) != 1:
        return False
    word = tokens[0]
    if not word.istitle() and not word.isupper():
        return False
    return any(json.loads(codec.unpack(raw))["pos"] == "name"
               for raw, in db.execute("select entry from entries where key=?", (word.casefold(),)))


def allows_gap(db, phrase, gap, *, boundary=True, named=False):
    label = separation(db, phrase)
    if label == "separable":
        return True
    if not boundary or label != "transitive":
        return False
    particle = phrase.partition(" ")[2]
    # "Pass the office phone number along to ..." has a bounded noun
    # compound. Avoid inferring a particle before a path or destination.
    if particle == "along":
        return (2 <= len(gap) <= 4 and gap[0] in DETERMINERS
                and all(noun_entry(db, word) for word in gap[1:]))
    if particle not in INFERRED_PARTICLES or not gap:
        return False
    if len(gap) == 1:
        return named or gap[0] in SINGLE_OBJECTS
    if len(gap) == 2 and gap[0] in OBJECT_PRONOUNS and gap[1] in {"all", "both"}:
        return True
    return (particle in {"up", "off", "apart", "away", "out"} and len(gap) <= 3
            and gap[0] in DETERMINERS - {"a", "an", "some"} and noun_entry(db, gap[-1]))


def preferred_gaps(db, matches):
    # An explicit separation label outranks an inferred gap on a competing
    # lemma. Both "lie" and "lay" can appear among the candidates for "laid".
    if len(matches) < 2:
        return matches
    return sorted(matches, key=lambda phrase: separation(db, phrase) != "separable")


def noun_entry(db, word):
    return any(json.loads(codec.unpack(raw))["pos"] == "noun"
               for raw, in db.execute("select entry from entries where key=?", (word,)))


def object_gap(db, words):
    if words in (["each", "other"], ["one", "another"]):
        return True
    if len(words) == 2 and words[0] in OBJECT_PRONOUNS and words[1] in {"all", "both"}:
        return True
    if len(words) == 4 and words[0] in DETERMINERS and words[2] == "of":
        return noun_entry(db, words[1]) and noun_entry(db, words[3])
    if len(words) == 1:
        if words[0] in OBJECTS or words[0] in REFLEXIVES:
            return True
        # Bare plurals can be objects, as in "puts people down".
        return bool(db.execute(
            """select 1 from exceptions where form=? and pos='noun' and lemma != form
               union all select 1 from forms join usage_hints on lemma=key
               where form=? and pos='noun' and lemma != form limit 1""",
            (words[0], words[0])).fetchone())
    if not 2 <= len(words) <= 4 or words[0] not in DETERMINERS:
        return False
    if any(t in {"and", "or", "but", "to", "was", "is", "are", "of", "that"} for t in words[1:]):
        return False
    hint = db.execute("select pos from usage_hints where key=?", (words[-1],)).fetchone()
    if not hint or hint[0] == "noun":
        return True
    # A word primarily used as a verb may still be a noun after a determiner.
    return noun_entry(db, words[-1])


# A particle can instead introduce a route. Require a motion or sight
# verb and a nearby path noun, so "turn down the offer" still qualifies.
PATHS = frozenset("""
street road lane avenue alley path trail stairs staircase steps slope hill mountain
ramp driveway bridge tunnel chimney corridor hallway river track sidewalk highway
""".split())
MOTION = frozenset("turn walk drive run ride go come hurry climb head move look travel cycle march".split())
POSSESSIVES = frozenset("my your his her its our their".split())
TAIL_PREPOSITIONS = frozenset("of to with for on at from into".split())


def literal_use(head, rest):
    """Strong local evidence for a physical object, tool or direction."""
    if head in MOTION and rest and rest[0] in PREPOSITIONS | {"across", "along"}:
        if len(rest) > 2 and rest[1] in DETERMINERS:
            for token in rest[2:5]:
                if token in PATHS:
                    return True
                if token in FOLLOWERS or not token.isalpha():
                    break
    if head == "sit" and len(rest) >= 4 and rest[:3] == ["on", "the", "fence"]:
        return rest[3] in {"beside", "above", "below", "behind", "near"}
    if len(rest) < 3 or rest[0] != "the":
        return False
    if (head, rest[1]) in {("spill", "beans"), ("kick", "bucket")}:
        return rest[2] in {"across", "onto", "into", "through", "against", "under"}
    if (head, rest[1]) in {("break", "ice"), ("hit", "sack")} and rest[2] == "with":
        for word in rest[3:6]:
            if not word.isalpha() or word in FOLLOWERS:
                break
            if word in {"hammer", "axe", "pick", "shovel", "fist", "bat", "stick", "mallet"}:
                return True
    return False


def intervening_adverb(db, token):
    return token.endswith("ly") and db.execute(
        "select pos from usage_hints where key=?", (token,)
    ).fetchone() == ("adv",)


def phrase_tails(db, tail, variants):
    """Keep exact wording first. Try bounded dictionary templates, never a product of lemmas."""
    yield tail
    if len(tail) < 2:
        return
    if any(w in POSSESSIVES for w in tail):
        template = ["one's" if w in POSSESSIVES else w for w in tail]
        yield template
        # Plural subjects often bring a plural object ("their acts together").
        for i in range(1, len(template)):
            if template[i - 1] == "one's" and template[i].endswith("s"):
                for root in variants(template[i]):
                    if root != template[i]:
                        yield template[:i] + [root] + template[i + 1:]
    if tail[0] == "and":
        for root in variants(tail[1]):
            if root != tail[1]:
                yield ["and", root] + tail[2:]
    for i in range(1, len(tail) - 1):
        if tail[i - 1] == "than" and tail[i] in {"i", "you", "he", "she", "we", "they"}:
            for modal in variants(tail[i + 1]):
                yield tail[:i] + ["one", modal] + tail[i + 2:]
    if len(tail) == 3 and tail[-1] in TAIL_PREPOSITIONS:
        for i in (0, 1):
            if tail[1 - i] in PARTICLES and intervening_adverb(db, tail[i]):
                yield [tail[1 - i], tail[-1]]


def resolve(db, key, *, original=""):
    if db.execute("select 1 from entries where key=?", (key,)).fetchone():
        return key, "exact"
    words = key.split()
    if 1 < len(words) <= 12:
        if len(words) >= 3:
            def roots(token):
                return [r["lemma"] for r in lemmas(db, token)[:3]] + [token]

            for tail in phrase_tails(db, words[1:], roots):
                if tail == words[1:]:
                    continue
                for head in roots(words[0]):
                    phrase = " ".join([head, *tail])
                    if db.execute("select 1 from entries where key=?", (phrase,)).fetchone():
                        return phrase, "phrase"
        suffix = 2 if words[-2] in PARTICLES and words[-1] in TAIL_PREPOSITIONS else 1
        named = named_object(db, original.split()[1:-suffix], words[-1], True) if suffix == 1 else False
        if words[-suffix] in PARTICLES and (named or object_gap(db, words[1:-suffix])):
            matches = []
            for verb in [words[0], *(r["lemma"] for r in lemmas(db, words[0])[:3])]:
                phrase = " ".join([verb, *words[-suffix:]])
                if allows_gap(db, phrase, words[1:-suffix], named=named):
                    matches.append(phrase)
            if matches:
                return preferred_gaps(db, matches)[0], "phrase"
        variants = [words]
        if len(words) > 2 and words[1] in OBJECTS and (
            len(words) > 3 or db.execute(
                "select 1 from sqlite_master where name='reading_list'"
            ).fetchone()
        ):
            variants.append(words[:1] + words[2:])
        for parts in variants:
            for i, part in enumerate(parts):
                for root in ([part] if i == 0 else []) + [
                    x["lemma"] for x in lemmas(db, part)[:4]
                ]:
                    candidate = " ".join(parts[:i] + [root] + parts[i + 1 :])
                    if db.execute(
                        "select 1 from entries where key=?", (candidate,)
                    ).fetchone():
                        if parts is not words and separation(db, candidate) == "inseparable":
                            continue
                        return candidate, "phrase"
    joined = db.execute(
        "select word from joined where fold=? order by word limit 2",
        (key.replace(" ", "").replace("-", ""),),
    ).fetchall()
    if len(joined) == 1:
        return joined[0][0], "spacing"
    return key, "unresolved"


def inflections_in(db, head, candidates):
    slots = ",".join("?" for _ in candidates)
    return {form for form, in db.execute(
        f"select form from forms where form in ({slots}) and lemma=? "
        f"union select form from exceptions where form in ({slots}) and lemma=?",
        (candidates + [head]) * 2)}


def phrase_context(db, phrase, sentence):
    """Exclude the inflected head of a linked expression from topic evidence."""
    head = phrase.split()[0]
    words = list(re.finditer(r"[^\W\d_]+(?:['-][^\W\d_]+)*", sentence))
    # Use indexed form lookups. Avoid scanning the entire inflection table.
    candidates = list(dict.fromkeys(m[0].casefold() for m in words))[:300]
    if not candidates or head in candidates:
        return sentence
    variants = inflections_in(db, head, candidates)
    for match in words:
        if match[0].casefold() in variants:
            return sentence[:match.start()] + head + sentence[match.end():]
    return sentence


def expressions(db, key, context, *, separated=None):
    """Return attested expressions around an explicitly selected token."""
    tokens = re.findall(
        r"[^\W\d_]+(?:['-][^\W\d_]+)*|[.!?;:,\n]", context.replace("’", "'")
    )
    parts = [token.casefold() for token in tokens]
    if key not in parts and key.isalpha():
        # A caller may pass a lemma with a sentence containing only its inflection.
        candidates = sorted(set(parts))[:300]
        if not candidates:
            return []
        inflected = inflections_in(db, key, candidates)
        parts = [key if part in inflected else part for part in parts]
    if key not in parts:
        return []
    found = []
    roots = {}

    def variants(token):
        if token not in roots:
            roots[token] = [row["lemma"] for row in lemmas(db, token)[:3]] + [token]
        return roots[token]
    # Bound work on repetitive input while checking later uses of the word.
    indices = [i for i, token in enumerate(parts) if token == key][:16]
    # A particle may follow a pronoun or a short object. Check both ends
    # of the expression and require a compatible dictionary entry.
    split = []
    unlikely = set()
    anchors = set(indices)
    if key in TAIL_PREPOSITIONS:
        anchors.update(i - 1 for i in indices if i and parts[i - 1] in PARTICLES)
    for i in sorted(anchors):
        for distance in range(2, 6):
            starts = [i] if i in indices else []
            if parts[i] in PARTICLES:
                starts.append(i - distance)
            for j in starts:
                end = j + distance
                if j < 0 or end >= len(parts) or parts[end] not in PARTICLES:
                    continue
                # "Put the book on the table" uses a preposition, not "put on".
                if (parts[end] in PREPOSITIONS
                        and end + 1 < len(parts) and parts[end + 1] in DETERMINERS):
                    if distance == 2 and parts[j + 1] in OBJECTS:
                        unlikely.update(verb + " " + parts[j + 1] for verb in variants(parts[j]))
                    continue
                span = parts[j:end + 1]
                boundary = end + 1 == len(parts) or particle_boundary(*parts[end + 1:end + 3])
                named = named_object(db, tokens[j + 1:end], parts[end], boundary)
                if any(len(t) == 1 and not t.isalpha() for t in span) or not (named or object_gap(db, span[1:-1])):
                    continue
                # Compare lemmas within this span only. A more distant verb
                # may describe a different action with the same particle.
                matches = []
                for verb in variants(parts[j]):
                    suffixes = [parts[end]] if i in indices else []
                    if end + 1 < len(parts) and parts[end + 1] in TAIL_PREPOSITIONS:
                        suffixes.insert(0, " ".join(parts[end:end + 2]))
                    for suffix in suffixes:
                        phrase = verb + " " + suffix
                        if phrase not in split and allows_gap(db, phrase, span[1:-1], boundary=boundary, named=named):
                            if phrase not in matches:
                                matches.append(phrase)
                split.extend(preferred_gaps(db, matches))
    checked = set(split) | unlikely
    # Suppress shorter overlaps too, e.g. "sit on" inside a literal fence scene.
    blocked = set()
    for i in indices:
        for start in range(max(0, i - 3), i + 1):
            rest = parts[start + 1:start + 7]
            if any(literal_use(head, rest) for head in variants(parts[start])):
                blocked.update(range(start, start + (4 if rest[:3] == ["on", "the", "fence"] else 2)))
    for size in range(min(7, len(parts)), 1, -1):
        for i in indices:
            for j in range(max(i - size + 1, 0), min(i + 1, len(parts) - size + 1)):
                if j in blocked or any(len(t) == 1 and not t.isalpha() for t in parts[j:j + size]):
                    continue
                for tail in phrase_tails(db, parts[j + 1:j + size], variants):
                    for form in variants(parts[j]):
                        phrase = " ".join([form, *tail])
                        if phrase in checked:
                            continue
                        checked.add(phrase)
                        if db.execute("SELECT 1 FROM entries WHERE key=?", (phrase,)).fetchone():
                            found.append(phrase)
    if separated is not None:
        separated.update(split)
    # An attested full idiom outranks an inferred gap within it.
    if split:
        return sorted(split + found, key=lambda phrase: -phrase.count(" "))
    return found
