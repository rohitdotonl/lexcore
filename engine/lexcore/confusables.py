"""Reviewed notes on commonly confused words."""
import re

from .text import normalized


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
