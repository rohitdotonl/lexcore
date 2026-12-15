import difflib
import json
import re
import unicodedata
import zlib

from . import capitalization, case_alias, codec, context_evidence, contextual, defaults, example_review, explanations, objects, plurals, pronunciation, register, syntax, vocabulary
from .alignment import align
from .examples import EVIDENCE_EXAMPLES
from .grammar import adjustments, refine_usage
from .ranking import identifier, order
from .spelling import (
    DETERMINERS, PARTICLES, PREPOSITIONS, TAIL_PREPOSITIONS, allows_gap, correct, inflections_in,
    intervening_adverb, lemmas, literal_use, named_object, object_gap, particle_boundary, phrase_context, resolve,
)

WORD = re.compile(r"[^\W\d_]+(?:[ '-][^\W\d_]+)*\Z")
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
LOW_PRIORITY = {
    "archaic",
    "obsolete",
    "dated",
    "rare",
    "uncommon",
    "nonstandard",
    "historical",
}
PART_OF_SPEECH_ORDER = {"noun": 0, "verb": 1, "adj": 2, "adv": 3}
REGIONAL = {
    "vapour": "vapor",
    "rigour": "rigor",
    "splendour": "splendor",
    "savour": "savor",
    "behaviourally": "behaviorally",
    "colourful": "colorful",
    "humourless": "humorless",
    "labouring": "laboring",
    "woollen": "woolen",
    "skilful": "skillful",
    "skilfully": "skillfully",
    "pyjamas": "pajamas",
    "haemoglobin": "hemoglobin",
    "foetus": "fetus",
    "anaesthetic": "anesthetic",
    "anaesthesia": "anesthesia",
    "leukaemia": "leukemia",
    "encyclopaedia": "encyclopedia",
    "sceptic": "skeptic",
    "sceptically": "skeptically",
    "pretence": "pretense",
    "omelette": "omelet",
    "armoury": "armory",
    "diarrhoea": "diarrhea",
    "meagre": "meager",
    "tranquillity": "tranquility",
    "sulphur": "sulfur",
    "modernise": "modernize",
    "modernisation": "modernization",
    "colourless": "colorless",
    "scepticism": "skepticism",
    "paediatric": "pediatric",
    "paediatrician": "pediatrician",
    "orthopaedic": "orthopedic",
    "oesophagus": "esophagus",
    "labourer": "laborer",
    "ageing": "aging",
    "cosiness": "coziness",
    "cosy": "cozy",
    "harbour": "harbor",
    "neighbourly": "neighborly",
    "yoghurt": "yogurt",
    "plough": "plow",
    "aeroplane": "airplane",
    "colour": "color",
    "favour": "favor",
    "favourite": "favorite",
    "honour": "honor",
    "humour": "humor",
    "labour": "labor",
    "neighbour": "neighbor",
    "behaviour": "behavior",
    "centre": "center",
    "theatre": "theater",
    "metre": "meter",
    "litre": "liter",
    "defence": "defense",
    "offence": "offense",
    "travelling": "traveling",
    "travelled": "traveled",
    "catalogue": "catalog",
    "dialogue": "dialog",
    "anaemia": "anemia",
    "grey": "gray",
    "jewellery": "jewelry",
    "aluminium": "aluminum",
    "programme": "program",
    "tyre": "tire",
    "analyse": "analyze",
    "cheque": "check",
    "chequered": "checkered",
    "millimetre": "millimeter",
    "moustache": "mustache",
    "organiser": "organizer",
    "socialisation": "socialization",
    "socialise": "socialize",
    "sympathise": "sympathize",
    "tumour": "tumor",
    "unauthorised": "unauthorized",
    "utilisation": "utilization",
    "vigour": "vigor",
    "organise": "organize",
    "organisation": "organization",
    "realise": "realize",
    "recognise": "recognize",
    "criticise": "criticize",
    "prioritise": "prioritize",
    "traveller": "traveler",
    "kilometre": "kilometer",
    "centimetre": "centimeter",
    "flavour": "flavor",
    "odour": "odor",
    "rumour": "rumor",
    "licence": "license",
    "apologise": "apologize",
    "normalise": "normalize",
    "emphasise": "emphasize",
    "optimise": "optimize",
    "customise": "customize",
    "specialise": "specialize",
    "neighbourhood": "neighborhood",
    "manoeuvre": "maneuver",
    "counsellor": "counselor",
    "fulfil": "fulfill",
    "labelled": "labeled",
    "cancelled": "canceled",
    "enrolment": "enrollment",
    "marvellous": "marvelous",
    "sceptical": "skeptical",
}
# Brackets mark the two headwords in each note and the matching form in each example.
CONFUSED = [
    (
        "To [assure] someone is to tell them something with confidence. To [reassure] them is to ease a worry.",
        "I [assure] you the figures are correct.",
        "Call home to [reassure] your parents.",
    ),
    (
        "Use [bring] for movement towards the speaker or another chosen point and [take] for movement away from it.",
        "Please [bring] your notes here.",
        "Please [take] these forms to reception.",
    ),
    (
        "You [teach] someone a skill and they [learn] it.",
        "I [teach] children to swim.",
        "Children [learn] to swim here.",
    ),
    (
        "You [win] a contest and [beat] an opponent.",
        "We hope to [win] the final.",
        "Can we [beat] the champions?",
    ),
    (
        "A [salary] is typically a fixed regular amount for a job. A [wage] is often expressed as an hourly rate.",
        "The post offers an annual [salary].",
        "The hourly [wage] went up.",
    ),
    (
        "[Sensible] means showing good judgement. [Sensitive] can mean easily affected by something.",
        "Taking a map was a [sensible] decision.",
        "My eyes are [sensitive] to light.",
    ),
    (
        "You [remember] something yourself. You [remind] someone so they remember it.",
        "I [remember] her birthday.",
        "Please [remind] me to call.",
    ),
    (
        "Use [say] for the words spoken. Use [tell] with a person when giving them information.",
        "What did she [say] to you?",
        "What did she [tell] you?",
    ),
    (
        "You [watch] something by paying attention with your eyes and [listen] to something by paying attention with your ears.",
        "I [watch] birds through binoculars.",
        "I [listen] to their calls.",
    ),
    (
        "For time off work, [holiday] is common in Britain and [vacation] in the US. Both use holiday for a special day.",
        "We are on [holiday] in Wales.",
        "We are on [vacation] in Maine.",
    ),
    (
        "A [trip] often includes a visit and return. A [journey] focuses on travel from one place to another.",
        "Our weekend [trip] included a museum visit.",
        "The train [journey] took two hours.",
    ),
    (
        "A [job] can be one paid position. [Work] in the sense of employment is usually uncountable.",
        "I found a new [job].",
        "I am looking for [work].",
    ),
    (
        "[Alone] means without other people. [Lonely] describes sadness about a lack of company.",
        "I enjoy walking [alone].",
        "She felt [lonely] in the crowd.",
    ),
    (
        "You [discover] something that already exists and [invent] something new.",
        "Researchers hope to [discover] another species.",
        "Can you [invent] a new game?",
    ),
    (
        "A [custom] is a practice shared by a group. A [habit] is something a person does regularly.",
        "Sharing bread is a local [custom].",
        "Reading before bed is my [habit].",
    ),
    (
        "A [floor] is the surface you walk on inside a building. The [ground] is the surface of the earth.",
        "The kitchen [floor] is tiled.",
        "Rain soaked the [ground].",
    ),
    (
        "A [house] is a building. A [home] is where you live or feel you belong.",
        "The [house] has three bedrooms.",
        "This city feels like [home].",
    ),
    (
        "[Shade] gives shelter from direct light. A [shadow] is the dark shape cast by an object blocking light.",
        "We sat in the [shade].",
        "The tree cast a long [shadow].",
    ),
    (
        "[Fun] describes enjoyment. [Funny] can mean amusing or strange.",
        "The picnic was [fun].",
        "His [funny] story made us laugh.",
    ),
    (
        "[Late] can mean after the expected time. [Lately] means recently.",
        "The train arrived [late].",
        "Have you seen her [lately]?",
    ),
    (
        "As an adverb [hard] can mean with great effort. [Hardly] means almost not.",
        "They trained [hard] for the race.",
        "I could [hardly] hear him.",
    ),
    (
        "To [deny] a claim is to say it is untrue. To [refuse] an offer is to decline it.",
        "They [deny] any involvement.",
        "I must [refuse] the invitation.",
    ),
    (
        "[Effective] means achieving the intended result. [Efficient] means doing so with little waste.",
        "The treatment was [effective] against pain.",
        "An [efficient] engine uses less fuel.",
    ),
    (
        "To [expand] is to grow or make larger. To [extend] often means to add to a length or period.",
        "Hot gases [expand].",
        "Can we [extend] the deadline?",
    ),
    (
        "[Affect] is usually a verb meaning “to influence,” whereas [effect] is usually a noun meaning “a result.”",
        "The weather [affected] our plans.",
        "The weather had an [effect] on our plans.",
    ),
    (
        "To [accept] something is to agree to it or receive it. [Except] means “apart from.”",
        "I [accepted] every invitation.",
        "I went to every party [except] one.",
    ),
    (
        "[Advice] is a noun meaning “a recommendation.” To [advise] is to offer one.",
        "I asked for her [advice] about the job.",
        "She [advised] me to take the job.",
    ),
    (
        "A [compliment] expresses praise. A [complement] is something that completes or goes well with something else.",
        "She paid me a [compliment] on my scarf.",
        "The scarf was a perfect [complement] to my coat.",
    ),
    (
        "[Its] shows possession. [It’s] is short for “it is” or “it has.”",
        "The bird spread [its] wings.",
        "[It’s] about to fly.",
    ),
    (
        "[Principal] can mean “most important” or refer to a person in charge. A [principle] is a rule or belief.",
        "Fairness was our [principal] concern.",
        "We tried to uphold the [principle] of fairness.",
    ),
    (
        "[Stationary] means “not moving.” [Stationery] refers to paper and other writing materials.",
        "The van remained [stationary] outside the shop.",
        "The van was delivering [stationery] to the shop.",
    ),
    (
        "Use [than] for comparisons and [then] for a time or a step in a sequence.",
        "We arrived earlier [than] usual.",
        "We put down our bags and [then] went for a walk.",
    ),
    (
        "[Weather] refers to conditions such as rain or sunshine. [Whether] introduces a choice or an uncertainty.",
        "The [weather] may change.",
        "We haven’t decided [whether] to go.",
    ),
    (
        "[Loose] usually means “not firmly attached.” To [lose] something is to misplace it or cease to have it.",
        "One of my earrings is [loose].",
        "I don’t want to [lose] it.",
    ),
    (
        "A [desert] is a dry region. A [dessert] is a sweet dish often served at the end of a meal.",
        "We camped in the [desert].",
        "We had dates for [dessert].",
    ),
    (
        "To [cite] is to name or quote a source. A [site] is a place.",
        "The report [cites] an archaeological survey.",
        "The survey describes the [site] of an ancient town.",
    ),
    (
        "[Their] shows possession. [There] can point to a place or introduce a statement.",
        "They left [their] bags by the door.",
        "The bags are still [there].",
    ),
    (
        "[Discreet] means “tactful or careful.” [Discrete] means “separate and distinct.”",
        "The interviewer asked a [discreet] question.",
        "The interview had three [discrete] stages.",
    ),
    (
        "To [elicit] is to draw out a response. [Illicit] means forbidden by law or rules.",
        "The question may [elicit] a laugh.",
        "They investigated the [illicit] trade.",
    ),
    (
        "To [flaunt] is to show off. To [flout] is to openly disregard a rule.",
        "He likes to [flaunt] his wealth.",
        "Drivers who [flout] the rules face fines.",
    ),
    (
        "Speakers [imply] something by hinting at it. Listeners [infer] it from the clues.",
        "Did you mean to [imply] that I was late?",
        "What can we [infer] from her reply?",
    ),
    (
        "People [emigrate] from the country they leave and [immigrate] to the country they settle in.",
        "We plan to [emigrate] from Italy.",
        "We hope to [immigrate] to Canada.",
    ),
    (
        "[Complacent] means too satisfied to notice problems. [Complaisant] means eager to please.",
        "Success made the team [complacent].",
        "Our [complaisant] host agreed to every request.",
    ),
    (
        "[Disinterested] traditionally means impartial. [Uninterested] means lacking interest.",
        "Both sides wanted a [disinterested] judge.",
        "The children seemed [uninterested] in the debate.",
    ),
    (
        "[Historic] means important in history. [Historical] means related to the past.",
        "The treaty was a [historic] achievement.",
        "The museum keeps [historical] records.",
    ),
    (
        "A [classic] is a lasting example of excellence. [Classical] can refer to ancient Greece or Rome.",
        "That novel is a [classic].",
        "She studies [classical] Greek.",
    ),
    (
        "[Continual] often describes repeated events. [Continuous] stresses that there are no breaks.",
        "The [continual] interruptions annoyed us.",
        "The machine made a [continuous] hum.",
    ),
    (
        "[Economic] concerns the economy. [Economical] means avoiding waste.",
        "The report predicts [economic] growth.",
        "Taking the bus is more [economical].",
    ),
    (
        "[Farther] often describes physical distance. [Further] also works for distance and can mean additional.",
        "We walked a mile [farther].",
        "Please contact us for [further] details.",
    ),
    (
        "Use [fewer] for things you count individually and [less] for an amount you measure.",
        "There are [fewer] cars today.",
        "We used [less] fuel.",
    ),
    (
        "[Hanged] usually refers to death by hanging. [Hung] is usual for objects suspended from something.",
        "The history book says the prisoner was [hanged].",
        "We [hung] the painting above the sofa.",
    ),
    (
        "To [lay] is to put something down. To [lie] can mean to rest in a flat position.",
        "Please [lay] the blanket on the grass.",
        "I want to [lie] down.",
    ),
    (
        "To [precede] is to come before. To [proceed] is to go ahead.",
        "A short talk will [precede] the film.",
        "You may [proceed] to the next room.",
    ),
    (
        "To [prescribe] is to recommend or order. To [proscribe] is to forbid.",
        "A doctor can [prescribe] medicine.",
        "The rules [proscribe] outside help.",
    ),
    (
        "To [appraise] is to assess value. To [apprise] someone is to inform them.",
        "Can you [appraise] this painting?",
        "Please [apprise] us of any changes.",
    ),
    (
        "[Climatic] concerns climate. [Climactic] describes a high point in a sequence.",
        "Plants adapt to [climatic] conditions.",
        "Everyone remembers the [climactic] scene.",
    ),
    (
        "A [council] is a group that meets to decide things. [Counsel] can mean advice.",
        "The [council] approved the budget.",
        "She sought her mentor’s [counsel].",
    ),
    (
        "[Dual] means having two parts or roles. A [duel] is a contest between two opponents.",
        "The room serves a [dual] purpose.",
        "The race became a [duel] between teammates.",
    ),
    (
        "To [ensure] is to make certain. To [insure] is to arrange insurance coverage.",
        "We called to [ensure] a seat was available.",
        "Remember to [insure] the car.",
    ),
    (
        "A [foreword] introduces a book. [Forward] can mean toward the front.",
        "Her editor wrote the [foreword].",
        "He leaned [forward] to listen.",
    ),
    (
        "A [hoard] is a hidden or saved collection. A [horde] is a large crowd.",
        "They found a [hoard] of coins.",
        "A [horde] of fans arrived.",
    ),
    (
        "[Lighting] provides light. [Lightning] is a flash of electricity in the sky.",
        "The kitchen needs better [lighting].",
        "We saw [lightning] above the hills.",
    ),
    (
        "A [medal] is an award. To [meddle] is to interfere.",
        "She won a silver [medal].",
        "Please don’t [meddle] in their affairs.",
    ),
    (
        "The [palate] is the roof of the mouth or the sense of taste. A [palette] can hold an artist’s paints.",
        "The sauce suits my [palate].",
        "She mixed blue and yellow on her [palette].",
    ),
    (
        "A [pedal] is a control you press with your foot. To [peddle] is to sell goods.",
        "My foot slipped off the [pedal].",
        "Vendors [peddle] fruit in the square.",
    ),
    (
        "A [peak] is a high point. A [peek] is a quick look.",
        "Snow covered the [peak].",
        "Take a [peek] inside.",
    ),
    (
        "To [pore] over something is to study it closely. To [pour] is to make liquid flow.",
        "We had to [pore] over the maps.",
        "Please [pour] the tea.",
    ),
    (
        "[Premier] can mean most important. A [premiere] is a first public performance.",
        "This is the city’s [premier] concert hall.",
        "We attended the film’s [premiere].",
    ),
    (
        "Use [rack] for a storage frame. [Wrack] can mean ruin, as in “wrack and ruin.”",
        "Put your coat on the [rack].",
        "The building fell into [wrack] and ruin.",
    ),
    (
        "A [reign] is a period of rule. A [rein] is a strap used to guide a horse.",
        "The queen’s [reign] lasted decades.",
        "The rider held a [rein] in each hand.",
    ),
    (
        "To [shear] is to cut off wool or hair. [Sheer] can mean very steep or very thin.",
        "They [shear] the sheep in spring.",
        "A [sheer] cliff rose above us.",
    ),
    (
        "A [shudder] is a sudden tremble. A [shutter] can cover a window.",
        "A [shudder] ran through me.",
        "The wind rattled the [shutter].",
    ),
    (
        "[Sleight] is skillful trickery. [Slight] can mean small in degree.",
        "The magician used [sleight] of hand.",
        "There was a [slight] delay.",
    ),
    (
        "[Tortuous] means full of twists or complications. [Torturous] means causing great suffering.",
        "A [tortuous] road led uphill.",
        "The wait felt [torturous].",
    ),
    (
        "To [wave] is to move a hand in greeting or signaling. To [waive] is to give up a right or set aside a requirement.",
        "We stopped to [wave] goodbye.",
        "The bank agreed to [waive] the fee.",
    ),
    (
        "To [wreak] is to cause something destructive. To [reek] is to smell strongly, usually unpleasantly.",
        "A storm can [wreak] havoc.",
        "The clothes [reek] of smoke.",
    ),
    (
        "[Access] is a way in or permission to enter. [Excess] means more than needed.",
        "Guests have [access] to the pool.",
        "Drain the [excess] water.",
    ),
    (
        "To [adapt] is to adjust. To [adopt] can mean to take something up as your own.",
        "We must [adapt] to change.",
        "The board will [adopt] a new policy.",
    ),
    (
        "An [aisle] is a passage between rows. An [isle] is an island.",
        "She walked down the [aisle].",
        "They sailed to a rocky [isle].",
    ),
    (
        "[Allowed] means permitted. [Aloud] means in a voice others can hear.",
        "No pets are [allowed].",
        "Please read the letter [aloud].",
    ),
    (
        "An [allusion] is an indirect reference. An [illusion] is a misleading impression.",
        "The title is an [allusion] to Shakespeare.",
        "Mirrors create the [illusion] of space.",
    ),
    (
        "To [allude] is to refer indirectly. To [elude] is to escape or remain beyond reach.",
        "The poems [allude] to her childhood.",
        "The answer continued to [elude] me.",
    ),
    (
        "[Altar] names a sacred table. To [alter] is to change something.",
        "Flowers stood on the [altar].",
        "We had to [alter] our plans.",
    ),
    (
        "[Amoral] means outside or unconcerned with morality. [Immoral] means morally wrong.",
        "The story portrays money as an [amoral] force.",
        "They considered cheating [immoral].",
    ),
    (
        "An [anecdote] is a short story. An [antidote] counteracts a poison or harmful effect.",
        "He told a funny [anecdote].",
        "The hospital had the [antidote].",
    ),
    (
        "[Aural] relates to hearing. [Oral] relates to the mouth or speech.",
        "We practiced [aural] recognition of notes.",
        "The course includes an [oral] exam.",
    ),
    (
        "[Bare] means uncovered. [Bear] can mean to carry or endure.",
        "He walked on the sand in [bare] feet.",
        "I can’t [bear] the noise.",
    ),
    (
        "[Beside] means next to. [Besides] can mean in addition to.",
        "She sat [beside] me.",
        "Who came [besides] you?",
    ),
    (
        "A [brake] slows motion. To [break] something can mean to damage or split it.",
        "She pressed the [brake].",
        "Be careful not to [break] the glass.",
    ),
    (
        "[Breath] is the noun for air taken in or out. [Breathe] is the verb.",
        "Take a deep [breath].",
        "Try to [breathe] slowly.",
    ),
    (
        "A [bridal] gown is for a bride. A [bridle] is used to guide a horse.",
        "She wore a [bridal] veil.",
        "The horse wore a leather [bridle].",
    ),
    (
        "[Capital] can mean a seat of government. A [capitol] is a building where lawmakers meet.",
        "Austin is the [capital] of Texas.",
        "We toured the state [capitol].",
    ),
    (
        "[Coarse] means rough. A [course] can be a path or a series of lessons.",
        "The cloth felt [coarse].",
        "I took a drawing [course].",
    ),
    (
        "A [conscience] guides your sense of right and wrong. [Conscious] means awake or aware.",
        "My [conscience] troubled me.",
        "The patient was [conscious].",
    ),
    (
        "[Convince] often concerns what someone believes. [Persuade] often concerns what someone agrees to do.",
        "The evidence may [convince] the jury of her innocence.",
        "Can you [persuade] him to stay?",
    ),
    (
        "A [cue] is a signal. A [queue] is a line of people or things waiting.",
        "That was my [cue] to leave.",
        "We joined the [queue].",
    ),
    (
        "[Dairy] relates to milk products. A [diary] records personal experiences.",
        "She avoids [dairy] products.",
        "He keeps a [diary].",
    ),
    (
        "A [device] is a tool. To [devise] is to think up a plan or solution.",
        "This [device] measures rainfall.",
        "We need to [devise] a test.",
    ),
    (
        "To [defuse] a situation is to ease tension. To [diffuse] something is to spread it out.",
        "A joke helped [defuse] the argument.",
        "Curtains [diffuse] the light.",
    ),
    (
        "[Dependent] describes someone who relies on another. [Dependant] is a British noun for someone supported by another.",
        "The town is [dependent] on tourism.",
        "She listed her child as a [dependant].",
    ),
    (
        "[Eminent] means distinguished. [Imminent] means about to happen.",
        "An [eminent] scientist spoke.",
        "A storm seemed [imminent].",
    ),
    (
        "To [envelop] is to surround. An [envelope] holds a letter.",
        "Fog began to [envelop] the hill.",
        "I sealed the [envelope].",
    ),
    (
        "[Explicit] means stated clearly. [Implicit] means understood without being stated directly.",
        "We received [explicit] instructions.",
        "Her silence suggested [implicit] agreement.",
    ),
    (
        "A [fair] price is reasonable. A [fare] is the price of a ride.",
        "That seems [fair] to me.",
        "What is the bus [fare]?",
    ),
    (
        "[Faint] can mean barely noticeable. A [feint] is a deceptive move.",
        "I heard a [faint] sound.",
        "The player made a [feint] to the left.",
    ),
    (
        "[Flair] is a natural talent or sense of style. A [flare] is a sudden burst of light or flame.",
        "She has a [flair] for design.",
        "A bright [flare] lit the sky.",
    ),
    (
        "[Flour] is ground grain. A [flower] is a bloom.",
        "We need [flour] for bread.",
        "A yellow [flower] opened.",
    ),
    (
        "[Formally] can mean officially or according to a set procedure. [Formerly] means previously.",
        "The agreement was [formally] approved.",
        "The building was [formerly] a school.",
    ),
    (
        "To [grate] food is to shred it by rubbing. [Great] can mean excellent.",
        "Please [grate] the cheese.",
        "The soup tastes [great].",
    ),
    (
        "To [hear] is to notice sound. [Here] means in this place.",
        "Can you [hear] the bell?",
        "Sit [here] with me.",
    ),
    (
        "A [hole] is an opening. [Whole] means complete.",
        "There is a [hole] in my sock.",
        "We spent the [whole] day outside.",
    ),
    (
        "[Later] refers to a time afterward. [Latter] refers to the second of two things mentioned.",
        "I will call [later].",
        "Of tea and coffee, I prefer the [latter].",
    ),
    (
        "To [lead] can mean to guide. [Led] is its past tense.",
        "Will you [lead] the tour?",
        "She [led] the tour yesterday.",
    ),
    (
        "To [lend] is to give temporarily. To [borrow] is to receive temporarily.",
        "Can you [lend] me a pen?",
        "May I [borrow] your pen?",
    ),
    (
        "A [lesson] teaches something. To [lessen] is to reduce.",
        "Our first [lesson] starts at nine.",
        "Rest may [lessen] the pain.",
    ),
    (
        "[Literal] describes the exact meaning of words. [Figurative] describes a meaning conveyed through comparison or imagery.",
        "Take the directions in their [literal] sense.",
        "The poem uses [figurative] language.",
    ),
    (
        "[Marshal] can mean to gather and organize. [Martial] relates to war or the military.",
        "We need to [marshal] our thoughts.",
        "He studies [martial] arts.",
    ),
    (
        "A [moral] can be a lesson about right and wrong. [Morale] is a group’s confidence or enthusiasm.",
        "What is the [moral] of the story?",
        "The win lifted team [morale].",
    ),
    (
        "[Passed] is the past tense of pass. [Past] can mean beyond a point.",
        "We [passed] the station.",
        "We drove [past] the station.",
    ),
    (
        "[Peace] is freedom from conflict. A [piece] is a part of something.",
        "They hoped for [peace].",
        "I cut a [piece] of cake.",
    ),
    (
        "[Plain] can mean simple. A [plane] can be an aircraft.",
        "She chose a [plain] shirt.",
        "The [plane] landed safely.",
    ),
    (
        "[Personal] relates to an individual. [Personnel] means staff.",
        "That is a [personal] matter.",
        "Only authorized [personnel] may enter.",
    ),
    (
        "To [pray] is to speak to a deity. [Prey] is an animal hunted by another.",
        "People gather to [pray].",
        "The owl spotted its [prey].",
    ),
    (
        "[Quiet] means making little noise. [Quite] can mean fairly or completely.",
        "The room was [quiet].",
        "I am [quite] sure.",
    ),
    (
        "To [raise] something is to lift it. To [rise] is to move upward.",
        "Please [raise] your hand.",
        "We watched the sun [rise].",
    ),
    (
        "A [role] is a part or function. To [roll] is to turn over and over.",
        "She got the lead [role].",
        "The ball began to [roll].",
    ),
    (
        "A [scene] is a setting or part of a play. [Seen] is the past participle of see.",
        "The last [scene] was funny.",
        "Have you [seen] my keys?",
    ),
    (
        "To [sew] is to stitch. To [sow] is to plant seeds.",
        "I can [sew] a button on.",
        "We [sow] beans in spring.",
    ),
    (
        "[Sole] can mean only. [Soul] can mean the spiritual part of a person.",
        "She was the [sole] witness.",
        "The music stirred his [soul].",
    ),
    (
        "A [statue] is a sculpted figure. A [statute] is a written law.",
        "A bronze [statue] stands outside.",
        "The [statute] took effect in May.",
    ),
    (
        "To [steal] is to take without permission. [Steel] is a metal made mainly from iron.",
        "Someone tried to [steal] my bike.",
        "The frame is made of [steel].",
    ),
    (
        "[To] can indicate direction. [Too] can mean also or excessively.",
        "We went [to] town.",
        "I went [too].",
    ),
    (
        "[Your] shows possession. [You’re] means “you are.”",
        "Is this [your] bag?",
        "[You’re] welcome to stay.",
    ),
    (
        "A [board] can be a flat piece of wood. [Bored] describes someone who lacks interest.",
        "We cut the [board] in half.",
        "The children looked [bored].",
    ),
    (
        "A [bough] is a tree branch. A [bow] can be a knot with loops.",
        "An owl perched on the [bough].",
        "Tie the ribbon in a [bow].",
    ),
    (
        "A [berry] is a small fruit. To [bury] something is to put it underground.",
        "She picked a ripe [berry].",
        "Dogs sometimes [bury] bones.",
    ),
    (
        "A [birth] is the start of a life. A [berth] can be a bed on a train or ship.",
        "We celebrated the [birth] of our son.",
        "I booked a lower [berth].",
    ),
    (
        "A [beach] is a stretch of sand or pebbles by water. A [beech] is a tree.",
        "We walked along the [beach].",
        "A tall [beech] shaded the house.",
    ),
    (
        "A [bench] is a long seat. A [bunch] is a group of things together.",
        "We sat on a [bench].",
        "I bought a [bunch] of grapes.",
    ),
    (
        "A [cell] can be a small room. To [sell] is to give something in exchange for money.",
        "The prisoner returned to his [cell].",
        "We plan to [sell] the car.",
    ),
    (
        "A [cent] is a hundredth of a dollar. A [scent] is a smell.",
        "It cost one [cent].",
        "I love the [scent] of pine.",
    ),
    (
        "A [chord] is a combination of musical notes. A [cord] is a length of string or cable.",
        "Play a major [chord].",
        "Unplug the power [cord].",
    ),
    (
        "A [cereal] is a grain or a breakfast food made from grain. A [serial] is a story told in parts.",
        "I poured milk on my [cereal].",
        "She wrote a radio [serial].",
    ),
    (
        "[Choose] is the present form. [Chose] is the simple past.",
        "Please [choose] a seat.",
        "I [chose] the window seat.",
    ),
    (
        "To [climb] is to go up. A [clime] is a region with a particular climate.",
        "We can [climb] that hill.",
        "They moved to a warmer [clime].",
    ),
    (
        "[Cloth] is fabric. [Clothes] are things you wear.",
        "Cut the [cloth] carefully.",
        "Pack some warm [clothes].",
    ),
    (
        "A [colonel] is a military officer. A [kernel] can be the edible part of a nut.",
        "The [colonel] retired last year.",
        "The shell protects the [kernel].",
    ),
    (
        "A [customer] buys goods or services. A [costumer] supplies costumes.",
        "The [customer] asked for a receipt.",
        "The [costumer] fitted the actors for wigs.",
    ),
    (
        "[Dear] can mean much loved. A [deer] is a hoofed animal.",
        "She is a [dear] friend.",
        "A [deer] crossed the road.",
    ),
    (
        "To [die] is to stop living. To [dye] is to change the colour of something.",
        "Plants [die] without water.",
        "I want to [dye] my hair.",
    ),
    (
        "A [draft] can be an early version of a text. In British English a [draught] can be a current of air.",
        "Send me the first [draft].",
        "A cold [draught] came through the gap.",
    ),
    (
        "[Earn] means to receive in return for work. An [urn] is a container.",
        "How much do you [earn]?",
        "The ashes were in an [urn].",
    ),
    (
        "[Especially] singles something out. [Specially] often means for a particular purpose.",
        "I love fruit, [especially] peaches.",
        "The ramp was built [specially] for her.",
    ),
    (
        "[Find] means to discover. A [fine] can be money paid as a penalty.",
        "Can you [find] my keys?",
        "He paid a parking [fine].",
    ),
    (
        "[Flew] is the past of fly. [Flu] is an illness.",
        "The birds [flew] south.",
        "I stayed home with the [flu].",
    ),
    (
        "[For] can indicate purpose. [Four] is the number after three.",
        "This bag is [for] books.",
        "I borrowed [four] books.",
    ),
    (
        "[Forty] is the number after thirty-nine. [Fourth] marks position after third.",
        "The bus seats [forty] people.",
        "We live on the [fourth] floor.",
    ),
    (
        "[Foul] can mean unpleasant or unfair. A [fowl] is a bird, often a chicken.",
        "A [foul] smell filled the room.",
        "The farmer keeps domestic [fowl].",
    ),
    (
        "[Hair] grows on the body. A [hare] is an animal similar to a rabbit.",
        "She brushed her [hair].",
        "A [hare] raced across the field.",
    ),
    (
        "To [heal] is to recover from injury. A [heel] is the back part of a foot.",
        "The cut will [heal] soon.",
        "My shoe rubs my [heel].",
    ),
    (
        "[Higher] means further up. To [hire] someone is to employ them.",
        "Move the shelf a little [higher].",
        "We need to [hire] a driver.",
    ),
    (
        "[Idle] means inactive. An [idol] can be someone greatly admired.",
        "The machines stood [idle].",
        "I met my childhood [idol].",
    ),
    (
        "[Know] means to be aware of something. [No] can give a negative answer.",
        "Do you [know] the way?",
        "She said [no].",
    ),
    (
        "A [knight] is a person given a title of honour. [Night] is the dark part of the day.",
        "The king made him a [knight].",
        "We travelled at [night].",
    ),
    (
        "A [knot] is made by tying something. [Not] makes a statement negative.",
        "Tie a tight [knot].",
        "The rope is [not] long enough.",
    ),
    (
        "[Mail] can mean letters and parcels. [Male] describes sex.",
        "Has the [mail] arrived?",
        "The [male] bird has bright feathers.",
    ),
    (
        "A [main] road is a major one. A [mane] is long hair on an animal’s neck.",
        "Take the [main] road.",
        "The horse shook its [mane].",
    ),
    (
        "[Meat] is animal flesh used as food. To [meet] is to come together.",
        "They eat no [meat].",
        "Let’s [meet] at noon.",
    ),
    (
        "A [minute] is sixty seconds. [Minuet] names a dance.",
        "Wait a [minute].",
        "The orchestra played a [minuet].",
    ),
    (
        "[Morning] is the early part of the day. [Mourning] is grief after a death.",
        "We left early in the [morning].",
        "The family is in [mourning].",
    ),
    (
        "[One] is a number. [Won] is the past of win.",
        "Only [one] ticket remained.",
        "Our team [won] the match.",
    ),
    (
        "A [pail] is a bucket. [Pale] means light in colour.",
        "Fill the [pail] with water.",
        "The walls are [pale] blue.",
    ),
    (
        "A [pair] is a set of two. A [pear] is a fruit.",
        "I bought a [pair] of gloves.",
        "She sliced a ripe [pear].",
    ),
    (
        "A [pane] is a sheet of glass. [Pain] is a feeling of hurt.",
        "We replaced the broken [pane].",
        "He felt a sharp [pain].",
    ),
    (
        "To [pause] is to stop briefly. [Paws] are the feet of animals such as dogs.",
        "Please [pause] the film.",
        "The dog has muddy [paws].",
    ),
    (
        "A [peer] can be an equal. A [pier] extends from land over water.",
        "Ask a [peer] for feedback.",
        "We walked along the [pier].",
    ),
    (
        "A [profit] is a financial gain. A [prophet] delivers a religious message or prediction.",
        "The shop made a [profit].",
        "The [prophet] warned of a flood.",
    ),
    (
        "[Right] can mean correct. To [write] is to put words on a page or screen.",
        "That answer is [right].",
        "Please [write] your name.",
    ),
    (
        "A [road] is a route for travel. [Rode] is the past of ride.",
        "The [road] was closed.",
        "We [rode] our bikes home.",
    ),
    (
        "A [sail] catches the wind. A [sale] can be an event with reduced prices.",
        "They raised the [sail].",
        "I bought it in the [sale].",
    ),
    (
        "[Sea] means a large body of salt water. [See] means to perceive with the eyes.",
        "The [sea] was calm.",
        "I can [see] the coast.",
    ),
    (
        "A [sign] can give information. A [sine] is a mathematical function.",
        "Read the [sign].",
        "Calculate the [sine] of the angle.",
    ),
    (
        "[Soar] means to rise high. [Sore] means painful.",
        "Eagles [soar] above the cliffs.",
        "My feet are [sore].",
    ),
    (
        "[Some] refers to an unspecified amount. A [sum] can be the result of addition.",
        "We need [some] help.",
        "Find the [sum] of these numbers.",
    ),
    (
        "A [stair] is a step. To [stare] is to look steadily.",
        "The bottom [stair] creaks.",
        "It’s rude to [stare].",
    ),
    (
        "A [tail] is a body part. A [tale] is a story.",
        "The dog wagged its [tail].",
        "He told a funny [tale].",
    ),
    (
        "A [tide] is a regular rise or fall in sea level. [Tied] can mean fastened.",
        "The [tide] is coming in.",
        "He [tied] his shoes.",
    ),
    (
        "A [toe] is part of a foot. To [tow] is to pull a vehicle along.",
        "I stubbed my [toe].",
        "They had to [tow] the car.",
    ),
    (
        "A [vain] person admires their own appearance too much. A [vein] carries blood towards the heart.",
        "He is [vain] about his hair.",
        "The nurse found a [vein].",
    ),
    (
        "To [wait] is to stay until something happens. [Weight] tells how heavy something is.",
        "Please [wait] outside.",
        "Check the [weight] of the parcel.",
    ),
    (
        "A [waist] is the middle of the body. To [waste] is to use carelessly.",
        "The belt fits my [waist].",
        "Don’t [waste] water.",
    ),
    (
        "To [wear] clothing is to have it on. [Where] asks about location.",
        "I [wear] glasses.",
        "[Where] are my glasses?",
    ),
    (
        "[Weak] means lacking strength. A [week] lasts seven days.",
        "The signal is [weak].",
        "I’ll return next [week].",
    ),
    (
        "[Which] asks about a choice. A [witch] is someone said to practise magic.",
        "[Which] bus goes downtown?",
        "The story features a [witch].",
    ),
    (
        "[Wood] comes from trees. [Would] can express a hypothetical result.",
        "The table is made of [wood].",
        "I [would] go if I could.",
    ),
    (
        "[Whose] asks about possession. [Who’s] means who is or who has.",
        "[Whose] coat is this?",
        "[Who’s] at the door?",
    ),
]


def normalized(value):
    if not isinstance(value, str):
        return ""
    value = (
        value.strip().strip('“”"‘’.,!?():;').translate(str.maketrans("‐‑–—", "----"))
    )
    value = (
        unicodedata.normalize("NFC", " ".join(value.split()))
        .replace("’", "'")
        .casefold()
    )
    return value if len(value) <= 80 and WORD.fullmatch(value) else ""


def _usage_index():
    index = {}
    for note, first, second in CONFUSED:
        terms = tuple(normalized(w) for w in re.findall(r"\[([^]]+)\]", note))
        for term in terms:
            index[term] = terms, note, first, second
    return index


_USAGE_INDEX = _usage_index()


def usage_note(source):
    if source not in _USAGE_INDEX:
        return {}
    terms, note, first, second = _USAGE_INDEX[source]
    return {
        "word": terms[1 - terms.index(source)],
        "terms": list(terms),
        "note": note,
        "examples": [first, second],
    }


def short(value, size=480):
    return " ".join(value.split())[:size] if isinstance(value, str) else ""


def related(items):
    return list(
        dict.fromkeys(
            short(item.get("word"), 80) for item in items if short(item.get("word"), 80)
        )
    )[:12]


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


def prefix(db, key, limit=8):
    return [
        row[0]
        for row in db.execute(
            "SELECT entries.key FROM entries LEFT JOIN usage_hints USING(key) "
            "WHERE entries.key >= ? AND entries.key < ? GROUP BY entries.key "
            "ORDER BY (entries.key = ?) DESC, usage_hints.key IS NULL, length(entries.key), entries.key LIMIT ?",
            (key, key + chr(0x10FFFF), key, limit),
        )
    ]


def suggestions(db, words):
    labels = {}
    for word in words:
        if " " in word:
            labels[word] = [g["pos"] for g in lookup(db, word).get("groups", [])[:3]]
        else:
            entries = decoded_entries(entry_rows(db, word))
            labels[word] = list(dict.fromkeys(e["pos"] for e in entries))[:3]
    labels = {word: parts for word, parts in labels.items() if parts}
    return {"suggestions": list(labels), "parts": labels}


def entry_rows(db, key):
    rows = db.execute(
        "SELECT word, entry FROM entries WHERE key = ? ORDER BY (word = ?) DESC, rowid",
        (key, key),
    ).fetchall()
    exact = [row for row in rows if row[0] == key]
    return exact or rows


def decoded_entries(rows):
    entries = []
    for word, payload in rows:
        entry = json.loads(codec.unpack(payload))
        # Some source rows contain only a full stop after markup removal.
        # Filter before choosing a primary sense or constructing a POS group.
        entry["senses"] = [s for s in entry["senses"] if s["definition"].strip().rstrip(".")]
        if entry["senses"]:
            entry["spelling"] = word
            entries.append(entry)
    return entries


def spelling_redirect(sense, spelling):
    return bool(
        re.search(
            r"\b(?:spelling|alternative form) of " + re.escape(spelling) + r"\b",
            sense["definition"],
            re.IGNORECASE,
        )
    )


# A spelling pattern can suggest a lookup, never prove equivalence.
SUFFIX_PAIR = re.compile(r"i([sz])(e[drs]?|ing|ations?|able|ers?|ability|ational(?:ly)?|ingly)$")
FIXED_PARTNERS = {word: (partner, label)
                  for uk, us in REGIONAL.items()
                  for word, partner, label in ((uk, us, "US"), (us, uk, "UK"))}


def spelling_candidate(word):
    match = SUFFIX_PAIR.search(word)
    if not match or match.start() < 2 or not word.isalpha():
        return "", ""
    replacement, region = ("z", "US") if match[1] == "s" else ("s", "UK")
    return word[:match.start(1)] + replacement + match[2], region


def linked_parts(entries, other, partner):
    """Only inherit from a direct spelling reference to a substantive entry."""
    usable = {entry["pos"] for entry in other
              if any(not sense.get("inflection") and "alt-of" not in sense["tags"]
                     and not re.search(r"\b(spelling|form) of\b", sense["definition"], re.I)
                     for sense in entry["senses"])}
    allowed = set()
    for entry in entries:
        pos = entry["pos"]
        if pos not in {"noun", "adj", "verb", "adv"} or pos not in usable:
            continue
        for sense in entry["senses"]:
            text = sense["definition"].casefold().rstrip(".")
            if not text.endswith(" of " + partner):
                continue
            if not spelling_redirect(sense, partner):
                continue
            if re.search(r"\b(?:nonstandard|obsolete|dated|archaic|rare|misspelling|dialectal)\b", text):
                continue
            # An unqualified -ize pointer to -ise need not be a US spelling.
            if spelling_candidate(partner)[1] == "US":
                if not re.search(r"\b(?:american|us)\b", text):
                    continue
            if (text.startswith(("alternative spelling of ", "alternative form of "))
                    or re.search(r"\b(?:uk|british|american|us)\b", text)):
                # A spelling example cannot identify which homonym it illustrates.
                if sense["examples"] and sum(len(e["senses"]) for e in other if e["pos"] == pos) != 1:
                    continue
                allowed.add(pos)
    return allowed


def spelling_pair(db, source, entries):
    fixed = FIXED_PARTNERS.get(source)
    partner, region = fixed or spelling_candidate(source)
    if not partner:
        return "", "", []
    other = decoded_entries(entry_rows(db, partner))
    if fixed:
        return partner, region, other
    parts = linked_parts(entries, other, partner) | linked_parts(other, entries, source)
    # Distinct etymologies can share spelling and part of speech but differ
    # in pronunciation and meaning (e.g. unionize and un-ionize).
    parts = {p for p in parts if all(sum(e["pos"] == p for e in rows) == 1
                                     for rows in (entries, other))}
    if not parts:
        return "", "", []
    return partner, region, [entry for entry in other if entry["pos"] in parts]


def qualified_readings(senses, alternatives, partner):
    """A pointer with a gloss should not import unrelated homographs."""
    selected = []
    for sense, _ in senses:
        if not spelling_redirect(sense, partner):
            continue
        tail = re.split(r"\b" + re.escape(partner) + r"\b", sense["definition"], flags=re.I)[-1]
        if tail.strip() in {"", "."}:
            return alternatives
        terms = keywords(tail, partner)
        scores = [len(terms & keywords(other["definition"], partner)) for other, _ in alternatives]
        best = max(scores, default=0)
        if not best or scores.count(best) != 1:
            return []
        pair = alternatives[scores.index(best)]
        if pair not in selected:
            selected.append(pair)
    return selected


def counterpart_entry(entry, sense, entries):
    same_pos = [other for other in entries if other["pos"] == entry["pos"]]
    if not same_pos:
        return None

    definition = sense["definition"]
    gloss = re.sub(r"[^\w ]", "", definition.casefold())
    for other in same_pos:
        for value in other["senses"]:
            candidate = value["definition"]
            if candidate == definition:
                return other
            if normalized(entry["spelling"]) in {"check", "cheque"} and (
                "bank to pay money" in definition and "bank to pay money" in candidate
            ):
                return other
            clean = re.sub(r"[^\w ]", "", candidate.casefold())
            if (
                min(len(gloss), len(clean)) >= 32
                and difflib.SequenceMatcher(None, gloss, clean).ratio() >= 0.93
            ):
                return other

    if spelling_redirect(sense, same_pos[0]["spelling"]):
        if len(same_pos) == 1:
            return same_pos[0]
        documented = [
            other for other in same_pos if other["sounds"] or other["recordings"]
        ]
        if len(documented) == 1:
            return documented[0]

    incoming = [
        other
        for other in same_pos
        if any(spelling_redirect(value, entry["spelling"]) for value in other["senses"])
    ]
    if len(incoming) == 1:
        other = incoming[0]
        if (
            entry["sounds"]
            or entry["recordings"]
            or not (other["sounds"] or other["recordings"])
        ):
            return other
    if (
        len(same_pos) == 1
        and entry["etymology"]
        and entry["etymology"] == same_pos[0]["etymology"]
    ):
        return same_pos[0]
    return None


def regional_variants(raw):
    """Keep minor vowel variants together. Avoid mixing stress shifts or consonant changes."""
    variants = list(dict.fromkeys(raw.split(", ")))
    if not all(re.fullmatch(r"/[^/,]+/", v) for v in variants):
        return []
    skeletons = {re.sub("[aeiouæɑɒəɛɪɔʊʌɜɝɚːˌ]", "", v) for v in variants}
    return variants if len(skeletons) == 1 else []


def attested_ipa(raw, sounds):
    """Resolve an ambiguous supplement only by agreement with this reading."""
    known = {ipa.replace(".", "").replace("͡", "") for ipa in sounds.values()}
    matches = {ipa for ipa in raw.split(", ") if re.fullmatch(r"/[^/,]+/", ipa)
               and ipa.replace(".", "").replace("͡", "") in known}
    return matches.pop() if len(matches) == 1 else ""


def offence_stress(gloss, row):
    # Cambridge's offence pronunciation page distinguishes scoring from
    # wrongdoing. The generic recording is not labelled for the sports senses.
    if gloss.startswith(("A strategy and tactics employed when in position to score",
                         "The portion of a team dedicated to scoring")):
        row.update(ipa="/ˈɒfɛns/" if row["region"] == "UK" else "/ˈɑːfɛns/",
                   recording="", ipaSource="reviewed")
    elif not row["ipa"] and gloss.startswith(("A crime or sin.", "An affront, injury",
                                              "The state of being offended")):
        row.update(ipa="/əˈfɛns/", ipaSource="reviewed")


def pronunciation_rows(entry, counterpart, variant_region):
    regions = []
    for region in ("UK", "US"):
        if counterpart and region == variant_region:
            spelling = counterpart["spelling"]
            sources = (counterpart, entry)
        else:
            spelling = entry["spelling"]
            sources = (entry, counterpart) if counterpart else (entry,)
        # A recording and its transcription must come from the same lexical entry.
        # When borrowing from a linked spelling, only use dialect-labeled data.
        choices = []
        for source in sources:
            sounds = source["sounds"]
            ipa = sounds.get(region, "")
            same_spelling = source["spelling"] == spelling
            if same_spelling and not ipa and not (sounds.get("UK") or sounds.get("US")):
                ipa = sounds.get("", "")
            recording = source.get("recordings", {}).get(region, "")
            choices.append((ipa, recording))
        ipa, recording = max(
            choices, key=lambda choice: (bool(choice[1]), bool(choice[0]))
        )
        regions.append(
            {"region": region, "spelling": spelling, "ipa": ipa, "recording": recording}
        )
    return regions


def form_regions(db, form, lemma, groups):
    """Keep pronunciation of the inflection separate from that of its lemma."""
    entries = decoded_entries(entry_rows(db, form))
    extra = dict(db.execute("select region,ipa from ipa where word=?", (form,)))
    ambiguous = len({tuple(sorted(e["sounds"].items())) for e in entries if e["sounds"]}) > 1
    for group in groups:
        if not group["senses"]:
            continue
        sources = [entry for entry in entries if entry["pos"] == group["pos"]
                   and lemma in entry.get("commonLemmas", ())]
        if len(sources) != 1:
            continue
        source = sources[0]
        regions = pronunciation_rows(source, None, "")
        for row in regions:
            if row["ipa"]:
                row["ipaSource"] = source.get("provider") or "wiktionary"
            elif not ambiguous and (variants := regional_variants(extra.get(row["region"], ""))):
                row.update(ipa=variants[0], ipaSource="ipa-dict")
                if len(variants) > 1:
                    row["ipaAlternatives"] = variants[1:]
        group["formRegions"] = regions


# Only use external examples with a matched meaning. A shared headword alone
# is insufficient (e.g. a financial bank versus the side of a river).
STOP = {
    "with",
    "from",
    "when",
    "that",
    "into",
    "used",
    "this",
    "which",
    "someone",
    "something",
    "person",
    "people",
    "being",
    "what",
    "having",
    "about",
    "other",
    "your",
    "some",
    "especially",
    "such",
    "have",
    "they",
    "their",
    "than",
    "where",
    "thing",
    "very",
    "also",
    "often",
    "usually",
    "another",
    "more",
    "like",
}


def keywords(text, word):
    return (
        set(re.findall(r"[a-z]{4,}", text.casefold()))
        - STOP
        - {word, word + "s", word + "ed", word + "ing"}
    )


# Short readings for a few ambiguous entries, guarded by the source gloss.
# Each tuple identifies the corresponding first Simple English sense as well.
READINGS = {
    ("affection", "noun"): (
        "A feeling of love or strong attachment",
        "A feeling of fondness or love.",
    ),
    ("decision", "noun"): (
        "A choice or judgement",
        "A choice made after thinking about the possibilities.",
    ),
    ("effect", "noun"): ("The result or outcome", ""),
    ("actually", "adv"): ("In act or in fact", "In fact or in reality."),
    ("borrow", "verb"): (
        "To receive (something) from somebody temporarily",
        "To take and use something with the intention of returning it.",
    ),
    ("subtle", "adj"): (
        "Of an action or movement",
        "So slight or delicate that it is hard to notice.",
    ),
    ("in spite of", "phrase"): (
        "If x happens in spite of y",
        "Despite something that might have prevented it.",
    ),
    ("kick the bucket", "verb"): ("Pass from physical life", "To die (informal)."),
    ("fair", "adj"): ("Just.", "Treating people equally and without favouritism."),
    ("right", "adj"): (
        "Complying with justice",
        "Correct or in accordance with the facts.",
    ),
    ("charge", "verb"): (
        "To require payment",
        "To ask someone to pay a particular price.",
    ),
    ("run", "verb"): (
        "To move forward quickly upon two feet",
        "To move quickly on foot, with both feet briefly off the ground between steps.",
    ),
    ("bank", "noun"): (
        "An institution where",
        "An institution where people keep and borrow money.",
    ),
    ("light", "noun"): (
        "Electromagnetic radiation in the wavelength range visible",
        "The form of energy that makes things visible.",
    ),
    ("lead", "verb"): (
        "To guide or conduct in",
        "To guide someone or show them the way.",
    ),
    ("ephemeral", "adj"): ("Lasting for a short period", ""),
    ("anxious", "adj"): ("Nervous and worried", ""),
    ("nice", "adj"): ("Pleasant, satisfactory", ""),
    ("serendipity", "noun"): (
        "The phenomenon of making an unplanned",
        "The chance discovery of something valuable or pleasant.",
    ),
}

# Exact WordNet sense guards for meanings whose glosses use different vocabulary.
WN_READINGS = {
    ("bank", "noun"): "a financial institution that accepts deposits",
    ("charge", "verb"): "set or ask for a certain price",
    ("borrow", "verb"): "get temporarily",
}


def supplement(db, word):
    if db.execute("PRAGMA user_version").fetchone()[0] not in (2, 3):
        return [], [], None, []
    row = db.execute("SELECT data FROM supplements WHERE key=?", (word,)).fetchone()
    combos = db.execute(
        "SELECT words FROM combinations WHERE key=?", (word,)
    ).fetchone()
    items, corpus, note = json.loads(zlib.decompress(row[0])) if row else ([], [], None)
    return items, corpus, note, json.loads(combos[0]) if combos else []


def rank_senses(word, pos, senses, items, corpus, single):
    start, summary = READINGS.get((word, pos), (None, None))
    candidates = [
        (src, g, ex, syn, fam, keywords(g, word))
        for src, p, g, ex, syn, fam in items
        if p == pos
    ]
    simple = next((g for src, g, *_ in candidates if src == "simple"), None)

    aligned = align(senses, candidates, keywords, word)
    for index, (sense, entry) in enumerate(senses):
        text = sense["definition"]
        reviewed = bool(start and text.startswith(start))
        if reviewed and summary:
            sense["summary"] = summary
        extra = []
        sense["exampleSources"] = {}
        sense.setdefault("source", entry["provider"])
        terms = keywords(text, word)
        priority = 0
        for j, (src, gloss, examples, synonyms, family, tokens) in enumerate(candidates):
            supported = aligned.get(j) == index
            overlap = len(tokens & terms)
            same = text.lower().rstrip(".") == gloss.lower().rstrip(".")
            linked = bool(set(synonyms).intersection(sense["synonyms"]))
            strong = (
                same
                or (overlap >= 2 and overlap * 2 >= max(len(terms), len(tokens)))
                or (linked and overlap >= 1)
            )
            matched = reviewed and (
                (src == "simple" and gloss == simple)
                or (
                    src == "wn"
                    and (word, pos) in WN_READINGS
                    and gloss.startswith(WN_READINGS[word, pos])
                )
            )
            if supported:
                if (src == "simple" and gloss == simple and not sense.get("inflection")
                        and not senses[0][0].get("examples") and index < 6
                        and not LOW_PRIORITY.intersection(sense["tags"])):
                    priority = 2
                if src == "wn":
                    sense["peers"] = synonyms
                    sense["derivatives"] = family
                if (src == "simple" and len(gloss) <= 160 and gloss.endswith(".")
                        and not re.search(r"[<>\[\]{}]|\b[xy]\b", gloss)):
                    sense.setdefault("learnerDefinition", gloss)
            if not (supported or strong or matched):
                continue
            if (
                src == "simple"
                and gloss == simple
                and strong
                and index < 6
                and not text.startswith(("Of ", "In ", "For ", "Used ", "Clipping "))
                and not set(sense["tags"])
                - {"transitive", "intransitive", "countable", "uncountable"}
                and (same or linked)
                and not senses[0][0].get("examples")
            ):
                priority = max(priority, 1)
            for line in examples:
                if not re.search(
                    r"(?<!\w)" + re.escape(word) + r"(?:s|ed|ing|d|es)?(?!\w)",
                    line.casefold(),
                ):
                    continue
                if (
                    len(line) > 145
                    or "—" in line
                    or line.startswith(("Mayfly are ", "A person sees two roads."))
                ):
                    continue
                if src == "wn":
                    if not matched and (
                        len(line.split()) < 5
                        or not re.search(
                            r"\b(is|are|was|were|had|he|she|it|they|we|you)\b",
                            line,
                            re.IGNORECASE,
                        )
                    ):
                        continue
                    line = (
                        line[0].upper() + line[1:].rstrip(".") + "."
                        if not line.endswith(("!", "?", "."))
                        else line
                    )
                extra.append(line)
                sense["exampleSources"].setdefault(line, src)
            if (
                not sense.get("summary")
                and overlap >= 3
                and len(text) > 115
                and 24 <= len(gloss) < min(110, len(text) * 0.72)
                and not re.search(r"\b[xy]\b|[\[\]{}]", gloss)
                and not gloss.startswith("(")
            ):
                sense["summary"] = gloss[0].upper() + gloss[1:].rstrip(".") + "."
        if reviewed and word == "decision":
            extra.extend(
                x
                for x in corpus
                if any(
                    t in x
                    for t in ("best decision", "decision to be made", "Tom's decision")
                )
            )
        if reviewed and word in ("serendipity", "affection", "borrow"):
            extra.extend(corpus[:2])
        if (
            single
            and not sense.get("inflection")
            and not LOW_PRIORITY.intersection(sense["tags"])
        ):
            extra.extend(corpus[:3])
        for (term, fragment), lines in EVIDENCE_EXAMPLES.items():
            if word != term:
                continue
            fragments = (fragment,) if isinstance(fragment, str) else fragment
            if any(part in text for part in fragments):
                extra.extend(lines)
                sense["exampleSources"].update(dict.fromkeys(lines, "editorial"))
        for line in extra:
            if line not in sense["examples"]:
                sense["exampleSources"].setdefault(line, "tatoeba")
        sense["examples"].extend(extra)
        normalize_examples(sense, word)
        normalize_relations(sense)
        sense["_priority"] = (
            bool(sense.get("inflection")),
            bool(LOW_PRIORITY.intersection(sense["tags"])),
            not reviewed,
            -priority,
        )


def group_expression(groups):
    """Combine overlapping expression labels and identical glosses across sources."""
    main = next(
        (p for p in ("idiom", "phrasal", "phrase", "collocation") if p in groups), None
    )
    if not main:
        return
    merged = []
    seen = {}
    for pos in (main, *list(groups)):
        if pos not in groups or pos not in {
            main,
            "phrase",
            "collocation",
            "verb",
            "adj",
            "adv",
            "noun",
        }:
            continue
        if main == "phrasal" and pos in {"noun", "adj", "adv"}:
            continue
        for sense, entry in groups.pop(pos):
            gloss = sense["definition"].casefold().removeprefix("to ").rstrip(".")
            if gloss in seen:
                previous = seen[gloss]
                for field in ("examples", "synonyms", "antonyms", "tags"):
                    previous[field] = list(
                        dict.fromkeys(previous[field] + sense[field])
                    )
            else:
                seen[gloss] = sense
                merged.append((sense, entry))
    groups[main] = merged


def sentence_form(db, word, text):
    """Anchor local evidence at a single attested occurrence of the headword."""
    if not text or not word.isalpha():
        return text
    matches = list(re.finditer(r"\b[^\W\d_]+\b", text))
    terms = {m[0].casefold() for m in matches}
    if word in terms or not 3 <= len(matches) <= 100:
        return text
    slots = ",".join("?" for _ in terms)
    args = (word, *terms)
    forms = {form for form, in db.execute(
        f"select form from forms where lemma=? and form in ({slots}) "
        f"union select form from exceptions where lemma=? and form in ({slots})", args + args)}
    hits = [m for m in matches if m[0].casefold() in forms]
    if len(hits) != 1:
        return text
    hit = hits[0]
    return text[:hit.start()] + word + text[hit.end():]


def select_supplement(groups, supplements, context, source):
    # Reverse search can return a Wordnet or Simple English gloss. A verified
    # match supplies the part of speech even if the primary wording differs.
    matches = [row for row in supplements if row[2] == context and row[1] in groups]
    selected_pos = matches[0][1] if len({row[1] for row in matches}) == 1 else None
    if selected_pos:
        pairs = groups[selected_pos]
        if pairs[0][0]["definition"] != context:
            candidates = [(src, text, ex, peers, family, keywords(text, source))
                          for src, _, text, ex, peers, family in matches]
            links = set(align(pairs, candidates, keywords, source).values())
            if len(links) == 1:
                pairs.insert(0, pairs.pop(links.pop()))
    return selected_pos


def paired_sentence(source, partner, context):
    """Rewrite only a single whole headword in an otherwise unchanged sentence."""
    if not partner or not source.isalpha() or not partner.isalpha():
        return ""
    if re.search(r"\b" + re.escape(partner) + r"\b", context, re.I):
        return ""
    text, count = re.subn(r"\b" + re.escape(source) + r"\b", partner, context, flags=re.I)
    return text if count == 1 else ""


def share_scores(pos, pairs, other):
    """Average sentence evidence only across identical lists of meanings."""
    if not other or other["pos"] != pos or len(pairs) != len(other["senses"]):
        return
    scores = {s["definition"]: s["contextScore"] for s in other["senses"]}
    if scores.keys() != {s["definition"] for s, _ in pairs}:
        return
    for sense, _ in pairs:
        total = sense["contextScore"] + scores[sense["definition"]]
        sense["contextScore"] = round(total / 2, 4)
    pairs.sort(key=lambda pair: -pair[0]["contextScore"])


def gap_priority(pos, sense):
    if "separable" in sense["tags"]:
        return 0
    if pos in ("verb", "phrasal") and {"transitive", "ambitransitive"}.intersection(sense["tags"]):
        return 1
    return 2


def phrase_target(db, phrase, text):
    """Mark one particle verb, preserving the original verb tense."""
    head, _, tail = phrase.partition(" ")
    particle, _, prep = tail.partition(" ")
    if (particle not in PARTICLES or (prep and prep not in TAIL_PREPOSITIONS)
            or not head.isalpha() or contextual.RESERVED.search(text)):
        return "", False
    words = list(contextual.TARGET.finditer(text))
    if not 5 <= len(words) <= 100:
        return "", False
    forms = {head} | inflections_in(db, head, [token[0].casefold() for token in words])
    hits = []
    parts = [w[0].casefold() for w in words]
    for i, token in enumerate(words):
        if not i or parts[i] != particle:
            continue
        last = i
        if prep:
            last += 1
            if last < len(parts) and intervening_adverb(db, parts[last]):
                last += 1
            if last >= len(parts) or parts[last] != prep:
                continue
            if any(not re.fullmatch(r"[ \t]+", text[words[k].end():words[k + 1].start()])
                   for k in range(i, last)):
                continue
        # Match the same object spans as expression lookup. Preserve the
        # inflected verb and object in the text passed to the offline model.
        for j in range(i - 1, max(-1, i - 6), -1):
            if not re.fullmatch(r"[ \t]+", text[words[j].end():words[j + 1].start()]):
                break
            verb = words[j][0].casefold()
            if verb not in forms:
                continue
            if literal_use(head, parts[j + 1:j + 7]):
                continue
            gap = parts[j + 1:i]
            if prep and len(gap) == 1 and intervening_adverb(db, gap[0]):
                gap = []
            if gap:
                rest = text[token.end():].lstrip(" \t")
                following = re.search(r"[a-z]+(?:['-][a-z]+)*|[.!?;:,\n]", rest.casefold())
                token_after = following[0] if following else ""
                if tail in PREPOSITIONS and token_after in DETERMINERS:
                    continue
                boundary = particle_boundary(token_after, *parts[i + 2:i + 3])
                named = named_object(db, [m[0] for m in words[j + 1:i]], tail, boundary)
                if not (named or object_gap(db, gap)) or not allows_gap(
                        db, phrase, gap, boundary=boundary, named=named):
                    continue
            hits.append((words[j].start(), words[last].end(), bool(gap)))
    if len(hits) != 1:
        return "", False
    start, end, gap = hits[0]
    return text[:start] + "*" + text[start:end] + "*" + text[end:], gap


def reconsider_older_phrase(model, line, pairs, eligible):
    """Require a decisive comparison before replacing an older phrase reading."""
    first = pairs[0]
    if (not eligible or first[0].get("inflection") or register.EARLY.search(line)
            or not contextual.OLDER_USAGE.intersection(first[0]["tags"])):
        return
    # Keep the original scores on abstention, including a short or invalid reply.
    trial = [(dict(sense), entry) for sense, entry in [first, *eligible]]
    if not contextual.refine_line(model, trial, line):
        return
    winner, runner = trial[0][0], trial[1][0]
    if winner["id"] == first[0]["id"] or winner["contextScore"] - runner["contextScore"] < 12:
        return
    promoted = next(pair for pair in eligible if pair[0]["id"] == winner["id"])
    promoted[0]["contextScore"] = winner["contextScore"]
    pairs.remove(promoted)
    pairs.insert(0, promoted)


def phrase_example(pairs, text):
    """Recover an example's own reading when followed from a dictionary page."""
    # Lemma omits final sentence punctuation from double-click context.
    def clean(line):
        return " ".join(line.split()).rstrip(".!?")

    target = clean(text)
    matches = [pair for pair in pairs if any(clean(line) == target for line in pair[0].get("examples", ()))]
    if len(matches) == 1 and not matches[0][0].get("inflection"):
        return matches[0]
    return None


def rank_phrase(db, model, phrase, text, ordered):
    """Only compare eligible readings within the current verb group."""
    pos, pairs = ordered[0]
    if pos not in ("verb", "phrasal") or len(pairs) < 2:
        return
    line, gap = phrase_target(db, phrase, text)
    if not line:
        return
    if match := phrase_example(pairs, text):
        pairs.remove(match)
        pairs.insert(0, match)
        return
    eligible = [(s, entry) for s, entry in pairs
                if (not gap or gap_priority(pos, s) <= 1)
                and not s.get("inflection") and not LOW_PRIORITY.intersection(s["tags"])]
    if not eligible:
        return
    if not gap and eligible[0][0] is not pairs[0][0]:
        reconsider_older_phrase(model, line, pairs, eligible)
        return
    if contextual.refine_line(model, eligible, line):
        selected = {s["id"] for s, _ in eligible}
        pairs[:] = eligible + [pair for pair in pairs if pair[0]["id"] not in selected]


# Domain labels are evidence only when the source explicitly supplies them.
SPECIALIZED = LOW_PRIORITY | {
    "dialectal", "regional", "medicine", "anatomy", "biology", "computing",
    "law", "mathematics", "physics", "chemistry", "linguistics", "botany",
}
GRAMMATICAL = {"transitive", "intransitive", "ambitransitive", "countable",
               "uncountable", "not-comparable", "comparable"}


def modern_reading(word, pairs):
    """Find a supported replacement within the leading part of speech."""
    first = pairs[0][0]
    if len(pairs) < 2 or first.get("inflection"):
        return None
    marked = SPECIALIZED.intersection(first["tags"])
    # A short cognate gloss may still name the normal meaning. Require
    # stronger evidence and protect reviewed explanations in that case.
    if not marked and (first["examples"] or first["id"] in explanations.PARAPHRASES
                       or not explanations.circular(word, first["definition"])):
        return None
    for index, (sense, _) in enumerate(pairs[1:], 1):
        if not marked and index > 1:
            break
        gloss = sense["definition"]
        if (sense.get("inflection") or set(sense["tags"]) - GRAMMATICAL
                or explanations.circular(word, gloss)
                or gloss.lower().startswith(("alternative ", "synonym of ", "abbreviation of ", "plural of "))):
            continue
        if re.search(r"\b(?:dated|offensive|obsolete|archaic|derogatory|slur)\b", gloss, re.I):
            continue
        examples = sum(
            not any(example_quality(line, sense["exampleSources"], display=True)[:2])
            and bool(re.search(r"\b" + re.escape(word) + r"\b", line, re.I))
            for line in sense["examples"]
        )
        if examples >= (1 if marked else 3) or sense.get("wordnetCount", 0) >= (1 if marked else 5):
            return index
    return None


def lookup(db, key, allow_correction=True, context="", exact=False, model=None,
           grammar_weights=None, *, compare_spelling=True, sense_model=None, requested_pos=None,
           syntax_model=None, spelling_hint="", follow_case=True, separated=False, span=None, cluster_ids=None,
           on_preview=None):
    query = key
    key, strategy = (key, "exact") if exact else resolve(db, key, original=spelling_hint)
    language = capitalization.language_rows(db, key, spelling_hint, context, requested_pos) if key == query else None
    rows = language[0] if language else entry_rows(db, key)
    source = key
    preferred_pos = ""
    original = decoded_entries(rows)
    alias = case_alias.resolve(db, key, original) if follow_case and not language and key == query else None
    if alias:
        rows, original, alias_pos = alias
        if not context:
            language = capitalization.language_rows(db, key, rows[0][0], "", requested_pos)
    if (
        not exact
        and " " in source
        and len(original) == 1
        and len(original[0]["senses"]) == 1
    ):
        target = re.fullmatch(
            r"(?:the )?(?:simple past|past tense|past participle|present participle|plural) of ([a-z '-]+)[.]?",
            original[0]["senses"][0]["definition"],
            re.IGNORECASE,
        )
        if target and (lemma := normalized(target[1])) and entry_rows(db, lemma):
            source = lemma
            rows = entry_rows(db, lemma)
    modern_definition = any(
        not sense.get("inflection") and not LOW_PRIORITY.intersection(sense["tags"])
        for entry in original
        for sense in entry["senses"]
    )
    # For high-frequency forms, prefer the ordinary reading over slang or abbreviations.
    irregular = {
        "mice": "mouse",
        "teeth": "tooth",
        "drank": "drink",
        "ate": "eat",
        "ran": "run",
        "sat": "sit",
        "women": "woman",
        "men": "man",
        "feet": "foot",
        "dogs": "dog",
        "bought": "buy",
        "geese": "goose",
    }
    # Agreement between the local usage hint and WordNet is stronger than
    # a secondary modern reading in a different part of speech.
    if original and modern_definition:
        hint = db.execute("select pos from usage_hints where key=?", (key,)).fetchone()
        if hint and not any(
            e["pos"] == hint[0]
            and any(
                not sense.get("inflection")
                and not LOW_PRIORITY.intersection(sense["tags"])
                for sense in e["senses"]
            )
            for e in original
        ):
            roots = [
                row[0]
                for row in db.execute(
                    "select lemma from exceptions where form=? and pos=?",
                    (key, hint[0]),
                )
            ]
            if len(roots) == 1:
                irregular.setdefault(key, roots[0])
    if context and re.search(
        r"\b(?:we|i|she|he|they|you) saw\b", context, re.IGNORECASE
    ):
        irregular["saw"] = "see"
    if (not exact and source == key and (not modern_definition or key in irregular)
            and not vocabulary.split_form(db, key, original)):
        preferred = [
            (lemma, item["pos"])
            for item in original
            for lemma in item.get("commonLemmas", [])
        ]
        if key in irregular:
            preferred = [item for item in preferred if item[0] == irregular[key]]
        if not original:
            preferred.extend((item["lemma"], "") for item in lemmas(db, key))
        for lemma, pos in preferred[:12]:
            alternatives = entry_rows(db, lemma)
            if alternatives:
                rows, source, preferred_pos = alternatives, lemma, pos
                break
    if not rows:
        options = correct(db, key)
        if " " in key:
            options = [w for w in options if " " in w]
        return {"query": key, **suggestions(db, options)}

    own_entries = original if source == key else decoded_entries(rows)
    if not own_entries:
        return {"query": query, "suggestions": [], "parts": {}}
    if not exact and allow_correction:
        first = own_entries[0]["senses"][0]
        typo = re.fullmatch(
            r"Misspelling of ([-'\w]+)\.?", first["definition"], re.IGNORECASE
        )
        # The first POS can be a misspelling while another is a valid phrase.
        if typo and any(not s.get("inflection") and "misspelling" not in s["tags"]
                        and not s["definition"].lower().startswith("misspelling of ")
                        for entry in own_entries for s in entry["senses"]):
            typo = None
        if typo and normalized(typo[1]) and normalized(typo[1]) != key:
            corrected = lookup(
                db, normalized(typo[1]), False, context, model=model,
                grammar_weights=grammar_weights, sense_model=sense_model,
                syntax_model=syntax_model, requested_pos=requested_pos,
                compare_spelling=compare_spelling, cluster_ids=cluster_ids,
            )
            if corrected.get("word"):
                return dict(corrected, query=query, correction=True, match="correction")
    groups, origins = {}, []
    for entry in own_entries:
        entry["provider"] = entry.get("provider") or (
            "englishcue"
            if entry["pos"] in ("idiom", "phrasal", "collocation") and " " in source
            else ("simple/wn" if " " in source else "wiktionary")
        )
        groups.setdefault(entry["pos"], []).extend(
            (sense, entry) for sense in entry["senses"]
        )
        if entry["etymology"] and entry["etymology"] not in origins:
            origins.append(entry["etymology"])
    if " " in source:
        group_expression(groups)
    supplements, corpus, note, combinations = supplement(db, source)
    confused = usage_note(source) or note or {}
    family_candidates = list(
        dict.fromkeys(
            w
            for item in supplements
            for w in item[5]
            if w.isalpha() and w.startswith(source[:2]) and w != source
        )
    )
    if family_candidates:
        slots = ",".join("?" for _ in family_candidates)
        present = {
            row[0]
            for row in db.execute(
                f"SELECT key FROM entries WHERE key IN ({slots})", family_candidates
            )
        }
        family = [w for w in family_candidates if w in present]
    else:
        family = []
    partner, partner_region, alternate_entries = spelling_pair(db, source, own_entries)
    if alternate_entries:
        alternate_groups = {}
        for entry in alternate_entries:
            entry.setdefault("provider", "wiktionary")
            alternate_groups.setdefault(entry["pos"], []).extend(
                (sense, entry)
                for sense in entry["senses"]
                if not spelling_redirect(sense, source)
            )
        inherited = set()
        for pos, senses in groups.items():
            if not alternate_groups.get(pos):
                continue
            local = [(s, e) for s, e in senses if not spelling_redirect(s, partner)]
            if len(local) == len(senses):
                continue
            # A spelling pointer can coexist with an independent local sense.
            # Keep both meanings, but do not expand a qualified reference into
            # every sense of an unrelated homograph.
            if local and not spelling_redirect(senses[0][0], partner):
                continue
            alternatives = alternate_groups[pos]
            if local:
                alternatives = qualified_readings(senses, alternatives, partner)
                if not alternatives:
                    continue
            if not local and len(alternatives) == 1:
                target, origin = alternatives[0]
                for pointer, source_entry in senses:
                    if source_entry["provider"] == origin["provider"]:
                        target["examples"].extend(pointer["examples"])
            groups[pos] = alternatives + local
            if not local:
                inherited.add(pos)
        if not preferred_pos and inherited == set(groups):
            hint = db.execute("select pos from usage_hints where key=?", (partner,)).fetchone()
            if hint and hint[0] in inherited:
                preferred_pos = hint[0]

    defaults.restore(source, groups, supplements)
    evidence = context
    # Only normalize a copy for sentence scoring. Reverse lookup can supply
    # an exact gloss, and the original text must still identify that reading.
    phrase_model = sense_model if " " in source and context else None
    if context and (grammar_weights or phrase_model):
        if (any(s["definition"] == context for pairs in groups.values() for s, _ in pairs)
                or any(row[2] == context for row in supplements)):
            phrase_model = None
        elif phrase_model:
            evidence = phrase_context(db, source, context)
        else:
            evidence = sentence_form(db, source, context)

    def sense_priority(sense):
        return sense.get("inflection", False), bool(
            LOW_PRIORITY.intersection(sense["tags"])
        )

    for pos, senses in groups.items():
        rank_senses(
            source,
            pos,
            senses,
            supplements,
            corpus,
            len(groups) == 1
            and len(senses) == 1
            and sum(item[0] == "wn" for item in supplements) == 1
            and sum(item[0] == "simple" for item in supplements) <= 1,
        )
        example_review.apply(source, pos, senses)
        order(db, source, pos, senses, evidence, model)
    if not preferred_pos:
        hint = db.execute(
            "SELECT pos FROM usage_hints WHERE key = ?", (source,)
        ).fetchone()
        preferred_pos = hint[0] if hint else ""
    if " " in source and not preferred_pos and "phrase" in groups:
        preferred_pos = "phrase"
    if source == "better":
        preferred_pos = "adj"
    if source in ("lead", "does"):
        preferred_pos = "verb"

    split_object = strategy == "phrase" and len(query.split()) > len(source.split()) and not context
    if split_object:
        for pos, pairs in groups.items():
            pairs.sort(key=lambda pair: gap_priority(pos, pair[0]))
    selected_pos = select_supplement(groups, supplements, context, source) if context else None
    span_text = context if span is not None else evidence
    grammar_scores = adjustments(db, grammar_weights, source, span_text, groups, span=span)
    levels = dict(db.execute("select pos,level from levels where word=?", (source,)))
    predicted, pos_margin = syntax.preferred_with_margin(
        syntax_model, source, context, evidence, groups, grammar_scores, span=span
    )
    ordered = sorted(
        groups.items(),
        key=lambda group: (
            group[1][0][0]["definition"] != context,
            group[0] != selected_pos,
            group[0] != predicted,
            -(group[1][0][0].get("contextScore", 0) + grammar_scores.get(group[0], 0)),
            *sense_priority(group[1][0][0]),
            group[0] != preferred_pos if preferred_pos else False,
            PART_OF_SPEECH_ORDER.get(group[0], 10),
        ),
    )

    compared = ()
    if (grammar_weights and evidence and not selected_pos
            and not any(pairs[0][0]["definition"] == context for _, pairs in ordered)):
        refine_usage(ordered, source, span_text, span=span)
        if model:
            model.refine_definitions(ordered, source, span_text, span=span)
        protected = context_evidence.refine(ordered, source, span_text, span, syntax_model, requested_pos)
        if sense_model is not None:
            selected = groups.get(requested_pos) if requested_pos else ordered[0][1]
            # Only the requested entry may emit a gloss, never related lookups.
            if on_preview is not None and isinstance(sense_model, contextual.LocalModel):
                sense_model = contextual.Progressive(sense_model, selected, on_preview)
            clusters = cluster_ids(source) if cluster_ids else None

            def rank(pairs):
                moved = None
                if len(pairs) > 8 and evidence == context and len(context.split()) <= 80:
                    moved = context_evidence.shortlist_example(
                        pairs, source, span_text, span)
                accepted = contextual.rank_sentence(
                    sense_model, pairs, source, evidence, context, span, clusters
                )
                if moved is not None and not accepted:
                    pairs.insert(moved, pairs.pop(7))
                return accepted

            def base_candidates(pos, sense):
                # Compare a verified participle via its lemma without replacing its form link.
                base = vocabulary.form_reference(db, source, pos, sense)
                if not base:
                    return []
                return [(s, None) for entry in decoded_entries(entry_rows(db, base))
                        if entry["pos"] == pos for s in entry["senses"] if not s.get("inflection")]

            ranked = rank(selected)
            uncertain_pos = not ranked or predicted is None or (pos_margin is not None and pos_margin < 1.5)
            if uncertain_pos and not protected and not requested_pos and len(ordered) >= 2:
                # A third category adds competing definitions to the same prompt.
                threshold = 2.5 if ranked else (2.0 if len(ordered) >= 3 else 1.5)
                if contextual.rescue_pos(
                    sense_model, ordered, source, evidence, context, span=span, threshold=threshold,
                    base_candidates=base_candidates,
                ):
                    selected = ordered[0][1]
                    ranked = rank(selected)
            if ranked:
                context_evidence.collocations(selected, source, span_text, span)
                register.refine(sense_model, selected, source, evidence, LOW_PRIORITY)
                if selected is groups.get("verb"):
                    objects.refine(syntax_model, selected, source, span_text, span=span)
                elif selected is groups.get("noun"):
                    plurals.refine(db, source, context, evidence, selected, LOW_PRIORITY)
                compared = tuple(s["id"] for s, _ in selected[:2])
            if isinstance(sense_model, contextual.Progressive):
                sense_model = sense_model.model
        # Keep local IDs, examples and audio. An exact counterpart lookup cannot
        # trigger another spelling comparison or a fuzzy spelling correction.
        pos, pairs = ordered[0]
        if compare_spelling and len(pairs) > 1 and partner and alternate_entries:
            paired = paired_sentence(source, partner, evidence)
            if paired:
                other = lookup(db, partner, context=paired, exact=True, model=model,
                               grammar_weights=grammar_weights, compare_spelling=False,
                               sense_model=sense_model, requested_pos=requested_pos, syntax_model=syntax_model,
                               cluster_ids=cluster_ids)
                if other.get("variant") == source and other.get("groups"):
                    share_scores(pos, pairs, other["groups"][0])

    if separated:
        # Start with explicitly separable senses. Other transitive readings
        # can compete when there is enough sentence context to score them.
        for pos, pairs in ordered:
            pairs.sort(key=lambda pair: gap_priority(pos, pair[0]))
        ordered.sort(key=lambda group: gap_priority(group[0], group[1][0][0]))
    if phrase_model and not selected_pos and ordered:
        rank_phrase(db, phrase_model, source, context, ordered)
    if split_object:
        ordered.sort(key=lambda group: gap_priority(group[0], group[1][0][0]))
    if not context:
        if syntax_model and source == query:
            defaults.prefer_form(db, source, ordered, syntax_model[0], levels)
            if not partner:
                defaults.prefer_common_category(source, ordered, syntax_model[0], levels, SPECIALIZED)
        defaults.prefer(query, ordered)
        if ordered and source == query and query.isalpha() and query not in defaults.FIRST:
            pairs = ordered[0][1]
            if index := modern_reading(query, pairs):
                pairs.insert(0, pairs.pop(index))
        if source != query and key == query and query.isalpha() and query not in defaults.FIRST:
            plurals.prefer_plural(source, original, ordered, LOW_PRIORITY)

    if alias and alias_pos and not context and source == query:
        ordered.sort(key=lambda item: item[0] != alias_pos)
    if language and source == query and not selected_pos:
        capitalization.prefer_language(db, ordered, language[1], context, language[2], source, syntax_model)

    # Isolate case-specific readings from the common word's examples, IPA,
    # grammatical choices and relations. Keep the ordinary groups available.
    names = []
    if source == query and source == rows[0][0] and "name" not in groups:
        names, prefer_name = capitalization.find(db, source, spelling_hint, context, requested_pos, syntax_model)
        if names:
            name_pairs = []
            for entry in names:
                entry.setdefault("provider", "wiktionary")
                name_pairs.extend((s, entry) for s in entry["senses"])
            rank_senses(source, "name", name_pairs, [], [], False)
            order(db, source, "name", name_pairs, context, model)
            if selected_pos or any(s["definition"] == context for g in groups.values() for s, _ in g):
                prefer_name = False
            if prefer_name and context and sense_model is not None and name_pairs[0][0]["definition"] != context:
                contextual.rank_sentence(sense_model, name_pairs, source, context, context,
                                         clusters=cluster_ids(source) if cluster_ids else None)
            ordered.insert(0 if prefer_name else len(ordered), ("name", name_pairs))

    ipa_lookup = {}
    for spelling in (source, partner):
        if spelling:
            ipa_lookup[spelling] = dict(
                db.execute("select region,ipa from ipa where word=?", (spelling,))
            )
    ambiguous = (
        len({tuple(sorted(e["sounds"].items())) for e in own_entries if e["sounds"]})
        > 1
    )
    primary_regions = None
    output_groups = []
    for pos, items in ordered:
        senses = []
        group_regions = []
        for sense, entry in items:
            if pos == "noun" and (text := plurals.standalone(sense, entry)):
                sense["displayDefinition"] = text
            sense["tags"] = [
                tag
                for tag in sense["tags"]
                if tag not in ("alt-of", "misspelling", "form-of")
            ]
            using_alternate = normalized(entry["spelling"]) == partner
            if using_alternate:
                sense["sourceSpelling"] = partner
                # Preserve source metadata without labelling the user's local
                # spelling as belonging to the other region.
                spelling_labels = {"US", "American"} if partner_region == "US" else {"UK", "British", "Commonwealth"}
                if spelling_labels.intersection(sense["tags"]):
                    spelling_labels.update({"Ireland", "Canada", "alternative", "standard"})
                    sense["sourceTags"] = sense["tags"]
                    sense["tags"] = [t for t in sense["tags"] if t not in spelling_labels]
            counterpart = counterpart_entry(
                entry, sense, own_entries if using_alternate else alternate_entries
            )
            if not counterpart and partner and source not in FIXED_PARTNERS:
                # Only one entry on each side survived the same-POS link.
                if any(e["pos"] == pos for e in alternate_entries):
                    candidates = own_entries if using_alternate else alternate_entries
                    counterpart = next(e for e in candidates if e["pos"] == pos)
            region = (
                ("UK" if partner_region == "US" else "US")
                if using_alternate
                else partner_region
            )
            regions = pronunciation_rows(entry, counterpart, region)
            if counterpart and source not in FIXED_PARTNERS:
                # Preserve unlabeled IPA on the spelling that supplied it.
                # A variant without audio or IPA must not erase local evidence.
                original = counterpart if using_alternate else entry
                for index, local_row in enumerate(pronunciation_rows(original, None, "")):
                    row = regions[index]
                    if (not row["ipa"] and local_row["ipa"]
                            and (not row["recording"] or row["recording"] == local_row["recording"])
                            and not ipa_lookup.get(row["spelling"].casefold(), {}).get(row["region"])):
                        regions[index] = local_row
            for row in regions:
                extra = "" if language or (names and pos == "name") else ipa_lookup.get(row["spelling"].casefold(), {}).get(
                    row["region"], ""
                )
                if row["ipa"]:
                    row["ipaSource"] = entry["provider"]
                elif (
                    source == "affect"
                    and row["region"] == "UK"
                    and pos in ("verb", "noun")
                ):
                    row.update(
                        ipa="/əˈfekt/" if pos == "verb" else "/ˈæfekt/",
                        ipaSource="reviewed",
                    )
                elif not ambiguous and extra and "," not in extra:
                    row.update(ipa=extra, ipaSource="ipa-dict")
                elif not ambiguous and extra and (variants := regional_variants(extra)):
                    row.update(ipa=variants[0], ipaSource="ipa-dict", ipaAlternatives=variants[1:])
                elif (
                    source == "read"
                    and "past" in sense["tags"]
                    and row["region"] == "UK"
                ):
                    row.update(ipa="/ɹɛd/", ipaSource="reviewed")
                elif (extra and not row["recording"] and row["spelling"] == entry["spelling"]
                      and (matched := attested_ipa(extra, entry["sounds"]))):
                    row.update(ipa=matched, ipaSource="ipa-dict")
                if not names or pos != "name":
                    pronunciation.refine(source, pos, sense, row)
                if source in ("offense", "offence") and pos == "noun":
                    offence_stress(sense["definition"], row)
            has_pronunciation = any(row["ipa"] or row["recording"] for row in regions)
            if not senses:
                group_regions = regions
            if primary_regions is None:
                primary_regions = regions if has_pronunciation or counterpart else []
            sense["regions"] = regions
            if not senses:
                gloss = sense["definition"]
                plain = sense.get("learnerDefinition")
                if (plain and len(plain) < 0.8 * len(gloss) and not sense.get("summary")
                        and not READINGS.get((source, pos))):
                    sense.update(summary=plain, summarySource="simple")
                if not sense.get("summary") and len(gloss) > 165:
                    short_gloss = re.split(r"; |(?<=\.) ", gloss, maxsplit=1)[0]
                    if 22 <= len(short_gloss) < len(gloss) and short_gloss.count(
                        "("
                    ) == short_gloss.count(")"):
                        sense["summary"] = short_gloss.rstrip(".") + "."
            senses.append(sense)
        output_groups.append(
            {
                "id": identifier(source, pos),
                "level": levels.get(pos),
                "pos": pos,
                "regions": group_regions,
                "senses": senses,
            }
        )
        if compared and tuple(s["id"] for s in senses[:2]) == compared:
            if contextual.close_readings(senses[0], senses[1], LOW_PRIORITY):
                output_groups[-1]["alternativeId"] = compared[1]
    if names or language or alias:
        for group in output_groups:
            group["spelling"] = names[0]["spelling"] if names and group["pos"] == "name" else rows[0][0]
    # Keep the leading definition. A confirmed competing form can be offered separately.
    if (context and context == evidence and source == query and not requested_pos
            and ordered[0][0] in ("noun", "adj", "adv") and not selected_pos
            and output_groups[0]["senses"][0]["definition"] != context
            and syntax.participle(syntax_model, source, context, groups, levels)):
        output_groups[0]["formAlternativeId"] = groups["verb"][0][0]["id"]
    # Phrases become links only when the dictionary can resolve them.
    for group in output_groups:
        for sense in group["senses"]:
            targets = sense["relationTargets"]
            for label, term in list(targets.items()):
                if (
                    " " in term
                    and not db.execute(
                        "SELECT 1 FROM entries WHERE key=?", (term,)
                    ).fetchone()
                ):
                    del targets[label]
    return {
        "variant": partner,
        "family": family,
        "combinations": combinations,
        "query": query,
        "match": strategy if key == source else "lemma",
        "word": output_groups[0].get("spelling", rows[0][0]),
        "key": source,
        "groups": output_groups,
        "regions": primary_regions or [],
        "origins": origins,
        "confused": confused,
    }
