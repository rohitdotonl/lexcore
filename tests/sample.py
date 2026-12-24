"""Build a small dictionary for the tests: python3 tests/sample.py DIRECTORY

It uses the compact schema and the same builders as an installation. Enriched
and model tests still need installed data.
"""
import gzip
import hashlib
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from xml.sax.saxutils import escape, quoteattr

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "engine")]
from builders import discovery, public

FORMS = {("mouse", "n"): ["mice"], ("go", "v"): ["went", "gone"], ("take", "v"): ["took", "taken"],
         ("give", "v"): ["gave", "given"], ("run", "v"): ["ran"]}
SOUNDS = {("dictionary", "n"): {"GB": "ˈdɪkʃənəɹi", "US": "ˈdɪkʃəˌnɛɹi"},
          ("bank", "n"): {"GB": "bæŋk", "US": "bæŋk"}}


def wordnet(text):
    """Render the word list in the layout of an Open English Wordnet release."""
    entries, synsets = {}, []
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        pos, words, definition, *examples = (part.strip() for part in line.split("|"))
        pos = "a" if pos == "adj" else pos
        ref = f"s{len(synsets)}"
        for word in words.split(","):
            entries.setdefault((word.strip(), pos), []).append(ref)
        lines = [x.strip() for x in examples[0].split(";")] if examples else []
        synsets.append(f'<Synset id="{ref}"><Definition>{escape(definition)}</Definition>'
                       + "".join(f"<Example>{escape(x)}</Example>" for x in lines) + "</Synset>")
    rows = []
    for (word, pos), refs in entries.items():
        sounds = "".join(f'<Pronunciation variety="{region}">{ipa}</Pronunciation>'
                         for region, ipa in SOUNDS.get((word, pos), {}).items())
        rows.append(f'<LexicalEntry><Lemma writtenForm={quoteattr(word)} partOfSpeech="{pos}">{sounds}</Lemma>'
                    + "".join(f'<Form writtenForm="{form}"/>' for form in FORMS.get((word, pos), ()))
                    + "".join(f'<Sense synset="{ref}"/>' for ref in refs) + "</LexicalEntry>")
    return "<LexicalResource><Lexicon>" + "".join(rows + synsets) + "</Lexicon></LexicalResource>"


def build(directory):
    text = Path(__file__).with_name("sample_words.txt").read_text(encoding="utf-8")
    with TemporaryDirectory() as folder:
        archive = Path(folder) / "sample.xml.gz"
        archive.write_bytes(gzip.compress(wordnet(text).encode(), mtime=0))
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        # Real builds accept only the pinned release.
        with patch.multiple(public, SHA=digest, URL="tests/sample_words.txt"):
            public.build(directory, archive)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    build(sys.argv[1])
    discovery.build(sys.argv[1])
