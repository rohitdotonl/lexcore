"""Optional reading aids. Never replace the canonical gloss or affect ranking."""
import re

from .ranking import identifier
from .paraphrases import PARAPHRASES, REFERENCE_IDS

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
    "020952672f31f4881ba4dba4",  # abstraction
    "f06a8a4badf56dc3226b731e",  # acidic
    "7de8cb779e9bbeae7a7897e8",  # adorn
    "231cf57f2ca877596fe908db",  # advance
    "d8a4745a839327a8677456d6",  # aluminum
    "c82bb9d1fc258d6780dd8f72",  # anguish
    "c84f9d054a682360aea89600",  # armory
    "4ed6d107d4e27da90aa6f5eb",  # artery
    "31d31c0dbe23f60b3192ebf4",  # articulate
    "bc680aa4213bc52509854d3b",  # artifact
    "f8a82182a844a6af627b928e",  # assembly
    "028a94c2061c30e9befb3601",  # assimilation
    "b94e8bc8a9ee871a77c66601",  # assimilation
    "1a52e33c8591677f956deea0",  # assurance
    "a539e5ef8c311f1ea9329fee",  # barren
    "82a3cf09bb510dd7d5ba23d3",  # blaze
    "66ad0525f5229a7c014096b0",  # blitz
    "b15c856b0ccde417964cf9e2",  # booth
    "64afb47325cc5bd78a882a01",  # bounce
    "1f7626f55c6530ff2cf9306c",  # brake
    "6566be367664251e376cf6f4",  # burglary
    "879741c294b19282c36657d8",  # chemotherapy
    "53319e4cae4f713a556939c8",  # circulation
    "a9421169d9ca8562215d0554",  # clinch
    "8eed25c3bfc30eb595ccfd9e",  # coarse
    "3c58e495d09d92672ce150ef",  # combustion
    "11386df7966849345f11dc8d",  # competence
    "6a1874e43f4ba60d1df6a071",  # conjecture
    "4191af9f4decdb6adcf80299",  # continuity
    "c9146755562d6ef2e739169f",  # coral
    "0db2e8abc37e5f17efcc69a8",  # corona
    "b6280ae36e9cd5f484fce2e7",  # corona
    "7f2301231ee53c04b9385839",  # creepy
    "25e45b341eb790a4b0ed8c9c",  # degradation
    "55af26f983dd03daff62d6b7",  # demise
    "86079628c3eaab7277baa5d2",  # denounce
    "0012ac877e22bc778b7cff9b",  # desert
    "07c9bdbd1ccebc30871b1586",  # desirable
    "f738d5fbfb37c3c6a95ba01d",  # discriminate
    "69187452b5d11b1093971b82",  # dismay
    "e97277248c534f6578362a27",  # eagle
    "45444198d5f28cc2291b8f29",  # elasticity
    "507d308e970180312fb1f6fe",  # elective
    "6d46b4efae67783eac870b33",  # electrode
    "d3700697bf46bc700460268f",  # electronics
    "6b10a72cf02ab4e000ab4e7c",  # engagement
    "421c83e17ff7da292faeb90d",  # engineer
    "50bd5fc728c6a2c27a7bb920",  # engineer
    "c268c8b390d4aef9d4645cfc",  # engineer
    "ae935718eef53b9d530dc76c",  # enterprise
    "47e20a3bd67930ef402d4f18",  # equation
    "550f1a4b9fb23265a4ee07f6",  # erect
    "1012c24784902567793c1f6a",  # excursion
    "1f6eb2bf6759206ad5930098",  # execution
    "bbed0c2e847d82327ba683d9",  # exhaust
    "a1912e89c45a216b48a56747",  # extension
    "c054f02ef9160ffff7a86d2a",  # extension
    "3a8ee8d4d28eac20f7e026e8",  # extortion
    "013781b815b51dd4af71711c",  # eyebrow
    "14b294fda090f648336c42d5",  # feedback
    "3146df5b6bc3fb2f9cbd323e",  # figurative
    "4e407f51b3d0d3d8759f8a5c",  # flatter
    "bfefe657cb14d917a34c0ec0",  # flesh
    "ea68c7d2ca35977e98012082",  # frame
    "26d9bbee309e6f6b2b8a2063",  # funky
    "980384c4c80d1f10937fc30f",  # gorge
    "1d756dc6104ecd2d1d4c61e6",  # gradual
    "74f0a431265cca7d44765f7b",  # guarantee
    "d2e2bb3483af951b84cb8859",  # harbor
    "f5c5201d37e36ba52ad7ac71",  # harbour
    "f485c148bb3991aef9ca1844",  # hazard
    "005c1e09ecc73bddd7b3f144",  # hijack
    "f0b104cb32a95d9f0b4f1c5f",  # honorable
    "b1a1a5b2fb011ec49c21c114",  # illustrate
    "0765e059030cd7eaa6a54d8e",  # incur
    "5ba2ba7c7f3934620e2cf047",  # induction
    "86390654fb7f552bea7739f0",  # inert
    "7d0093468fcc044856d77045",  # insensitive
    "2ea169a32cf4f083dfa3f728",  # insufficient
    "160332d2bb87e9ac8870ad87",  # intellectual
    "fab69d2e55cc931d3e38469e",  # interpret
    "d92eeb128d3b233cd72ffc12",  # intimate
    "ae96f0346117652559edef6e",  # irrational
    "8f1fcea6ce5ab4b264168cbf",  # latent
    "bf1e078e63dc8162ad1c3fec",  # liner
    "6a1b0142b2202778057d29d1",  # lobby
    "5584576ce6235231b8ef98e0",  # loneliness
    "c9b27a960ee66b1352cd73a0",  # mastery
    "33881951ce527b013c3c3910",  # misleading
    "be194f8865de919ef0c7e577",  # misunderstand
    "bc10bb0da5718d55e42c4ba7",  # morality
    "600d4aeab20eacf4352cc391",  # mythology
    "ebf69abfe2fb84b3e746d6fe",  # otter
    "33f8c2de800614c5cb108f1a",  # overthrow
    "372965986412615a9550becb",  # overturn
    "c994d9b2590b0f9c9f25ef20",  # paddle
    "fe9f19fac17af3cbb561e3d5",  # pandemic
    "29d4095948f706cfff7adce6",  # patch
    "638e30a0cc84230ec1292f9b",  # pearl
    "a4789818cbf9f33909ab41f2",  # physiological
    "e1c88b6dccf04aa598b378da",  # pitch
    "3f68118ae4b0658a592ca095",  # plaque
    "732ab11c6f2d4b0b5e04e58c",  # plaster
    "e5d12f9a4acb8276568c7dfd",  # plume
    "e148a0cfdddf17f0866547ff",  # pointless
    "b16ebc1e0810c270623a666d",  # powder
    "5130cc3b8cbda48bdf119088",  # preliminary
    "4e2e7ab5100f1f45dd47e859",  # prevail
    "eb14307c3e0b0c06e6c0c6fa",  # prevail
    "50658d87224193d83a9d3bcc",  # protagonist
    "7826541b90c551a47dfd3761",  # pudding
    "b04fbb19b36e3253521be744",  # pulse
    "acc5df703d39fa321de8d141",  # queer
    "4a9e70e489f100830203d3f2",  # rally
    "c0c42ec2edbaaa8e3bba152d",  # rattle
    "721427731fc3a8e5f2c6f09d",  # reassurance
    "1667efdd2d6d33c2ecce839a",  # reckon
    "ec15cf26e9135f16a686322f",  # relay
    "81d75715c95b542506530af1",  # relic
    "aae332aac3e2dc60f074a6a3",  # resilience
    "7c3052d62df52fb56204c4b3",  # riddle
    "7c3a6288cb938f5fdb9fd6f7",  # sandstone
    "156cda077a3876082334b257",  # secondary
    "1ee0041a687e52cfc43789d9",  # shift
    "594ead72bd6255db8b593cf8",  # sophisticated
    "8be193ee084ce395227dab71",  # speculate
    "2ec67b67aa21004b78dd54ea",  # split
    "82d82d5ffb8e991488cbd1cf",  # steer
    "3bdea34697fc764a3f883eac",  # strain
    "23db01961e7bee571521d00e",  # stringent
    "869951279022c75d197626d3",  # stroke
    "0d25265378365f41f4eb9c85",  # suburban
    "05ad760b1c1684dfcd7b9dbf",  # surrender
    "b4a0909c687638469bb8c075",  # suspension
    "d0278656c6f67e63524d291d",  # sweep
    "b83ff5f4686921bbac2e8370",  # sympathize
    "1255f654338491f1e3fa575e",  # synthesis
    "5dc93bb4ecd41a0de59a06d2",  # tackle
    "cf3ee6521de1df1e03089f72",  # temper
    "bfdbfb6a0b0fd90713a4320d",  # torment
    "2621e037de23ca5132f9c41f",  # toxic
    "ec709bf2a258c425a73f24d4",  # transparent
    "83143516a4de56d9ab357d15",  # tuition
    "2754a0f36e3a3f6575c623b6",  # turbulent
    "6cbeab4bb39c9c6dc15be5cc",  # tutor
    "2fdd0caf5371bc4aef1a34e7",  # uncanny
    "9691bf90e6089851e0ceea95",  # unload
    "752e0997616a081685b75b20",  # upheaval
    "4b8b0ddc3633239f69237004",  # vertical
    "905fb85eb9615bdd56ec57bc",  # vinegar
    "db9b09404cc80b2f4007f977",  # weary
    "ae315759db14bc4f3ae573a9",  # welfare
    "ab642664315973536d561375",  # whiskey
    "ca6f4412f6446ae64f325d52",  # whistle
    "0abad437eaf32cf64e143da2",  # constant
    "203c631c2c3cb9ef98542908",  # emergence
    "223f32df64643a76ebb80d6e",  # harvest
    "b79a3f4fbd58398bcca81eed",  # inert
    "c1f94374c09fa07d219876d1",  # laundry
    "d49c985b62c41732ff9bb75c",  # overturn
    "219170308f0b650ba7c22626",  # patriotic
    "dc5cd1a3fe71cb48323a804f",  # patriotism
    "ea1d82f32b88231252daa724",  # presidency
    "776466f3505d90dfff999c16",  # queue
    "9c42afcaa7cf482ea5240abd",  # quotation
    "d691030871aee4209bcc2047",  # relativity
    "a5a585dd620c323729fbe3c2",  # reverse
    "2c44ffe8f5d1221eb930686a",  # revolutionary
    "1fefe4b9c892220924d3dca4",  # sneeze
    "499e16e6e3e1cdc5ac8e52f8",  # utter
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
    ("noun", re.compile(r"(?:the|an) (?:act|act or process|process|practice) of ((?!something |anything |nothing )[a-z]+ing(?: [a-zA-Z'-]+){1,6})[.]", re.I), "{}."),
    ("noun", re.compile(r"a person who " + PHRASE, re.I), "Someone who {}."),
    ("noun", re.compile(r"a (?:specialist|expert) in " + PHRASE, re.I), "Someone skilled in {}."),
    ("noun", re.compile(r"the (?:absence|lack) of " + PHRASE, re.I), "Having no {}."),
    ("adj", re.compile(r"relating to " + PHRASE, re.I), "Connected with {}."),
    ("adj", re.compile(r"characterized by " + PHRASE, re.I), "Marked by {}."),
    ("adj", re.compile(r"devoid of " + PHRASE, re.I), "Completely without {}."),
    ("adj", re.compile(r"resembling " + PHRASE, re.I), "Similar to {}."),
    ("adj", re.compile(r"having the (?:quality|character|nature|appearance|form) of " + PHRASE, re.I), "Like {}."),
    ("adv", re.compile(r"in (an? [A-Za-z]+(?:[-'’ ][A-Za-z]+){0,6}) manner[.]", re.I), "In {} way."),
    ("verb", re.compile(r"to (?:render|cause to become) " + PHRASE, re.I), "To make {}."),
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
    if text.startswith("Being ") or text.startswith("In a ") or text.startswith("In an "):
        return circular(word, text)
    return False


def explanation(sense, pos, word=""):
    if sense.get("inflection"):
        return None
    target = REFERENCE_IDS.get(sense["id"])
    if target or sense.get("reference"):
        if target and (sense.get("reference") or {}).get("id") == target:
            return {"text": PARAPHRASES[sense["id"]][1], "source": "lexcore-ai"}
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
