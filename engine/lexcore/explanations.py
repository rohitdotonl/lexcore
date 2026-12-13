"""Optional reading aids. Never replace the canonical gloss or affect ranking."""
import re

from .ranking import identifier

# Original AI paraphrases, compared against the specific reading. A change to
# the headword, POS or normalized definition invalidates the sense ID.
ORIGINAL = {
    "d55f7082d9c2b9d801a342e0": "Making choices based on what works in real life, even if a different idea looks better on paper.",
    "b96cacb3ad9def27a04d1165": "A mix of happiness and sadness when you miss something from the past.",
    "4ae92e6cf68b8b27ee9477c4": "To make something harder to understand on purpose so people will miss the truth.",
    "87e9eab87cb5d5717f0288dc": "To change how a program is written so it still works the same way but is harder to understand.",
    "7abc6b39adc305d933e0f546": "Having more than one possible meaning.",
    "edebd1e79e1c657cfdb934be": "Taking great care to get even the smallest details right.",
    "3e7836f040989be0e7b5cd3c": "Wanting to do good for others.",
    "fd62a0ef6287136a262f8202": "Keeping at something even when it gets difficult.",
    "198ff8f5768abdd711164add": "Found everywhere at the same time.",
    "246d8a491a644068b0e45cff": "Quickly springing back into shape after being bent or pressed.",
    "83481c9116cb0d4e072b4b9a": "Able to get back to normal quickly after something bad happens.",
    "e746d4e1105658402c06c8ca": "Having or showing opposite feelings or views about the same thing at the same time.",
    "02ea6ca01bd9a6fd0b2302a3": "Worried or unsure about what might happen.",
    "9a480b251a2b5a0c46fae0f6": "Treating everyone fairly without taking sides.",
    "4831cf7130f84d470f73426a": "Careful about spending money and avoiding waste.",
    "b177e40578ce4c95ffc279cd": "Seeming reasonable enough to be true.",
    "d6f1badfc9343a8bc9db3f1c": "Saying what you really think, even if others might dislike it.",
    "a938885b954d314857605f89": "Using few words while still making every important point.",
    "708ba4f87faa2ebdb03ccd5c": "Felt very strongly.",
    "ba5ba6060f9c3d46ead9c4fd": "Working hard and paying close attention to the task.",
    "7ef9b1da686e32e8774ec953": "Showing confidence without trying to push others around.",
    "01853d24a811609c8d750297": "Expressing ideas clearly and in a way that wins people over.",
    "f60a734377f1f5721457929f": "Unable to achieve anything, however hard you try.",
    "7ce9ed2b934a0a8fe5fab44e": "Going away as time passes.",
}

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
)
RESTRICTED = re.compile(r"\b(?:and|or|but|except|which|who|that|especially|only|usually|not|as|by|in|when|if)\b", re.I)


def simplify(pos, gloss):
    for part, pattern, template in FRAMES:
        if part != pos:
            continue
        match = pattern.fullmatch(gloss)
        if match and not RESTRICTED.search(match[1]):
            return template.format(match[1])
    return None


def explanation(sense, pos):
    if sense.get("inflection") or sense.get("reference"):
        return None
    if text := ORIGINAL.get(sense["id"]):
        return {"text": text, "source": "lexcore-ai"}
    plain = sense.get("learnerDefinition")
    if plain and identifier(sense["id"], plain) in SIMPLE_PAIRS:
        return {"text": plain, "source": "simple"}
    if text := simplify(pos, sense["definition"]):
        return {"text": text, "source": "lexcore-rule"}
    return None
