# Reuse and data provenance

The project dedicates its original software, tests and documentation to the public domain under [CC0 1.0](LICENSE). Reuse, modification and commercial use require no credit to the project. CC0 applies only to rights the authors hold. It does not grant patent or trademark rights. See the [CC0 legal text](https://creativecommons.org/publicdomain/zero/1.0/legalcode.en).

## Compact build

The compact installer downloads a single [Open English Wordnet](https://en-word.net/downloads) release. Its data requires attribution under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The builder installs [the credit and changes](PUBLIC-DATA.txt), the license and [Open English Wordnet and Princeton WordNet 3.1 notice](docs/sources/oewn-2026.txt) with the indexes. Keep these with any distributed copies. The repository contains no database dump or recording.

## Enriched profile

The default installer downloads these data sources directly and verifies them before indexing. The enriched databases, input archives, generated browser snapshots, recordings and native speech packages stay local. Keep the [full source credits](SOURCES.txt). Treat third-party gloss fragments used as matching keys and fixtures as third-party text under the respective source terms.

| Source | Terms and release handling |
| --- | --- |
| [English](https://en.wiktionary.org/wiki/Wiktionary:Copyrights) and [Simple English](https://simple.wiktionary.org/wiki/Wiktionary:Copyrights) Wiktionary via Kaikki | Preserve contributor history links and changes for adapted text under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Quotations and media can have different terms. |
| [EnglishCue](https://englishcue.app/datasets/english-idioms) | CC BY 4.0. Per-dataset links appear in the source credits. |
| [Tatoeba](https://tatoeba.org/en/downloads) | Only the English CC0 sentence export is used. |
| [wordfreq](https://github.com/rspeer/wordfreq#license) | Frequency data under CC BY-SA 4.0 with upstream notices. |
| [Open Language Profiles](https://github.com/openlanguageprofiles/olp-en-cefrj#terms-of-use) | CEFR-J requires citation. Octanove C1/C2 uses CC BY-SA 4.0. Review redistribution separately. |
| [ipa-dict](https://github.com/open-dict-data/ipa-dict) | English US and UK upstreams have different terms, including MIT and GPL 3.0. Keep combined IPA tables out of redistributed builds. |
| [Princeton WordNet](https://wordnet.princeton.edu/license-and-commercial-use) | The optional NLTK archive uses the separate [WordNet 3.0 notice](docs/sources/wordnet.txt). |
| [Wikimedia Commons](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia) | Check each file page before reuse. Cached files are excluded. |
| [eSpeak NG](https://github.com/espeak-ng/espeak-ng#license-information) | GPL 3.0 or later. Install system packages separately. No binaries or linked dependencies are shipped. |

The repository excludes the mixed database. This review does not establish redistribution rights for the combined enriched build.

## Optional models

The [MinishLab potion-base-8M model card](https://huggingface.co/minishlab/potion-base-8M) lists the MIT license. The installer downloads the pinned vocabulary and tensor data separately. [The Model2Vec project notice](docs/sources/model2vec.txt) is installed alongside the source credits. The generated search codes are derived from dictionary text and stay out of Git.

[Rylo Sign’s Ettin-150m-WSD](https://huggingface.co/sign/Ettin-150m-WSD/tree/8751b577199d1bb95b74fa2457da7065d57100ae) lists [Apache 2.0](docs/sources/Apache-2.0.txt). The optional [ModernBERT-Large-Instruct-WSD](https://huggingface.co/sign/ModernBERT-Large-Instruct-WSD/tree/e26867fb25a86e7491b9f08a0216e93dcff3dec0) fallback also lists Apache 2.0. The installer converts each checkpoint into a quantized ONNX graph locally. [Source credits](SOURCES.txt) describe the changes. Weights, tokenizer, answer labels, generated graph and third-party Python packages stay outside Git. The packages carry their own license files.

The optional syntax model is fitted locally from [Universal Dependencies English Web Treebank](https://github.com/UniversalDependencies/UD_English-EWT/blob/491be069d36e378f67c29f183699eea88308ea42/README.md#licensecopyright). Its annotations and database rights are CC BY-SA 4.0. The underlying texts have separate rights. Keep the [credits](SOURCES.txt) and [licence](docs/sources/CC-BY-SA-4.0.txt) with the resulting parameters. No corpus, training data or weights are distributed in the repository. The external evaluation sets are supplied separately by the person running the audit.
