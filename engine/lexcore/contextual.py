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
import time
from collections import OrderedDict
from contextlib import suppress
from functools import cached_property
from pathlib import Path

from . import register

TARGET = re.compile(r"\b[^\W\d_]+\b")
RESERVED = re.compile(r"\*|\[(?:MASK|CLS|SEP|PAD|UNK|unused\d+)\]", re.IGNORECASE)
BREAK = re.compile(r"[.!?\n]")


def unique_span(word, text):
    """Check the whole paragraph before cropping, even for repeats in one sentence."""
    matches = (h.span() for h in TARGET.finditer(text) if h[0].casefold() == word)
    first = next(matches, None)
    return first if next(matches, None) is None else None


def focus_window(text, span, max_words=80):
    """Grow from the target sentence, keeping complete neighbours when they fit."""
    start, end = span
    hits = list(TARGET.finditer(text))
    if len(hits) <= max_words:
        return text, span
    target = next((i for i, h in enumerate(hits) if h.span() == span), -1)
    if target < 0:
        return text, span
    edges = [0]
    for i in range(1, len(hits)):
        if BREAK.search(text, hits[i - 1].end(), hits[i].start()):
            edges.append(i)
    edges.append(len(hits))
    right = next(i for i, edge in enumerate(edges) if edge > target)
    left = right - 1
    # Keep the five-token syntax neighbourhood when the sentence is
    # very short. Longer sentences already provide their own context.
    while edges[right] - edges[left] < 5:
        before = left > 0 and edges[right] - edges[left - 1] <= max_words
        after = right + 1 < len(edges) and edges[right + 1] - edges[left] <= max_words
        if before and (not after or target - edges[left] < edges[right] - target):
            left -= 1
        elif after:
            right += 1
        else:
            break
    lo, hi = edges[left], edges[right]
    if hi - lo > max_words:
        # Only the target sentence itself is too long. Stay within it.
        lo = max(lo, min(target - max_words // 2, hi - max_words))
        hi = lo + max_words
    elif hi - lo < 3 and max_words >= 3:
        # A very short target between two oversized neighbours still
        # needs three words for scoring. Trim only the neighbours.
        lo = max(0, min(target - max_words // 2, len(hits) - max_words))
        hi = lo + max_words
    a = hits[lo].start() if lo else 0
    b = hits[hi].start() if hi < len(hits) else len(text)
    return text[a:b].rstrip(), (start - a, end - a)


def token_index(pattern, text, span):
    """Locate the token index matching a (start, end) character span."""
    if span is None:
        return -1
    start, end = span
    for i, hit in enumerate(pattern.finditer(text)):
        if hit.start() == start and hit.end() == end:
            return i
    return -1


def marked(word, text, span=None):
    """Mark one occurrence, reject ambiguous or pre-marked text."""
    if not word.isalpha() or RESERVED.search(text):
        return ""
    if span is None:
        span = unique_span(word, text)
        if span is None:
            return ""
        hits = list(TARGET.finditer(text))
        # Keep the existing safety limit for a single long unsegmented input.
        if len(hits) > 100 and not BREAK.search(text, hits[0].end(), hits[-1].start()):
            return ""
    text, span = focus_window(text, span)
    hits = list(TARGET.finditer(text))
    if not 3 <= len(hits) <= 80:
        return ""
    hit = next((h for h in hits if h.span() == span), None)
    if hit is None:
        return ""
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


def rank_sentence(predict, pairs, word, evidence, original, span=None, clusters=None):
    """Keep explicit form links and use the reader's original verb tense."""
    if not pairs or pairs[0][0].get("inflection"):
        return False
    if span is not None:
        line = marked(word, original, span=span)
        return refine_line(predict, pairs, line, limit=8, clusters=clusters)
    if original == evidence:
        # For automatically anchored paragraphs start with four readings.
        # The usual shortlist extension still checks close alternatives.
        limit = 4 if len(TARGET.findall(original)) > 100 else 8
        return refine(predict, pairs, word, original, limit=limit, clusters=clusters)
    # sentence_form replaced one attested inflection. Preserve its spelling
    # in the model prompt. Keep a short list when the lexical evidence is strong.
    form = surface_form(word, evidence, original)
    if not form:
        return False
    clear = len(pairs) >= 2 and pairs[0][0]["contextScore"] - pairs[1][0]["contextScore"] >= 2
    return refine(predict, pairs, form, original, limit=4 if clear else 8, clusters=clusters)


def rescue_pos(predict, ordered, word, evidence, original, span=None, *, threshold=1.5,
               base_candidates=None):
    """Compare up to three categories in one prompt, retaining the original sense lists."""
    if len(ordered) < 2:
        return False
    # A finite form can encode tense and pronunciation even when the same
    # group also has lexical senses (e.g. "I read yesterday").
    if ordered[0][1] and ordered[0][1][0][0].get("inflection"):
        if ordered[0][0] != "verb" or not word.endswith(("ed", "ing")):
            return False
    candidates = []
    owners = []
    for index, (pos, pairs) in enumerate(ordered[:3]):
        choices = [pair for pair in pairs if not pair[0].get("inflection")]
        if not choices and index == 0:
            if not base_candidates or not pairs:
                return False
            choices = base_candidates(pos, pairs[0][0])
            if not choices:
                return False
        # Reserve at least two slots for the third category.
        choices = choices[:min(3, 8 - len(candidates))]
        candidates.extend(choices)
        owners.extend([index] * len(choices))
    if not owners or owners[-1] == 0:
        return False
    if span is not None:
        line = marked(word, original, span=span)
    elif original == evidence:
        line = marked(word, original)
    else:
        form = surface_form(word, evidence, original)
        line = marked(form, original) if form else ""
    if not line:
        return False
    options = definitions(candidates)
    if len(options) != len(candidates):
        return False
    values = challenge(predict, line, options, owners.count(0))
    if not valid_scores(values, len(options)) or len(values) != len(options) + 1:
        return False
    winner = max(range(len(options)), key=values.__getitem__)
    index = owners[winner]
    if index and values[winner] - max(values[:owners.count(0)]) >= threshold:
        ordered.insert(0, ordered.pop(index))
        return True
    return False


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


def balance_top_two(predict, line, options, pairs, values):
    """Recheck only close leaders after scoring a complete multi-sense list."""
    if len(pairs) < 3 or len(values) != len(pairs) + 1:
        return values
    scores = [pair[0]["contextScore"] + 5 * score for pair, score in zip(pairs, values)]
    first, second = sorted(range(len(scores)), key=scores.__getitem__, reverse=True)[:2]
    # Only challenge a possible first-position advantage. A later option
    # that already overtook the first one has overcome that advantage.
    if first != 0 or round(scores[first] - scores[second], 4) > 2.5:
        return values
    reverse = predict(line, [options[second], options[first]])
    if not valid_scores(reverse, 2):
        return values
    # Average the margins, keeping their midpoint on the original prompt's scale.
    shift = ((reverse[1] - reverse[0]) - (values[first] - values[second])) / 4
    balanced = values.copy()
    balanced[first] += shift
    balanced[second] -= shift
    return balanced


def extend_shortlist(predict, line, pairs, count, priors, clusters=None):
    """Compare unscored definitions with both leaders in the same prompt."""
    # Keep a decisive result, using the same separation as the base-form preview.
    if count >= len(pairs) or pairs[0][0]["contextScore"] - pairs[1][0]["contextScore"] >= 12:
        return
    overflow = pairs[count:]
    if clusters:
        represented = {clusters.get(s["id"]) for s, _ in pairs[:count]} - {None}
        # Stable partition: keep unclustered readings eligible and preserve ties.
        overflow.sort(key=lambda pair: clusters.get(pair[0]["id"]) in represented)
    candidates = pairs[:2] + overflow[:6]
    options = definitions(candidates)
    if len(options) < 3:
        return
    values = challenge(predict, line, options, 2)
    if not valid_scores(values, len(options)) or len(values) < 4:
        return
    # Logits from different prompts are not directly comparable. Reuse only
    # the margin against the stronger anchor, including the original evidence.
    scores = [priors[id(s)] + 5 * v for (s, _), v in zip(candidates, values[:-1])]
    winner = max(range(2, len(scores)), key=scores.__getitem__)
    lead = scores[winner] - max(scores[:2])
    # A shorter first prompt leaves less evidence for comparing the two
    # lists. Require a decisive margin before displacing its leader.
    threshold = 12 if count < 8 else 7.5
    if lead >= threshold:
        sense = candidates[winner][0]
        sense["contextScore"] = round(pairs[0][0]["contextScore"] + lead, 4)
        pairs.sort(key=lambda pair: -pair[0]["contextScore"])


def refine(predict, pairs, word, sentence, *, limit=8, clusters=None):
    if len(pairs) < 2:
        return False
    return refine_line(predict, pairs, marked(word, sentence), limit=limit, clusters=clusters)


def refine_line(predict, pairs, line, *, limit=8, clusters=None):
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
    values = balance_top_two(predict, line, options, pairs, values)
    count = len(values) - 1
    priors = {id(s): s["contextScore"] for s, _ in pairs} if count < len(pairs) else {}
    for (sense, _), value in zip(pairs, values[:-1]):
        # A nonnegative adjustment keeps unscored tail readings behind the shortlist.
        sense["contextScore"] = round(sense["contextScore"] + 5 * (value - min(values[:-1])), 4)
    pairs.sort(key=lambda pair: -pair[0]["contextScore"])
    extend_shortlist(predict, line, pairs, count, priors, clusters)
    return True


# Only load the reviewed graph and tokenizer. No model scripts or plugins.
FILES = {
    "sense.onnx": "210422ddd53f92649b7200477d6cca7532ed3b563302a127a3957569909043a2",
    "tokenizer.json": "c4d6854a74370769dcf674360468feb68f80d5c14ab4e9ebe388914f1e646a34",
    "answer_letters.json": "02915f504301a324efb024fafe468944c652d684ea4092655abfb37f112c8650",
}
# Skip obsolete bundles without reading hundreds of MB during a plain lookup.
# The worker still verifies all three SHA-256 hashes before loading.
TEACHER_GRAPH_BYTES = 452_624_295
TEACHER_FILES = {
    **FILES,
    "sense.onnx": "c9b096c8552cdf78ba4ae6eab10adf4f120fe6b1d6f2eca6f6144acaaa5facfe",
    "tokenizer.json": "bf93057989e0429779f90ed9c66615b5ee9eaef029ddb27896533a24735f81b1",
}


def runtime_path():
    return Path(site.getusersitepackages()) / "_lexcore_ettin"


def verified(bundle, files=FILES):
    for name, digest in files.items():
        if not (bundle / name).is_file():
            return False
        with (bundle / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                return False
    return True


def challenge(predict, line, options, retained):
    """In secondary checks only a challenger can change the existing decision."""
    if isinstance(predict, (LocalModel, Preview)):
        return predict.score(line, options, retained=retained)
    return predict(line, options)


class Preview:
    """Defer only uncached teacher calls, across all passes of one lookup."""

    def __init__(self, model):
        self.model = model
        self.pending = False

    @property
    def register_weights(self):
        return self.model.register_weights

    def __call__(self, line, definitions):
        return self.score(line, definitions)

    def score(self, line, definitions, *, retained=0):
        return self.model.score(line, definitions, preview=self, retained=retained)


class Progressive(Preview):
    """Report the current leading gloss on the first uncached fallback only."""

    def __init__(self, model, pairs, callback):
        super().__init__(model)
        self.pairs = pairs
        self.callback = callback

    def emit(self, options, values):
        if self.callback is None or not self.pairs:
            return
        # For a primary shortlist, combine the model with the existing priors.
        # Secondary checks can reverse options or mix grammatical categories.
        # In those cases retain the current leader.
        pairs = self.pairs
        leader = pairs[0][0]
        if valid_scores(values, len(options)) and options == definitions(pairs[:len(options)]):
            candidates = zip(pairs, values[:-1])
            pair, _ = max(candidates, key=lambda item: item[0][0]["contextScore"] + 5 * item[1])
            leader = pair[0]
        callback, self.callback = self.callback, None
        callback(leader["definition"])


class LocalModel:
    """One lazy isolated CPU process per reader. Fail back to ordinary ranking."""

    CACHE_CAPACITY = 256
    # Seconds to wait after each consecutive failure. One more disables the model.
    RETRY_DELAYS = (30, 120, 600)

    def __init__(self, bundle, runtime=None, *, signature=None, files=FILES):
        self.signature = signature
        self.bundle = bundle
        self.runtime = runtime or runtime_path()
        self.files = files
        self.worker = None
        self.disabled = False
        # Stays true after a recovery, so audits can reject incomplete runs.
        self.failed = False
        self._failures = 0
        self._retry_at = 0
        self._scores = OrderedDict()
        teacher_dir = bundle / "teacher"
        self.teacher = None
        if files is FILES:
            with suppress(OSError):
                if (teacher_dir / "sense.onnx").stat().st_size == TEACHER_GRAPH_BYTES:
                    self.teacher = LocalModel(teacher_dir, self.runtime, files=TEACHER_FILES)

    @cached_property
    def register_weights(self):
        return register.load(self.bundle / "register.json", self.signature) if self.signature else {}

    @property
    def state(self):
        """Files are only verified when the worker first starts."""
        if self.disabled:
            return "failed"
        if not self.runtime.is_dir():
            return "missing runtime"
        return "retrying" if self._failures else "active" if self.worker is not None else "ready"

    def __del__(self):
        self.close()

    def close(self):
        self._scores.clear()
        if self.teacher is not None:
            self.teacher.close()
        self._stop_worker()

    def suspend(self):
        """Stop inference processes between requests, retaining this model's LRU."""
        if self.teacher is not None:
            self.teacher.suspend()
        self._stop_worker()

    def _stop_worker(self):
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

    def _query(self, line, definitions):
        if self.disabled or (self._failures and time.monotonic() < self._retry_at):
            return None
        try:
            if self.worker is not None and self.worker.poll() is not None:
                # The system can kill an idle worker under memory pressure.
                self._stop_worker()
            if self.worker is None:
                if not self.runtime.is_dir() or not verified(self.bundle, self.files):
                    self.disabled = self.failed = True
                    self.close()
                    return None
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
                if self.receive(25) != b"ready\n":
                    raise ValueError("Could not load offline model")
            payload = json.dumps([line, definitions]).encode() + b"\n"
            self.worker.stdin.write(payload)
            self.worker.stdin.flush()
            values = json.loads(self.receive(10))
            self._failures = 0
            return values
        except (OSError, ValueError, subprocess.SubprocessError):
            self.failed = True
            self._stop_worker()
            if self._failures == len(self.RETRY_DELAYS):
                self.disabled = True
            else:
                self._retry_at = time.monotonic() + self.RETRY_DELAYS[self._failures]
                self._failures += 1
            return None

    def _infer(self, line, definitions, *, preview=None, primary=None):
        if self.disabled:
            return None
        # Store only digests and immutable logits. Order matters for pair checks.
        payload = json.dumps([line, definitions]).encode()
        key = hashlib.blake2b(payload, digest_size=24).digest()
        if key in self._scores:
            self._scores.move_to_end(key)
            return list(self._scores[key])
        if isinstance(preview, Progressive):
            preview.emit(definitions, primary)
        elif preview is not None:
            preview.pending = True
            return None
        values = self._query(line, definitions)
        if values and len(values) <= 9 and all(
            isinstance(v, (float, int)) and math.isfinite(v) for v in values
        ):
            self._scores[key] = tuple(values)
            if len(self._scores) > self.CACHE_CAPACITY:
                self._scores.popitem(last=False)
        return values

    def __call__(self, line, definitions):
        return self.score(line, definitions)

    def score(self, line, definitions, *, preview=None, retained=0):
        values = self._infer(line, definitions)
        if not values or self.teacher is None or len(values) < 3:
            return values
        # Do not pay for a tie between two incumbents when the small
        # model rejects all challengers by more than the normal margin.
        # Truncation and abstention remain on the original path.
        if (2 <= retained < len(definitions) and len(values) == len(definitions) + 1
                and max(values[:retained]) - max(values[retained:]) > 2.0):
            return values
        ranked = sorted(values[:-1], reverse=True)
        best_idx = max(range(len(values) - 1), key=values[:-1].__getitem__)
        # Asymmetric escalation: require a smaller margin when 150m agrees with
        # the pre-ranked leader, and escalate more readily when they disagree.
        threshold = 1.5 if best_idx == 0 else 2.0
        if ranked[0] - ranked[1] <= threshold or values[-1] >= ranked[0]:
            second = self.teacher._infer(line, definitions, preview=preview, primary=values)
            if second and len(second) == len(values):
                return [round(0.35 * a + 0.65 * b, 4) for a, b in zip(values, second)]
        return values
