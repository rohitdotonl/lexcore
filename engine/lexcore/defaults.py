"""Editorial first readings for context-free lookups, keyed by exact sense ID.

These AI-assisted choices prefer current general English to dated, technical
or circular first definitions. A changed or missing sense leaves the source
order intact. Never use these preferences to rank a supplied sentence.
"""

from .ranking import identifier

FIRST = {
    "alienate": ("verb", "5ab9da316c03c5fd24ff7f86"),
    "allege": ("verb", "ca8c67a00dfb2ef4df0eb258"),
    "anonymous": ("adj", "0dd08e192f7dd9e375080d95"),
    "antics": ("noun", "bd42acdcd4819076e3194f90"),
    "arctic": ("adj", "715e6fe82e4a0460e9614967"),
    "attrition": ("noun", "d6ea572cf1c1960527be6cb8"),
    "audit": ("noun", "40bc05773c4391f283ec20a3"),
    "bat": ("noun", "e326db328ab01ce812220d94"),
    "belligerent": ("adj", "52fa821029b3c385635e633c"),
    "blitz": ("noun", "e7c640a84bf3c0ba8db44630"),
    "blockbuster": ("noun", "5db3a551322ba9e8f90fe5c6"),
    "bow": ("verb", "f15e04b8acc9847e4328b05c"),
    "broadband": ("noun", "67d0b465c53e61a6e78ff6f7"),
    "catastrophic": ("adj", "d11b07ff40c58103083553b6"),
    "clinch": ("verb", "4d265b0bea49ee5ea2cf7872"),
    "club": ("noun", "cbcd738bb2a6e02a6e273a44"),
    "coach": ("noun", "3751840577d652b7c2d18805"),
    "cocoa": ("noun", "48c9ab564d7ddd0f04cedcd8"),
    "compensate": ("verb", "7cd42debf924408006e8c254"),
    "conception": ("noun", "9666d343e7e2ccede97e460e"),
    "condensation": ("noun", "fe0c8b8374325a8cd1fe52ed"),
    "conservatory": ("noun", "0e5c45507854d261ed811a05"),
    "corps": ("noun", "76f032daebd9316c2d5a384c"),
    "correlate": ("verb", "ccdef42e46ae4eae56cf3cfc"),
    "crane": ("noun", "989ea17c82dffe074c0781fc"),
    "demise": ("noun", "4437b055454909ce0a6b2599"),
    "deposit": ("noun", "f73bd90555413d12af5cbce0"),
    "depressive": ("adj", "ee5bf70a0d9d1f0a56a7e8e9"),
    "desolation": ("noun", "7823dd7c558774809d2b766c"),
    "dismal": ("adj", "d84d3beb8958fd07fb43da2c"),
    "distillation": ("noun", "8c5007c5509e9b44013e9c33"),
    "draft": ("noun", "313ae2cd1eed463fae8d7704"),
    "dwarf": ("verb", "208ac54141dec90421576f9e"),
    "embassy": ("noun", "6f47c31ba69eafa14e7e6222"),
    "embodiment": ("noun", "bb0ef983f5297b7c785f5a90"),
    "encompass": ("verb", "5f41ad24c71f2d3ec99625a6"),
    "exaggeration": ("noun", "2d7ccab5e439db15976f6087"),
    "fatality": ("noun", "a84147ad3eb28472e2702892"),
    "genuine": ("adj", "bd75fb907305d2af61fd8c4c"),
    "getaway": ("noun", "8be823bb6efd99e20878819b"),
    "grievance": ("noun", "f350b3b43cda83e18529c161"),
    "grieve": ("verb", "256161163d29746b00ac1759"),
    "handout": ("noun", "74a9a77afe66b6d80a0798ce"),
    "harassment": ("noun", "ac2f0760b685dbeab6df609c"),
    "harbor": ("noun", "6bff22211fb6a3bfbeb590b1"),
    "harbour": ("noun", "4120bdcf2aefde1a5c577992"),
    "hover": ("verb", "d205e0bac5170e8a3312cb97"),
    "illustration": ("noun", "fb252fc22a793aa6081066db"),
    "imagery": ("noun", "eb7b365273fd5f191e22a067"),
    "implication": ("noun", "a9f6ab70b6e5e676e11ca67f"),
    "imposition": ("noun", "c603424ccf8801541a1e33e1"),
    "inflammation": ("noun", "2ed271b8bbcdd037c890f3e1"),
    "inheritance": ("noun", "817dbad66b82ffc4e3dd9633"),
    "injustice": ("noun", "210bc45cb5963de85b48bd20"),
    "input": ("noun", "cc25b972fa6f5e7eecd9bcdd"),
    "invoke": ("verb", "7b79962b5e682605aa92f6df"),
    "itinerary": ("noun", "5a0c50cf4700b1c56ab19799"),
    "legacy": ("noun", "3e392d4b24b8e66df4f5da24"),
    "legendary": ("adj", "6e9d0568e00a98601e107c21"),
    "luxury": ("noun", "b385941ec7c1847007f2e096"),
    "lyrical": ("adj", "11124d17618532f4431827e8"),
    "mamma": ("noun", "135fd06e77028f095e601442"),
    "manual": ("noun", "4a88fcf63480a4a14ff1aba2"),
    "meager": ("adj", "610564c4cd910dcdacb64ac0"),
    "meagre": ("adj", "026b19453ca5530a0fc45fb0"),
    "microscopy": ("noun", "638135d6e675adea8c4b0d0e"),
    "mimic": ("noun", "94685fe0f06ad29b35dfe9a0"),
    "miniature": ("noun", "71797f1549c004d67cf43f95"),
    "modernism": ("noun", "a542069b8776179212a46a16"),
    "modification": ("noun", "a0076033b1fdb88eb88552df"),
    "mover": ("noun", "a54fb387e2cd52b34208918f"),
    "narcissistic": ("adj", "cdc797c60f4fc59ad025ea3c"),
    "nourishment": ("noun", "dad05f42d158f86d05e256e3"),
    "obligation": ("noun", "066788ffc47dd568912c1684"),
    "optimise": ("verb", "e95efcffe38811efff7ebbdd"),
    "optimize": ("verb", "ce5c76b09ce8ad63caa29b70"),
    "organisation": ("noun", "cbca84d08caa423ea98e1bf5"),
    "organization": ("noun", "e8b7b0408236661f27d5e560"),
    "palate": ("noun", "f757dfad27504cbe98328e85"),
    "parasitic": ("adj", "d7cbd19f5753b538ea3282a2"),
    "pearl": ("noun", "b5f04577dfc5e4390998f362"),
    "pioneer": ("noun", "c1cb5e3bdd550e16817ae5d5"),
    "pitch": ("noun", "03e8c3306050e65358d65a2d"),
    "plough": ("noun", "d78098f0b6c1011d55fa91d6"),
    "plow": ("noun", "04fe5c3092682fc74864caad"),
    "portrayal": ("noun", "8e425622d830c9ad6e0b66bf"),
    "predicament": ("noun", "2527c4eb8e4739fcfdad8dd5"),
    "prefect": ("noun", "fc1c972f76773bf13629de22"),
    "proliferation": ("noun", "477da269b6a499435ce73706"),
    "proposition": ("noun", "4fff5aa72e8afb678c6230ec"),
    "query": ("verb", "c9699f34b85991d8addfa28e"),
    "queue": ("noun", "195baffe947e7b639336007d"),
    "radiator": ("noun", "2fb5feff52cfa8a0dd0666bc"),
    "ranger": ("noun", "4cc119d97e5593d30196e47d"),
    "recall": ("verb", "d7583ae8842468d6d085a2b0"),
    "recollection": ("noun", "f42141a9d1bae1eeb4e2c3ac"),
    "redundancy": ("noun", "28da77f8fa177727217279ca"),
    "refresh": ("noun", "e22b8d88f7cfa718c1af00cf"),
    "reminiscent": ("adj", "b166cdd58f051fbbb93c3850"),
    "rendering": ("noun", "ad74fe28c00b4000df655499"),
    "repel": ("verb", "4e7a43c840b50d1dcf29a8f4"),
    "resilient": ("adj", "83481c9116cb0d4e072b4b9a"),
    "resounding": ("adj", "1e13faeaf56a754f532cf9b7"),
    "revival": ("noun", "ee8ec77322e423bfcdb0424e"),
    "revolve": ("verb", "4fa1290f0edac6f5c3eb0246"),
    "ring": ("noun", "7eb6bdf1c6c4ed136508d438"),
    "rocket": ("noun", "847358f6952fbb5ccc9b5e11"),
    "royalty": ("noun", "020d9c51d5c20fb543a34e01"),
    "salon": ("noun", "c029bbe7c041aa61df3ca4aa"),
    "sanctity": ("noun", "3b2543066e13c36d8995ae1b"),
    "scepticism": ("noun", "ef9507c7b9beae3bd4caf0cf"),
    "screw": ("noun", "18f05ba00d5df7dcf6fec772"),
    "seal": ("noun", "2fc046b9764e34bb86741eb3"),
    "signal": ("noun", "310e54b4f15918da644acde4"),
    "signify": ("verb", "ac71efdbe998c01df87e3e5a"),
    "silverware": ("noun", "a5d5ae603b3ff5fa7cbbb4e1"),
    "skepticism": ("noun", "07d6ba4975ef356fb735bd79"),
    "soundtrack": ("noun", "94ba4af7dd11f0c0c256a714"),
    "soviet": ("adj", "f0e66b5408b091f0a6a1989c"),
    "spare": ("verb", "9527359e3f851fcd4e5928ec"),
    "specialise": ("verb", "f02b6b777f4a88e5eb8f9ea1"),
    "specialize": ("verb", "66ac34214e206f985b9d3ff2"),
    "stepmother": ("noun", "f3401a0de0ed78cfeef0355a"),
    "stimulation": ("noun", "007afe625dc837e504c90657"),
    "superficial": ("adj", "6cb4205274da1b7e9eb31f45"),
    "sustainable": ("adj", "586abab3fd7d41d56f3f6771"),
    "synthetic": ("adj", "faaba13930f293f609a008e9"),
    "tackle": ("verb", "93324a2d0900fcee8b0a4294"),
    "tease": ("verb", "d4dfe25ddfd7eb68300a19e3"),
    "temptation": ("noun", "3ad5b507f520379aa64ccaf7"),
    "tenacious": ("adj", "fd62a0ef6287136a262f8202"),
    "testament": ("noun", "8ac4a4f5aa6345af57504208"),
    "thickness": ("noun", "c37eaef6b694310591c5ec37"),
    "tinker": ("verb", "c823c4d45306f23acd12a1fc"),
    "toughness": ("noun", "acabb63f1893af7152d1846e"),
    "traveled": ("verb", "9c78ece3d5e27eb181d6add7"),
    "traveling": ("verb", "7a96c63650579e215f7e9cc8"),
    "travelled": ("verb", "a33c28b0c7dd3e983f7d4b2c"),
    "travelling": ("verb", "0ed4169327194e29ba025d5f"),
    "tyranny": ("noun", "eb1e06563a5ea0dad28fb737"),
    "unauthorised": ("adj", "797f3baa28310aae0de68139"),
    "unauthorized": ("adj", "6c810647c9b4ee3fd0e3db6b"),
    "universal": ("adj", "04645bdaced6b69fd77484dd"),
    "upbringing": ("noun", "4db18b61de1093984dfc3ce7"),
    "upgrade": ("noun", "f008a8df759d6a2442bf1ad4"),
    "upheaval": ("noun", "d61c824669a56d785a794d0e"),
    "utilitarian": ("adj", "46223582d9531ad4242bb330"),
    "venue": ("noun", "5a3b999de43f2a638bacf270"),
    "virtue": ("noun", "16cb75535872a4ca55dc1d6a"),
    "vitality": ("noun", "ef43b96a8e93c15277fe8726"),
    "vocational": ("adj", "87a8709c47d0c782843a6440"),
    "walnut": ("noun", "b585aec8a37c50c7bcb694a6"),
    "waterproof": ("adj", "041b8c5b32bffcc8f8e3619b"),
    "winding": ("adj", "1c6b08fc4d2694d0478c9fbd"),
    "wrongly": ("adv", "f68559c8c20c731acfb30dba"),
}

# The main entry omits a common reading present in a licensed supplement.
# Accept only that exact gloss and keep the main entry's pronunciation credit.
RESTORE = {"arctic": "wn", "mamma": "wn", "soviet": "wn", "palate": "simple", "pearl": "wn", "stepmother": "simple", "spare": "simple"}


def restore(word, groups, supplements):
    if word not in RESTORE:
        return
    pos, expected = FIRST[word]
    pairs = groups.get(pos)
    if not pairs:
        return
    for provider, category, gloss, *_ in supplements:
        if provider != RESTORE[word] or category != pos:
            continue
        if identifier(word, pos, gloss.casefold().rstrip(".")) != expected:
            continue
        text = gloss[0].upper() + gloss[1:].rstrip(".") + "."
        sense = dict(definition=text, tags=[], examples=[], inflection=False,
                     synonyms=[], antonyms=[], source="oewn" if provider == "wn" else provider)
        pairs.append((sense, pairs[0][1]))
        return


def prefer(word, groups):
    """Keep all entries, changing only the order of a confirmed match."""
    if word not in FIRST:
        return
    if word in SECONDARY:
        category, target = SECONDARY[word]
        for pos, pairs in groups:
            if pos == category:
                pairs.sort(key=lambda pair: pair[0]["id"] != target)
    category, target = FIRST[word]
    for index, (pos, pairs) in enumerate(groups):
        if category != pos:
            continue
        for number, (sense, _) in enumerate(pairs):
            if sense["id"] == target:
                pairs.insert(0, pairs.pop(number))
                groups.insert(0, groups.pop(index))
                return


# Keep the common verb accessible when the noun is first.
SECONDARY = {
    "ring": ("verb", "81a2df963f5c7e70546859dc"),
    "seal": ("verb", "f90e657a6ea58f6e00ba7ef3"),
}


def prefer_form(db, word, groups, hints, levels):
    """Rescue common inflections displaced by a competing standalone gloss."""
    from . import core, vocabulary

    current = groups[0][0]
    candidate = hints.get(word, "").lower()
    if (candidate not in ("noun", "verb") or current not in core.PART_OF_SPEECH_ORDER
            or word in FIRST or current in levels or candidate in levels):
        return
    for index, (pos, pairs) in enumerate(groups):
        if pos != candidate:
            continue
        # Only a unique, independently linked base can displace a definition.
        links = [(i, base) for i, (s, _) in enumerate(pairs)
                 if (base := vocabulary.form_reference(db, word, pos, s))]
        if links and (links[0][0] == 0 or len({base for _, base in links}) == 1):
            pairs.insert(0, pairs.pop(links[0][0]))
            groups.insert(0, groups.pop(index))
        return
