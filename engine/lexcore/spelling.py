"""Candidate indexes and deterministic, bounded spelling suggestions."""

import re
from difflib import SequenceMatcher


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


def resolve(db, key):
    if db.execute("select 1 from entries where key=?", (key,)).fetchone():
        return key, "exact"
    words = key.split()
    if 1 < len(words) <= 12:
        variants = [words]
        if len(words) > 2 and words[1] in {
            "it",
            "them",
            "him",
            "her",
            "us",
            "me",
            "you",
            "something",
            "someone",
        }:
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
                        return candidate, "phrase"
    joined = db.execute(
        "select word from joined where fold=? order by word limit 2",
        (key.replace(" ", "").replace("-", ""),),
    ).fetchall()
    if len(joined) == 1:
        return joined[0][0], "spacing"
    return key, "unresolved"


def expressions(db, key, context):
    """Return attested expressions around an explicitly selected token."""
    parts = re.findall(
        "[^\\W\\d_]+(?:['-][^\\W\\d_]+)*", context.replace("’", "'").casefold()
    )
    if key not in parts and key.isalpha():
        # A caller may pass a lemma with a sentence containing only its inflection.
        candidates = sorted(set(parts))[:300]
        if not candidates:
            return []
        slots = ",".join("?" for _ in candidates)
        variants = {form for form, in db.execute(
            f"select form from forms where form in ({slots}) and lemma=? "
            f"union select form from exceptions where form in ({slots}) and lemma=?",
            (candidates + [key]) * 2)}
        parts = [key if part in variants else part for part in parts]
    if key not in parts:
        return []
    found = []
    roots = [a["lemma"] for a in lemmas(db, key)[:3]]
    # Bound work on repetitive input while checking later uses of the word.
    indices = [i for i, token in enumerate(parts) if token == key][:16]
    checked = set()
    for size in range(min(7, len(parts)), 1, -1):
        for i in indices:
            for j in range(max(i - size + 1, 0), min(i + 1, len(parts) - size + 1)):
                forms = [*roots, parts[j]] if parts[j] == key else [parts[j]]
                for form in forms:
                    phrase = " ".join([form] + parts[j + 1 : j + size])
                    if phrase in checked:
                        continue
                    checked.add(phrase)
                    if db.execute("SELECT 1 FROM entries WHERE key=?", (phrase,)).fetchone():
                        found.append(phrase)
    return found
