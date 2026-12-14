"""Reading-specific broad phonemic transcriptions, written for LexCore.

Columns are British and American. Keep source IPA outside the reviewed
categories. A word with different pronunciations within one category needs
the stable definition ID as well.
"""

# Fill gaps only. No guessing from a neighbouring category or regional label.
SUPPLEMENT = {
    ("telegraphic", "adj"): ("", "ˌtɛləˈɡɹæfɪk"),
    ("pyjamas", "noun"): ("", "pəˈdʒæməz"),
    ("behaviourally", "adv"): ("", "bɪˈheɪvjɚəli"),
    ("behaviorally", "adv"): ("bɪˈheɪvjəɹəli", ""),
    ("heartwarmer", "noun"): ("ˈhɑːtˌwɔːmə", "ˈhɑɹtˌwɔɹmɚ"),
    ("heart-warmer", "noun"): ("ˈhɑːtˌwɔːmə", "ˈhɑɹtˌwɔɹmɚ"),
    ("dependant", "noun"): ("", "dɪˈpɛndənt"),
    ("chilli", "noun"): ("", "ˈtʃɪli"),
    ("acreage", "noun"): ("", "ˈeɪkɚɪdʒ"),
    ("arctic", "adj"): ("", "ˈɑɹktɪk"),
    ("bestseller", "noun"): ("", "ˌbɛstˈsɛlɚ"),
    ("calmly", "adv"): ("", "ˈkɑmli"),
    ("centralized", "adj"): ("ˈsɛntɹəlaɪzd", ""),
    ("centralized", "verb"): ("ˈsɛntɹəlaɪzd", ""),
    ("dispensary", "noun"): ("", "dɪˈspɛnsɚi"),
    ("duplicate", "adj"): ("", "ˈdupləkət"),
    ("duplicate", "noun"): ("", "ˈdupləkət"),
    ("duplicate", "verb"): ("", "ˈdupləkeɪt"),
    ("favorably", "adv"): ("ˈfeɪvəɹəbli", "ˈfeɪvɚəbli"),
    ("favourably", "adv"): ("ˈfeɪvəɹəbli", "ˈfeɪvɚəbli"),
    ("inanimate", "adj"): ("", "ɪˈnænəmət"),
    ("landscape", "noun"): ("", "ˈlændskeɪp"),
    ("landscape", "verb"): ("", "ˈlændskeɪp"),
    ("politically", "adv"): ("", "pəˈlɪtɪkəli"),
    ("recognizable", "adj"): ("ˈɹɛkəɡnaɪzəbəl", ""),
    ("resounding", "adj"): ("", "ɹɪˈzaʊndɪŋ"),
    ("separate", "verb"): ("ˈsɛpəɹeɪt", ""),
    ("shortlist", "noun"): ("", "ˈʃɔɹtlɪst"),
    ("shortlist", "verb"): ("", "ˈʃɔɹtlɪst"),
    ("specialty", "noun"): ("ˈspɛʃəlti", ""),
    ("standby", "noun"): ("ˈstændbaɪ", ""),
    ("subject", "noun"): ("", "ˈsʌbdʒɛkt"),
    ("subject", "adj"): ("", "ˈsʌbdʒɛkt"),
    ("transatlantic", "adj"): ("", "ˌtɹænzətˈlæntɪk"),
    ("underestimate", "noun"): ("ˌʌndəɹˈɛstɪmət", ""),
    ("underestimate", "verb"): ("ˌʌndəɹˈɛstɪmeɪt", ""),
}

# The source has shared one pronunciation across different grammatical uses.
CORRECTIONS = {
    ("jewellery", "noun"): ("", "ˈdʒuəlɹi"),
    ("jewelry", "noun"): ("", "ˈdʒuəlɹi"),
    ("aggregate", "verb"): ("ˈæɡɹɪɡeɪt", "ˈæɡɹəɡeɪt"),
    ("consult", "verb"): ("kənˈsʌlt", "kənˈsʌlt"),
    ("deliberate", "verb"): ("dɪˈlɪbəɹeɪt", "dɪˈlɪbəɹeɪt"),
    ("genomic", "adj"): ("dʒɪˈnəʊmɪk", "dʒɪˈnoʊmɪk"),
    ("proceeds", "verb"): ("pɹəˈsiːdz", "pɹəˈsidz"),
    ("protest", "verb"): ("pɹəˈtɛst", "pɹoʊˈtɛst"),
    ("refund", "noun"): ("ˈɹiːfʌnd", "ˈɹifʌnd"),
    ("separate", "noun"): ("ˈsɛpəɹət", "ˈsɛpɚət"),
    ("separate", "adj"): ("ˈsɛpəɹət", "ˈsɛpɚət"),
}

BY_SENSE = {
    # Corps as an organised body, separate from the plural of corp.
    "76f032daebd9316c2d5a384c": ("kɔː", "kɔɹ"),
    "f557ed13d50b9be142505812": ("kɔː", "kɔɹ"),
    "27e5dfa62b771aef92a23fea": ("kɔː", "kɔɹ"),
    "cde148ae833cdced75464e52": ("ɪnˈsɛns", "ɪnˈsɛns"),  # anger
    "33e3bd234da42ff9c9b740da": ("ɛkˈsaɪz", "ɛkˈsaɪz"),  # remove
    "c0e78899a4956d4e7cab1319": ("ˈpɜːmɪt", "ˈpɝmɪt"),  # document
    "1f4469fdd43e265d727b547f": ("ˈpɜːmɪt", "ˈpɝmɪt"),
}


def refine(word, pos, sense, row):
    if word == "estimate" and pos == "verb" and row["recording"].lower().endswith("-noun.ogg"):
        row["recording"] = ""
    key = word, pos
    change = BY_SENSE.get(sense["id"]) or CORRECTIONS.get(key)
    values = change or SUPPLEMENT.get(key)
    if not values or row["spelling"].casefold() != word:
        return
    value = values[0 if row["region"] == "UK" else 1]
    if value and (change or not row["ipa"]):
        row.pop("ipaAlternatives", None)
        row.update(ipa=f"/{value}/", ipaSource="lexcore-ai")
        if change and not row["recording"].lower().endswith(f"-{pos}.ogg"):
            row["recording"] = ""
