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
        self.row = lru_cache(2048)(lambda i: ROW.unpack_from(data, 88 + i * ROW.size))
        self._pieces = lru_cache(4096)(self._compute_pieces)
        self._embed = lru_cache(4096)(self._compute_embed)
        self.codes = None

    def close(self):
        self.data.close()
        self.row.cache_clear()
        self._pieces.cache_clear()
        self._embed.cache_clear()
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
        if self.codes is None:
            raw = (self.directory / "glosses.bin").read_bytes()
            if len(raw) % 32 or not raw:
                return []
            self.codes = [int.from_bytes(chunk, "little") for chunk, in struct.iter_unpack("32s", raw)]
        code = self.code(query)
        shortlist = heapq.nsmallest(160, range(len(self.codes)),
                                    key=lambda i: (code ^ self.codes[i]).bit_count())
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
            hits.setdefault(word, dict(word=word, pos=pos, definition=gloss, source=source))
        return list(hits.values())[:limit]
