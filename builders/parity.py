"""Compare every response of two engine checkouts on the same installed data.

    python3 -m builders.parity PATH/TO/BASE PATH/TO/HEAD

Use this for changes that must not alter results. Queries are chosen by hash
from the installed dictionary, so both checkouts and later runs see the same set.
"""
import argparse
from collections import Counter
from hashlib import blake2b
import json
import os
from pathlib import Path
import re
from statistics import median, quantiles
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

# Reviewed exceptions, spelling pairs, redirects and separable phrases.
FIXED = """affect better lead does saw mice went axes read offence offense colour color cheque organise
grey Polish polish March march may FAQ faq recieve affec giveup malapropisms belongings lives left
bank light charge run dictionary book draft its cosy unionize premiere give\\sup take\\soff turn\\soff
break\\sthe\\sice took\\sit\\sfor\\sgranted zzzzqx !!!""".split()
SENTENCES = (
    ("bank", "We sat on the river bank."), ("bank", "She deposited money at the bank."),
    ("saw", "I saw the bus."), ("turned", "She turned the light off."), ("off", "She turned the light off."),
    ("read", "I read yesterday."), ("draft", "I will draft the report."), ("polish", "She speaks Polish."),
    ("back", "They back it up."), ("colour", "The colour of the sky changed."), ("may", "May I come in?"),
    ("left", "They left the bank on the left."), ("bucket", "He kicked the bucket."),
    ("organised", "They organised the files."), ("light", "The light was fading."),
)
DESCRIPTIONS = ("fear of heights", "study of birds", "a person who makes bread", "strong desire to travel",
                "instrument for measuring temperature", "government by the people", "xyzqwrb")


def ranked(words, salt):
    return sorted(set(words), key=lambda w: blake2b(f"{salt}:{w}".encode(), digest_size=8).digest())


def queries(engine, words, contexts):
    """Plain, inflected, phrasal, misspelled and contextual requests."""
    fixed = [w.replace("\\s", " ") for w in FIXED]
    for word in fixed:
        yield {"action": "lookup", "query": word}
        yield {"action": "lookup", "query": word, "exact": True}
        yield {"action": "study", "query": word}
        yield {"action": "suggest", "query": word[:4]}
        yield {"action": "pronounce", "query": word}
    for word, line in SENTENCES:
        start = line.casefold().rindex(word.casefold())
        yield {"action": "lookup", "query": word, "context": line}
        yield {"action": "lookup", "query": word, "context": line, "span": [start, start + len(word)]}
        yield {"action": "lookup", "query": word, "context": line, "preview": True}
        yield {"action": "study", "query": word, "context": line}
    for text in DESCRIPTIONS:
        yield {"action": "reverse", "query": text}
    keys = [row[0] for row in engine.db.execute("select key from usage_hints")]
    single = ranked((w for w in keys if " " not in w), "word")
    common = ranked((row[0] for row in engine.db.execute("select word from frequency where zipf >= 350")), "common")
    phrases = ranked((w for w in keys if " " in w), "phrase")
    forms = ranked((row[0] for row in engine.db.execute("select form from forms")), "form")
    for group in (single, common, phrases, forms):
        for word in group[:words]:
            yield {"action": "lookup", "query": word}
    for word in common[:words // 4]:
        yield {"action": "study", "query": word}
        yield {"action": "analyze", "query": word}
        yield {"action": "lookup", "query": word, "limit": 1, "offset": 1, "fields": ["definition", "examples"]}
        if len(word) > 4:
            yield {"action": "lookup", "query": word[:2] + word[3] + word[2] + word[4:]}
    # Dictionary sentences, starting with everyday words and then phrases.
    remaining = contexts
    for word in (w for pair in zip(common or single, phrases + single) for w in pair):
        if not remaining:
            return
        result = engine.lookup(word, example_limit=None)
        lines = [line for g in result.get("groups", []) for s in g["senses"][:3] for line in s["examples"]
                 if len(line) <= 300 and len(re.findall(rf"\b{re.escape(word)}\b", line, re.I)) == 1]
        if lines:
            remaining -= 1
            yield {"action": "lookup", "query": word, "context": ranked(lines, word)[0]}


def answer(job):
    """Run in the checkout named by PYTHONPATH."""
    from lexcore import LexCore

    with LexCore() as engine, open(job, encoding="utf-8") as stream:
        for line in stream:
            request = json.loads(line)
            started = time.perf_counter()
            try:
                reply = getattr(engine, request.pop("action"))(request.pop("query"), **request)
            except Exception as error:
                reply = {"raised": type(error).__name__, "text": str(error)}
            elapsed = time.perf_counter() - started
            print(json.dumps([round(elapsed * 1000, 3), reply], sort_keys=True))
        for model in (engine.sense_model, engine.sense_model and engine.sense_model.teacher):
            if model and getattr(model, "failed", model.disabled):
                raise SystemExit("Inference failed. The comparison is incomplete.")


def differences(old, new, path=""):
    if type(old) is not type(new):
        yield path, old, new
    elif isinstance(old, dict):
        for key in sorted(old.keys() | new.keys()):
            if key not in old or key not in new:
                yield f"{path}.{key}", old.get(key, "(absent)"), new.get(key, "(absent)")
            else:
                yield from differences(old[key], new[key], f"{path}.{key}")
    elif isinstance(old, list) and len(old) == len(new):
        for index, pair in enumerate(zip(old, new)):
            yield from differences(*pair, f"{path}[{index}]")
    elif old != new:
        yield path, old, new


def run(checkout, jobs, output):
    env = {**os.environ, "PYTHONPATH": str(Path(checkout).resolve() / "engine")}
    with output.open("w", encoding="utf-8") as stream:
        subprocess.run([sys.executable, "-B", __file__, "--answer", str(jobs)], stdout=stream, env=env, check=True)


def compare(base, head, words, contexts, shown=20):
    from lexcore import LexCore

    with TemporaryDirectory() as folder:
        jobs, old, new = (Path(folder) / name for name in ("jobs", "old", "new"))
        with LexCore(use_senses=False) as engine:
            requests = list(queries(engine, words, contexts))
        jobs.write_text("".join(json.dumps(r) + "\n" for r in requests), encoding="utf-8")
        run(base, jobs, old)
        run(head, jobs, new)
        with old.open(encoding="utf-8") as left, new.open(encoding="utf-8") as right:
            changed, times = Counter(), {}
            for request, before, after in zip(requests, left, right, strict=True):
                (before_ms, before), (after_ms, after) = json.loads(before), json.loads(after)
                kind = "contextual" if request.get("context") else request["action"]
                times.setdefault(kind, []).append((before_ms, after_ms))
                if before == after:
                    continue
                changed[kind] += 1
                if changed.total() <= shown:
                    print("CHANGED", json.dumps(request))
                    for path, a, b in list(differences(before, after))[:4]:
                        print(f"  {path}: {json.dumps(a)[:160]} -> {json.dumps(b)[:160]}")
    for kind, rows in times.items():
        text = f"{kind}: {len(rows)} compared, {changed[kind]} changed"
        if len(rows) >= 20:
            pair = [(median(v), quantiles(v, n=20)[-1]) for v in zip(*rows)]
            text += ", median/P95 ms {:.1f}/{:.1f} -> {:.1f}/{:.1f}".format(*pair[0], *pair[1])
        print(text)
    return changed.total()


if __name__ == "__main__":
    if sys.argv[1:2] == ["--answer"]:
        answer(sys.argv[2])
        raise SystemExit
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("base", type=Path)
    parser.add_argument("head", type=Path)
    parser.add_argument("--words", type=int, default=1500, help="Plain lookups per category")
    parser.add_argument("--contexts", type=int, default=300, help="Sentences")
    args = parser.parse_args()
    raise SystemExit(bool(compare(args.base, args.head, args.words, args.contexts)))
