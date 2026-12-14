"""Optional offline English embeddings. No inference server or external runtime."""
from functools import lru_cache
import heapq
import math
import mmap
import struct

from .grammar import WORDS
from .ranking import local_grammar, tokens

DOT = getattr(math, "sumprod", lambda x, y: sum(a * b for a, b in zip(x, y)))
ROW = struct.Struct("<256f")
ZERO = (0.0,) * 256


def _sign_index(raw):
    """Use packed columns if NumPy 2 is available, with a stdlib fallback."""
    try:
        import numpy as np
    except ImportError:
        np = None
    if np is None or not hasattr(np, "bitwise_count"):
        return raw
    return np.frombuffer(raw, dtype="<u8").reshape(-1, 4).T.copy()


def _shortlist(index, code, count):
    if isinstance(index, bytes):
        distances = ((code ^ int.from_bytes(chunk, "little")).bit_count()
                     for chunk, in struct.iter_unpack("32s", index))
        return [i for _, i in heapq.nsmallest(count, zip(distances, range(len(index) // 32)))]
    import numpy as np
    query = np.frombuffer(code.to_bytes(32, "little"), dtype="<u8")
    # Hamming distance can reach 256. Include all ties at the cutoff,
    # then preserve row order just as heapq.nsmallest does.
    distances = np.zeros(index.shape[1], dtype=np.uint16)
    for column, bits in zip(index, query):
        distances += np.bitwise_count(column ^ bits)
    cutoff = np.bincount(distances).cumsum().searchsorted(count)
    rows = np.flatnonzero(distances <= cutoff)
    return rows[distances[rows].argsort(kind="stable")[:count]].tolist()


class Vectors:
    def __init__(self, directory):
        self.directory = directory
        self.sentence_ranking = False
        self.vocab = {term: i for i, term in enumerate(
            (directory / "vocab.txt").read_text().splitlines())}
        with (directory / "model.safetensors").open("rb") as file:
            self.data = mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ)
        # The builder verifies the exact pinned tensor and vocabulary by digest.
        if len(self.data) != 88 + 29528 * ROW.size or len(self.vocab) != 29528:
            self.data.close()
            raise ValueError("Invalid embedding files")
        data = self.data
        # Keep the packed sign index (~13 MiB) and bounded vector caches
        # (~4 MiB of rows and ~8 MiB of embeddings) local to this reader.
        self.row = lru_cache(512)(lambda i: ROW.unpack_from(data, 88 + i * ROW.size))
        self._pieces = lru_cache(4096)(self._compute_pieces)
        self._embed = lru_cache(1024)(self._compute_embed)
        self._nearest = lru_cache(64)(self._compute_nearest)
        self.codes = None

    def close(self):
        self.data.close()
        self.row.cache_clear()
        self._pieces.cache_clear()
        self._embed.cache_clear()
        self._nearest.cache_clear()
        self.codes = None

    def pieces(self, term):
        return self._pieces(term)

    def _compute_pieces(self, term):
        if len(term) > 40:
            return ()
        out = []
        while term:
            for n in range(len(term), 0, -1):
                if term[:n] in self.vocab:
                    out.append(self.vocab[term[:n]])
                    term = "##" + term[n:] if n < len(term) else ""
                    break
            else:
                return ()
        return tuple(out)

    def embed(self, text, exclude=""):
        return self._embed(text, exclude)

    def _compute_embed(self, text, exclude=""):
        terms = sorted(tokens(text) - tokens(exclude))[:32]
        pieces = [self.row(i) for t in terms for i in self.pieces(t)]
        if not pieces:
            return ZERO
        values = tuple(map(sum, zip(*pieces)))
        magnitude = math.hypot(*values) or 1
        return tuple(t / magnitude for t in values)

    @staticmethod
    def reading_text(sense):
        return " ".join([sense["definition"], *sense["synonyms"][:4], sense.get("learnerDefinition", "")])

    def affinity(self, query, word, sense):
        text = self.reading_text(sense)
        examples = " ".join(sense["examples"][:3])
        return max(DOT(query, self.embed(text, word)), 0.8 * DOT(query, self.embed(examples, word)))

    def sentence_bonus(self, query, word, sense):
        # Separate examples avoid diluting the closest usage with unrelated words.
        text = self.reading_text(sense)
        definition = DOT(query, self.embed(text, word))
        example = max((DOT(query, self.embed(line, word)) for line in sense["examples"][:3]), default=0.)
        return min(10, max(0, max(definition, 0.7 * example) - 0.10) * 30)

    def refine_definitions(self, groups, word, sentence, span=None):
        """Compare plain glosses after grammar has chosen the part of speech."""
        if not self.sentence_ranking:
            return
        if span is not None:
            from . import contextual
            sentence, span = contextual.focus_window(sentence, span)
            idx = contextual.token_index(WORDS, sentence.casefold(), span)
            terms = WORDS.findall(sentence.casefold())
            if len(terms) < 3 or idx < 0:
                return
        else:
            terms = WORDS.findall(sentence.casefold())
            if len(terms) < 3 or terms.count(word) != 1:
                return
            idx = terms.index(word)
        *_, strong = local_grammar(terms, idx)
        if strong and len(tokens(sentence) - tokens(word)) < 3:
            return
        query = self.embed(sentence, word)
        if query == ZERO:
            return
        for _, pairs in groups:
            if len(pairs) < 2:
                continue
            for sense, _ in pairs:
                gloss = self.embed(sense["definition"], word)
                bonus = 8 * max(0, DOT(query, gloss))
                sense["contextScore"] = round(sense["contextScore"] + bonus, 3)
            pairs.sort(key=lambda pair: -pair[0]["contextScore"])

    @staticmethod
    def code(vector):
        return sum(1 << i for i, value in enumerate(vector) if value > 0)

    def nearest(self, db, text, limit):
        """Shortlist by sign agreement, then rescore candidates with float vectors."""
        query = self.embed(text)
        if query == ZERO:
            return []
        # Key on the vector so equivalent descriptions can share a scan.
        return [dict(word=w, pos=p, definition=g, source=s)
                for w, p, g, s in self._nearest(db, query, limit)]

    def _compute_nearest(self, db, query, limit):
        if self.codes is None:
            raw = (self.directory / "glosses.bin").read_bytes()
            if len(raw) % 32 or not raw:
                return []
            self.codes = _sign_index(raw)
        shortlist = _shortlist(self.codes, self.code(query), 160)
        slots = ",".join("?" for _ in shortlist)
        rows = db.execute(f"select word,pos,gloss,source from meanings where rowid in ({slots})",
                          [i + 1 for i in shortlist])
        scores = []
        for word, pos, gloss, source in rows:
            score = DOT(query, self.embed(gloss))
            if score >= 0.35:
                scores.append((score, word, pos, gloss, source))
        hits = {}
        for score, word, pos, gloss, source in sorted(scores, reverse=True):
            hits.setdefault(word, (word, pos, gloss, source))
        return tuple(hits.values())[:limit]
