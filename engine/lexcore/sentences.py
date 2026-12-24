"""Clean source examples and choose readable ones, without inventing text."""
import re

from .text import normalized, short


EXAMPLE_METADATA = re.compile(
    r"(?:(?:for quotations using this term,\s*)?see citations:|see also quotations under "
    r"|https?://\S+\Z|(?:see also|alternative forms?|former (?:names?|spellings?)|"
    r"pitch contour|translations?|abbreviations?|meronyms?|hyponyms?|hypernyms?|holonyms?|"
    r"coordinate terms?|derived terms?|related terms?|collocations?|quotations?|troponyms?|usage notes?):)",
    re.IGNORECASE,
)

RELATION_ANNOTATION = re.compile(
    r"(?:near-)?(synonyms?|antonyms?):\s*(.+)", re.IGNORECASE
)

RELATION_REFERENCE = re.compile(
    r"see (?:(?:synonyms |antonyms )?at|also|under) (.+)", re.IGNORECASE
)

# Unicode case folding treats long s as ordinary s. Match that character literally.
_ORIGINAL_FLAGS = re.compile(
    r"(?-i:ſ)|\[|…|^\d{4}|\b(thou|thee|thy|hath|doth|maketh|shalt|thine)\b", re.I
)

# The ranker was evaluated with the old three-example window. Preserve that
# evidence independently of presentation, including its historical case folding.
EVIDENCE_FLAGS = re.compile(_ORIGINAL_FLAGS.pattern.replace("(?-i:ſ)", "ſ"), re.I)

# Presentation only. Keep historical spelling and quotation signals out of WSD.
LESS_READABLE = re.compile(
    _ORIGINAL_FLAGS.pattern
    + r"|\b(?:ye|didst|dost|hast|wouldst|couldst|shouldst|canst|"
      r"hadst|wert|saith|speaketh|giveth|goeth|cometh|knoweth|"
      r"wherefore|(?:16|17|18)\d{2})\b"
      r"|\s/\s|\.{3}|\]|\(.*\(|(?-i:\b[A-Z]{4,}\b)",
    re.I,
)


def focused_example(line, word):
    # Use an intact sentence from a long quotation, never a clipped ending.
    if len(line) < 145 or not word:
        return line
    spelling = re.compile(
        r"(?<!\w)" + re.escape(word) + r"(?:s|ed|ing|d|es)?(?!\w)", re.IGNORECASE
    )
    for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z])", line):
        if (
            25 <= len(sentence) <= 140
            and sentence[0].isupper()
            and sentence.endswith((".", "!", "?"))
            and spelling.search(sentence)
            and not re.search(r"\b(?:Mr|Mrs|Dr|Ms|St|Prof|Jr|[A-Z])\.$", sentence)
        ):
            return sentence
    if len(line) == 360 and not line.rstrip('”"').endswith((".", "!", "?")):
        return line.rsplit(" ", 1)[0] + "…"
    return line


def example_quality(line, sources, *, display=False):
    punctuated = line.rstrip('”"').endswith((".", "!", "?"))
    if display:
        # focus_examples already checks whole headwords and attested forms.
        complete = punctuated and line[0].isupper() and 6 <= len(line.split()) <= 22
        return (
            bool(LESS_READABLE.search(line)) or len(line) > 160 or "\n" in line,
            not complete,
            sources[line] != "editorial",
            not punctuated,
            not line[0].isupper(),
            abs(len(line) - 54),
        )
    return (
        bool(EVIDENCE_FLAGS.search(line)) or len(line) > 150 or "\n" in line,
        sources[line] != "editorial",
        not punctuated,
        not line[0].isupper(),
        len(line.split()) < 4,
        abs(len(line) - 54),
    )


def reading_examples(sense):
    return sorted(sense["examples"], key=lambda line: example_quality(
        line, sense["exampleSources"], display=True))


def normalize_examples(sense, word=""):
    examples = []
    sources = {}
    for original in sense["examples"]:
        example = original.strip()
        if EXAMPLE_METADATA.match(example):
            continue
        annotation = RELATION_ANNOTATION.fullmatch(example)
        if annotation:
            relation = annotation[1].casefold().rstrip("s") + "s"
            words = (short(word, 80) for word in annotation[2].split(","))
            sense[relation] = list(
                dict.fromkeys(sense[relation] + [word for word in words if word])
            )[:12]
        elif example and example not in examples:
            source = sense["exampleSources"].get(original, sense["source"])
            example = focused_example(example, word)
            if EXAMPLE_METADATA.match(example):
                continue
            if not example or example.casefold().rstrip(".") in {
                e.casefold().rstrip(".") for e in examples
            }:
                continue
            sources[example] = source
            if example not in examples:
                examples.append(example)

    sense["exampleSources"] = sources
    sense["examples"] = sorted(examples, key=lambda line: example_quality(line, sources))
    return sense


def normalize_relations(sense):
    references = []
    for relation in ("synonyms", "antonyms"):
        words = []
        for value in sense[relation]:
            reference = RELATION_REFERENCE.fullmatch(value)
            if reference:
                references.append(reference[1].rstrip(".").strip())
            else:
                words.append(value.removeprefix("mul:"))
        sense[relation] = words
    sense["seeAlso"] = list(dict.fromkeys(word for word in references if word))
    sense["relationTargets"] = {
        word: key
        for group in (sense["synonyms"], sense["antonyms"], sense["seeAlso"])
        for word in group
        if (key := normalized(word))
    }
