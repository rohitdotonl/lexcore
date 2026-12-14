"""Optional second pass over the selected grammatical category."""

import hashlib
import json
import math
import os
import re
import selectors
import site
import subprocess
import sys
from contextlib import suppress
from functools import cached_property
from pathlib import Path

from . import register

TARGET = re.compile(r"\b[^\W\d_]+\b")
RESERVED = re.compile(r"\*|\[(?:MASK|CLS|SEP|PAD|UNK|unused\d+)\]", re.IGNORECASE)


def marked(word, text):
    """Mark one occurrence, reject ambiguous or pre-marked text."""
    if not word.isalpha() or RESERVED.search(text):
        return ""
    hits = list(TARGET.finditer(text))
    if not 3 <= len(hits) <= 100:
        return ""
    matches = [hit for hit in hits if hit[0].casefold() == word]
    if len(matches) != 1:
        return ""
    hit = matches[0]
    return text[: hit.start()] + "*" + hit[0] + "*" + text[hit.end() :]


OLDER_USAGE = frozenset({"obsolete", "archaic", "dated"})


def close_readings(first, second, excluded):
    """Flag a close pair after a real model comparison. Scores are not probabilities."""
    # Offer a short fallback for older language without changing historical lookups.
    older = OLDER_USAGE.intersection(first["tags"])
    limit = 15 if older else 5
    if not 0 <= first["contextScore"] - second["contextScore"] <= limit:
        return False
    for sense, blocked in ((first, excluded - older), (second, excluded)):
        if sense.get("inflection") or blocked.intersection(sense["tags"]):
            return False
        if set(sense["tags"]) & {"offensive", "vulgar", "derogatory", "slur"}:
            return False
        if re.match(r"alternative |misspelling |synonym of |abbreviation of ", sense["definition"], re.I):
            return False
    return len(second["definition"]) <= 100


def surface_form(word, evidence, original):
    forms = [
        a[0].casefold()
        for a, b in zip(TARGET.finditer(original), TARGET.finditer(evidence))
        if a[0] != b[0] and b[0] == word
    ]
    return forms[0] if len(forms) == 1 else None


def rank_sentence(predict, pairs, word, evidence, original):
    """Keep explicit form links and use the reader's original verb tense."""
    if not pairs or pairs[0][0].get("inflection"):
        return False
    if original == evidence:
        return refine(predict, pairs, word, original)
    # sentence_form replaced one attested inflection. Preserve its spelling
    # in the model prompt. Keep a short list when the lexical evidence is strong.
    form = surface_form(word, evidence, original)
    if not form:
        return False
    clear = len(pairs) >= 2 and pairs[0][0]["contextScore"] - pairs[1][0]["contextScore"] >= 2
    return refine(predict, pairs, form, original, limit=4 if clear else 8)


def valid_scores(values, count):
    return (
        isinstance(values, list)
        and 3 <= len(values) <= count + 1
        and all(type(x) in (float, int) and math.isfinite(x) for x in values)
        and values[-1] < max(values[:-1])
    )


def balance_pair(predict, line, options, pairs, values):
    """Average both presentation orders only for a complete, close binary choice."""
    if len(pairs) != 2:
        return values
    prior = pairs[0][0]["contextScore"] - pairs[1][0]["contextScore"]
    gap = prior + 5 * (values[0] - values[1])
    if abs(gap) > 6.25:
        return values
    reverse = predict(line, options[::-1])
    if not valid_scores(reverse, 2):
        return values
    return [(values[0] + reverse[1]) / 2, (values[1] + reverse[0]) / 2, values[-1]]


def definitions(pairs):
    options = []
    for sense, _ in pairs:
        gloss = sense["definition"]
        if len(gloss) > 500 or RESERVED.search(gloss):
            break
        options.append(" ".join(gloss.split()))
    return options


def extend_shortlist(predict, line, pairs, count, priors):
    """Compare unscored definitions with both leaders in the same prompt."""
    # Keep a decisive result, using the same separation as the base-form preview.
    if count >= len(pairs) or pairs[0][0]["contextScore"] - pairs[1][0]["contextScore"] >= 12:
        return
    candidates = pairs[:2] + pairs[count:count + 6]
    options = definitions(candidates)
    if len(options) < 3:
        return
    values = predict(line, options)
    if not valid_scores(values, len(options)) or len(values) < 4:
        return
    # Logits from different prompts are not directly comparable. Reuse only
    # the margin against the stronger anchor, including the original evidence.
    scores = [priors[id(s)] + 5 * v for (s, _), v in zip(candidates, values[:-1])]
    winner = max(range(2, len(scores)), key=scores.__getitem__)
    lead = scores[winner] - max(scores[:2])
    if lead >= 7.5:
        sense = candidates[winner][0]
        sense["contextScore"] = round(pairs[0][0]["contextScore"] + lead, 4)
        pairs.sort(key=lambda pair: -pair[0]["contextScore"])


def refine(predict, pairs, word, sentence, *, limit=8):
    if len(pairs) < 2:
        return False
    return refine_line(predict, pairs, marked(word, sentence), limit=limit)


def refine_line(predict, pairs, line, *, limit=8):
    """Score a validated sentence with a single marked target span."""
    if len(pairs) < 2 or not line:
        return False
    options = definitions(pairs[:limit])
    if len(options) < 2:
        return False
    values = predict(line, options)
    if not valid_scores(values, len(options)):
        return False
    values = balance_pair(predict, line, options, pairs, values)
    count = len(values) - 1
    priors = {id(s): s["contextScore"] for s, _ in pairs} if count < len(pairs) else {}
    for (sense, _), value in zip(pairs, values[:-1]):
        # A nonnegative adjustment keeps unscored tail readings behind the shortlist.
        sense["contextScore"] = round(sense["contextScore"] + 5 * (value - min(values[:-1])), 4)
    pairs.sort(key=lambda pair: -pair[0]["contextScore"])
    extend_shortlist(predict, line, pairs, count, priors)
    return True


# Only load the reviewed graph and tokenizer. No model scripts or plugins.
FILES = {
    "sense.onnx": "210422ddd53f92649b7200477d6cca7532ed3b563302a127a3957569909043a2",
    "tokenizer.json": "c4d6854a74370769dcf674360468feb68f80d5c14ab4e9ebe388914f1e646a34",
    "answer_letters.json": "02915f504301a324efb024fafe468944c652d684ea4092655abfb37f112c8650",
}


def runtime_path():
    return Path(site.getusersitepackages()) / "_lexcore_ettin"


def verified(bundle):
    for name, digest in FILES.items():
        with (bundle / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                return False
    return True


class LocalModel:
    """One lazy isolated CPU process per reader. Fail back to ordinary ranking."""

    def __init__(self, bundle, runtime=None, *, signature=None):
        self.signature = signature
        self.bundle = bundle
        self.runtime = runtime or runtime_path()
        self.worker = None
        self.disabled = False

    @cached_property
    def register_weights(self):
        return register.load(self.bundle / "register.json", self.signature) if self.signature else {}

    def __del__(self):
        self.close()

    def close(self):
        child, self.worker = self.worker, None
        if child is not None:
            with suppress(OSError):
                child.stdin.close()
            try:
                child.wait(timeout=1)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
            child.stdout.close()

    def receive(self, timeout):
        with selectors.DefaultSelector() as poll:
            poll.register(self.worker.stdout, selectors.EVENT_READ)
            if not poll.select(timeout):
                raise TimeoutError
            return self.worker.stdout.readline(4096)

    def __call__(self, line, definitions):
        if self.disabled:
            return None
        try:
            if self.worker is None:
                if not self.runtime.is_dir() or not verified(self.bundle):
                    raise ValueError("Missing runtime or invalid model")
                self.worker = subprocess.Popen(
                    [
                        sys.executable,
                        "-I",
                        "-S",
                        "-B",
                        str(Path(__file__).with_name("sense_worker.py")),
                        str(self.runtime),
                        str(self.bundle),
                    ],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL,
                    env={
                        **os.environ,
                        "OPENBLAS_NUM_THREADS": "1",
                        "OMP_NUM_THREADS": "1",
                        "TOKENIZERS_PARALLELISM": "false",
                        "HF_HUB_OFFLINE": "1",
                    },
                )
                if self.receive(15) != b"ready\n":
                    raise ValueError("Could not load offline model")
            payload = json.dumps([line, definitions]).encode() + b"\n"
            self.worker.stdin.write(payload)
            self.worker.stdin.flush()
            return json.loads(self.receive(5))
        except (OSError, ValueError, subprocess.SubprocessError):
            self.disabled = True
            self.close()
            return None
