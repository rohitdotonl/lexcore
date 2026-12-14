"""Optional reading aids. Never replace the canonical gloss or affect ranking."""
import re

from .ranking import identifier
from .paraphrases import PARAPHRASES

# A new or edited source pair must be checked again, even for the same word.
SIMPLE_PAIRS = {
    "8aabd95ace4b3be018413202",  # accountancy
    "93af7dccd7fb3399a236259c",  # accounting
    "68857c5c6201d11887d8bcbb",  # application
    "0716a2fdfa1ac5af7c86b660",  # atmosphere
    "1723c51c14c532bbdf5f94d2",  # backstage
    "4b17c421be87c457b401ea28",  # caffeinated
    "685ffc56f9efb8c0a9481fa9",  # convince
    "19692285da329b0620246e18",  # cookery
    "131677eefa1b47a4046af9e3",  # corrode
    "dd42bfa7e9ad323484a984e0",  # counterargue
    "ca146055417f7568d3abc60c",  # emerald
    "744189ce5b484842b460a14d",  # fencing
    "0c828297497b11399fe836be",  # indicator
    "2534214362152485301fedc7",  # jester
    "6cc0b6cfba639478e30cb1df",  # larceny
    "2c82889cb4c675ab00944927",  # monotheistic
    "57c32719f4bf0faa5977bf4d",  # octahedron
    "c39e089a5c69042a92f4853f",  # pronunciation
    "041a01c83855446104742bc7",  # republish
    "724c5dd9212ad5844677c60d",  # saliva
    "0527d83fe28aa0e30785091e",  # scorch
    "797c3865453ae62532e28c77",  # stagger
    "2d2b6e02e5285ca6ef15ca2e",  # thunder
    "3b011a9744c4d379b33dd710",  # twilight
    "bd555d39744d394f31b73dd6",  # abound
    "721f16f3bb3aaa2ac72e31ed",  # adventurous
    "47c6e9c274c9371c465f450a",  # anthropology
    "59cb3ea42c672385fe8afef0",  # authorize
    "8a6685dacfa2f7a17e7e487d",  # boost
    "72408b215dfe6765d7321a19",  # bulky
    "e29d3c940c54e686ead60260",  # butcher
    "0f9e9649ad41b8a78dc39c8c",  # cardboard
    "a8ef84ab6ebe753e2681a13d",  # cheat
    "d46465e1b9f04be2288e0549",  # clinical
    "d5126eece60bfc9c5e3d2181",  # contempt
    "8856048c00d22dcd77b066f9",  # cowardly
    "ec58431472f07c1c9b339b0d",  # daytime
    "65ad4e0526c3971d4ada0030",  # derelict
    "a0d8adb6dda299a03f0295dd",  # elevation
    "b176a1343d5c035acef7a92c",  # exhibit
    "bc9f92cafcd1ac369d222025",  # flawless
    "31738e748c11920c16be0de6",  # formidable
    "6d0c00e6022087804c1af00d",  # goodwill
    "c2aeebf13285a6b121ac3fd6",  # hardware
    "f2febf0153857775c62bc969",  # hoist
    "ec111b06a2f90968d0ec58ed",  # humane
    "4960084465ac6684c0912968",  # ignorance
    "78191d3832338f72a258f21b",  # informant
    "850961714fcd967f1fdf804d",  # inspect
    "8e35bd169233f399f726406e",  # interior
    "8826c23079ab0e68d62e1c00",  # lastly
    "72c4daee1ff595d9cfe2a586",  # likelihood
    "e1b9714da5266cd948c2fa9c",  # mature
    "19fc45df1f0d415e4e1f3e19",  # negligible
    "fc6ed0f784f75e8cc9714502",  # outsider
    "b613d3944e12426f5f3cb5ed",  # pertinent
    "2ece5450d388d62794760e40",  # plumbing
    "55a398e566de5052987d488c",  # provoke
    "bd2de1d41d66a4378c914099",  # quote
    "7fcc234536eee4fdd4aa5647",  # rapport
    "c062bb53d6790e125c3224d9",  # recreation
    "68a720bc3b5bcf8a0dc4f74f",  # remit
    "181543c256971a9f5af3ed4e",  # retina
    "dea9b7c19625329a7f8eec53",  # sanitary
    "90732868d9f446a9c9abfa19",  # shatter
    "6d8ae1c4c9e5e6a1d26394a1",  # spacious
    "772f7894852afd9c55158578",  # superficial
    "7c952ff2d81170529942a8cd",  # surroundings
    "1f1131fabc931e079840bf58",  # surveillance
    "6f113a771f6a41b17047c345",  # vigor
    "412b83a670a24a5419cef1a4",  # willingly
}


# Transform only an entire, unqualified gloss. Preserve the complement exactly.
# Restrict the grammar to avoid dropping exceptions, lists or subordinate clauses.
PHRASE = r"([A-Za-z]+(?:[-'’ ][A-Za-z]+){0,7})[.]"
FRAMES = (
    ("adj", re.compile(r"(?:of or (?:relating|pertaining) to|pertaining to) " + PHRASE, re.I),
     "Connected with {}."),
    ("noun", re.compile(r"the (?:state or quality|quality or state|condition|quality|state) of being " + PHRASE, re.I),
     "Being {}."),
    ("adj", re.compile(r"resembling or characteristic of " + PHRASE, re.I),
     "Similar to or typical of {}."),
    ("adj", re.compile(r"(?:capable of being|able to be|that can be) " + PHRASE, re.I),
     "Can be {}."),
    ("adj", re.compile(r"(?:incapable of being|unable to be|that cannot be) " + PHRASE, re.I),
     "Cannot be {}."),
    ("adj", re.compile(r"not of or (?:pertaining|relating) to " + PHRASE, re.I),
     "Not connected with {}."),
    ("noun", re.compile(r"(?:the (?:property|state or condition|condition or state)|quality) of being "
                        + PHRASE, re.I), "Being {}."),
    ("noun", re.compile(r"one who " + PHRASE, re.I), "Someone who {}."),
    ("noun", re.compile(r"a proponent of " + PHRASE, re.I), "Someone who supports {}."),
    ("noun", re.compile(r"a native or inhabitant of " + PHRASE, re.I),
     "Someone from {} or living there."),
    ("noun", re.compile(r"(?:the|an) act of ((?!something |anything |nothing )[a-z]+ing(?: [a-zA-Z'-]+){1,6})[.]", re.I), "{}."),
)
RESTRICTED = re.compile(r"\b(?:and|or|but|except|which|who|that|especially|only|usually|not|as|by|in|when|if)\b", re.I)


def simplify(pos, gloss):
    for part, pattern, template in FRAMES:
        if part != pos:
            continue
        match = pattern.fullmatch(gloss)
        if match and not RESTRICTED.search(match[1]):
            wording = template.format(match[1])
            return wording[:1].upper() + wording[1:]
    return None


def repeats_headword(word, text):
    """Suppress a purported hint when the reader would have to know the answer."""
    terms = set(re.findall(r"[a-z]+", text.casefold()))
    if word in terms:
        return True
    if text.startswith("Someone who "):
        return circular(word, text.removeprefix("Someone who ").removeprefix("supports "))
    if text.startswith("Being "):
        return circular(word, text)
    return False


def explanation(sense, pos, word=""):
    if sense.get("inflection") or sense.get("reference"):
        return None
    if item := PARAPHRASES.get(sense["id"]):
        return {"text": item[1], "source": "lexcore-ai"}
    plain = sense.get("learnerDefinition")
    if plain and identifier(sense["id"], plain) in SIMPLE_PAIRS:
        return {"text": plain, "source": "simple"}
    if text := simplify(pos, sense["definition"]):
        if word and repeats_headword(word, text):
            return None
        return {"text": text, "source": "lexcore-rule"}
    return None


FILLER = set("""
a an the of to or and that who which one someone something person thing in way manner
being state condition quality act process instance action fact result practice
having related relating pertaining connected with by is as for means
""".split())


def circular(word, definition):
    """A wording heuristic. Shared spelling does not establish meaning."""
    parts = set(re.findall("[a-z]+", definition.casefold())) - FILLER
    if not 1 <= len(parts) <= 2:
        return False
    for term in parts:
        shared = 0
        for left, right in zip(word.casefold(), term):
            if left != right:
                break
            shared += 1
        if shared < 4 or shared * 2 < max(len(word), len(term)):
            return False
    return True
