"""Editorial examples, tied to a specific reading by a gloss fragment."""

EVIDENCE_EXAMPLES = {
    ("acreage", "Size, as measured in acres"): [
        "What is the total acreage of the farm?",
        "The vineyard doubled its acreage in five years.",
        "The map shows the acreage of each field.",
    ],
    ("adequately", "In an adequate manner"): [
        "The tent kept us adequately sheltered from the rain.",
        "I had not prepared adequately for the interview.",
        "Does the report adequately explain the delay?",
    ],
    ("adjustable", "Capable of being adjusted"): [
        "The bag has an adjustable strap.",
        "An adjustable desk lets me work standing up.",
        "Both the seat and the handlebars are adjustable.",
    ],
    ("adjustment", "The action of adjusting"): [
        "A small adjustment to the mirror improved my view.",
        "The clock needs an occasional adjustment.",
        "One last adjustment brought the image into focus.",
    ],
    ("adhesion", "ability of a substance to stick"): [
        "Dust on the surface weakened the adhesion of the tape.",
        "We tested the adhesion of the paint on glass.",
        "A rough surface can improve adhesion.",
    ],
    ("alert", "To give warning to"): [
        "The bells alert villagers to rising water.",
        "Please alert the staff if you notice a leak.",
        "A timer will alert you when the bread is ready.",
    ],
    ("alignment", "arrangement of items in a line"): [
        "The mechanic checked the alignment of the wheels.",
        "One crooked tile spoiled the alignment of the row.",
        "The posts were slightly out of alignment.",
    ],
    ("alliance", "state of being allied"): [
        "The two parties formed an alliance before the election.",
        "The dispute strained their long alliance.",
        "The small shops worked in alliance with local farmers.",
    ],
    ("obdurate", "Stubbornly persistent"): [
        "Even after seeing the damage, he remained obdurate.",
        "The landlord was obdurate and refused to make repairs.",
        "No amount of evidence could sway the obdurate mayor.",
    ],
    ("reticence", ("Avoidance of saying", "trait of being uncommunicative")): [
        "Her reticence made it hard to tell what she thought.",
        "He overcame his usual reticence and told us the story.",
        "I mistook his reticence for a lack of interest.",
    ],
    ("equanimity", "under stress"): [
        "She took the bad news with remarkable equanimity.",
        "He faced the delay with his usual equanimity.",
        "Even a week of setbacks failed to disturb her equanimity.",
    ],
    ("ubiquitous", ("Being everywhere at once", "Being present everywhere at once")): [
        "In the story, the narrator is ubiquitous and sees every scene.",
        "The children imagined a ubiquitous spirit watching over them.",
        "A single guard cannot be ubiquitous.",
    ],
    ("ubiquitous", "Widespread; very prevalent"): [
        "Coffee shops are ubiquitous in this part of town.",
        "Smartphones have become ubiquitous in just a few years.",
        "The once ubiquitous phone box is now a rare sight.",
    ],
    ("bank", "An edge of river, lake"): [
        "We sat on the bank and watched the boats go by.",
        "The river burst its banks after three days of rain.",
        "A heron stood on the opposite bank of the canal.",
    ],
    ("lead", "To conduct or direct with authority"): [
        "They asked Mira to lead the design team.",
        "Who will lead the project while you’re away?",
        "She led the company through a difficult year.",
    ],
    ("lead", "metal element"): [
        "The old pipes were made of lead.",
        "The paint contained traces of lead.",
        "Lead is heavier than iron.",
    ],
    ("lead", "To guide or conduct in a certain"): [
        "Could you lead the way to the station?",
        "A narrow path led us to the beach.",
        "The guide led us through the market.",
    ],
    ("mouse", "Any mammal of the many rodent"): [
        "A mouse darted under the cupboard.",
        "We found a mouse in the garden shed.",
        "The cat watched a mouse cross the floor.",
    ],
    ("bass", "freshwater fish"): [
        "We caught a bass in the lake.",
        "A bass surfaced near the reeds.",
        "They went fishing for bass at dawn.",
    ],
    ("read", "simple past and past participle"): [
        "I read the letter twice yesterday.",
        "She had already read the book.",
        "We read the menu before we ordered.",
    ],
    ("break the ice", "Make people feel relaxed"): [
        "I told a little story to break the ice.",
        "A shared joke helped break the ice.",
    ],
    ("give up", "Stop doing or having"): [
        "She decided to give up smoking.",
        "He gave up sugar in his tea.",
    ],
    ("take for granted", "If you take something for granted"): [
        "I used to take my free time for granted.",
        "Never take a reliable train service for granted.",
    ],
    ("tooth", "A hard, calcareous structure"): [
        "My daughter lost her first tooth today.",
        "I chipped a tooth on a cherry stone.",
        "He brushed his teeth before bed.",
    ],
    ("saw", "Such a tool with a toothed blade"): [
        "I used a saw to cut the board.",
        "The saw hung on the workshop wall.",
        "She put the saw back on the shelf.",
    ],
}


# Add these only after sense selection so new prose never changes context scores.
READING_EXAMPLES = {
    ("accessibility", "The quality of being accessible, or of admitting approach;"): [
        "Adding ramps improved accessibility for visitors who use wheelchairs.",
    ],
    ("accusation", "The act of accusing."): [
        "She publicly denied the accusation that she had cheated.",
    ],
    ("adjoining", "Being in contact at some point or line; joining to."): [
        "We booked two adjoining rooms with a connecting door.",
    ],
    ("adventurous", "Inclined to adventure; willing to take risks; prone to embark on"): [
        "My adventurous sister agreed to try paragliding with me.",
    ],
    ("aggressively", "In an aggressive manner."): [
        "The driver shouted aggressively at the frightened cyclist.",
    ],
    ("aircraft", "A vehicle capable of atmospheric flight due to interaction with the"): [
        "Only small aircraft can land on this short runway.",
    ],
    ("alternatively", "In an alternative way."): [
        "You can pay online or, alternatively, mail a check.",
    ],
    ("aluminium", "A light, silvery metal extracted from bauxite, and a chemical element"): [
        "These lightweight bicycle frames are made from recycled aluminium.",
    ],
    ("angle", "A figure formed by two rays which start from a common point (a plane"): [
        "The two lines meet at an angle of ninety degrees.",
    ],
    ("annex", "An addition, an extension."): [
        "The hospital built an annex to house its new laboratory.",
    ],
    ("anthology", "A collection of literary works, such as poems or short stories,"): [
        "The anthology includes poems by twenty contemporary Irish writers.",
    ],
    ("antique", "Belonging to former times, not modern, out of date, old-fashioned."): [
        "An antique clock from the eighteenth century stood by the stairs.",
    ],
    ("apprentice", "A trainee, especially in a skilled trade."): [
        "I started as an apprentice in a local carpentry workshop.",
    ],
    ("appropriately", "In an appropriate manner; properly; suitably."): [
        "Please dress appropriately for the cold weather tomorrow.",
    ],
    ("artery", "Any of the muscular- and elastic-walled blood vessels forming part of"): [
        "The scan revealed a blockage in a major artery.",
    ],
    ("assertion", "The act of asserting; positive declaration or averment."): [
        "The report challenges his assertion that prices have fallen.",
    ],
    ("astonishing", "Causing astonishment."): [
        "The speed of her recovery was truly astonishing.",
    ],
    ("astronomy", "The study of the physical universe beyond the Earth's atmosphere,"): [
        "My interest in astronomy began with a lunar eclipse.",
    ],
    ("atmospheric", "Of, relating to, produced by, or coming from the atmosphere."): [
        "Atmospheric pressure decreases as you climb higher up the mountain.",
    ],
    ("attribute", "To ascribe (something) to a given cause, reason etc.; to affix."): [
        "Scientists attribute the decline in fish numbers to pollution.",
    ],
    ("autonomous", "Governing itself independently."): [
        "The autonomous region elects its own government and makes its own laws.",
    ],
    ("backyard", "A yard to the rear of a house or similar residence."): [
        "We planted a cherry tree in our backyard.",
    ],
    ("ballet", "A classical form of dance."): [
        "My daughter studies classical ballet at a local dance school.",
    ],
    ("ballot", "A small ball placed in a container to cast a vote; now, by extension,"): [
        "Mark your choice on the ballot with a pencil.",
    ],
    ("banker", "One who conducts the business of banking; one who, individually, or"): [
        "Our banker helped us arrange a small business loan.",
    ],
    ("bearing", "A mechanical device that supports another part or reduces friction."): [
        "A worn bearing made the wheel difficult to turn.",
    ],
    ("bizarre", "Strangely unconventional; highly unusual and different from common"): [
        "Finding a bathtub in the elevator was a bizarre experience.",
    ],
    ("boast", "To brag; to talk loudly in praise of oneself."): [
        "He likes to boast about his impressive golf scores.",
    ],
    ("breakup", "The act of breaking up; disintegration or division."): [
        "The breakup of the company created three smaller firms.",
    ],
    ("breed", "To produce offspring sexually; to bear young."): [
        "These frogs breed in shallow ponds during spring.",
    ],
    ("bribe", "Something (usually money) given in exchange for influence or as an"): [
        "The official accepted a bribe in exchange for a permit.",
    ],
    ("broadly", "Widely and openly."): [
        "She smiled broadly when she saw her family waiting.",
    ],
    ("burden", "A heavy load."): [
        "The donkey struggled under the burden of two heavy baskets.",
    ],
    ("capability", "The power or ability to generate an outcome."): [
        "Our laboratory now has the capability to test drinking water.",
    ],
    ("captive", "One who has been captured or is otherwise confined."): [
        "The kidnappers released their last captive on Tuesday.",
    ],
    ("carnival", "Any of a number of festivals held just before the beginning of Lent."): [
        "The town holds a carnival each year just before Lent.",
    ],
    ("catalog", "A systematic list of books, names, pictures, etc."): [
        "I searched the library catalog for books on astronomy.",
    ],
    ("catalogue", "A systematic list of books, names, pictures, etc."): [
        "The exhibition catalogue lists every painting by title and date.",
    ],
    ("catastrophic", "Disastrous; ruinous."): [
        "The flood caused catastrophic damage to the entire village.",
    ],
    ("cellar", "An enclosed underground space, often under a building, used for"): [
        "We keep the wine in a cool cellar beneath the kitchen.",
    ],
    ("chaotic", "Filled with chaos."): [
        "The station was chaotic after all trains were cancelled.",
    ],
    ("charming", "Pleasant, charismatic."): [
        "Our charming host made everyone feel welcome at dinner.",
    ],
    ("chunk", "A part of something that has been separated; a generally squat,"): [
        "A large chunk of ice broke away from the glacier.",
    ],
    ("climax", "The culmination of a narrative's rising action, the turning point."): [
        "At the climax of the novel, the detective confronts the killer.",
    ],
    ("cloak", "A long outer garment worn over the shoulders covering the back; a"): [
        "The actor wore a long black cloak over his shoulders.",
    ],
    ("coaching", "The process by which someone is coached or tutored; instruction."): [
        "A month of coaching improved my swimming technique.",
    ],
    ("coincide", "To occupy exactly the same space."): [
        "The boundaries of the two districts coincide along the river.",
    ],
    ("colonial", "Of or pertaining to a colony."): [
        "The island gained independence after decades of colonial rule.",
    ],
    ("commander", "One who exercises control and direction of a military or naval"): [
        "The naval commander welcomed the crew back to port.",
    ],
    ("compliance", "An act of complying."): [
        "Inspectors checked the restaurant for compliance with hygiene regulations.",
    ],
    ("compromised", "That has been exposed to danger, risk, or discredit."): [
        "The leak left the company's confidential records compromised.",
    ],
    ("conception", "An image, idea, or notion formed in the mind; a concept, plan or"): [
        "The film challenged my conception of a typical family.",
    ],
    ("concession", "The act of conceding."): [
        "The losing candidate's concession came shortly after midnight.",
    ],
    ("condemn", "To strongly criticise or denounce; to excoriate."): [
        "Community leaders united to condemn the racist remarks.",
    ],
    ("conjunction", "The act of joining, or condition of being joined."): [
        "The clinic works in conjunction with the local hospital.",
    ],
    ("conquest", "An act or instance of achieving victory through combat; the"): [
        "The museum exhibit explores the Roman conquest of Britain.",
    ],
    ("consent", "Voluntary agreement or permission."): [
        "We need your consent before we share these photos.",
    ],
    ("consultation", "The act of consulting."): [
        "We changed the design after consultation with local residents.",
    ],
    ("contractor", "A person or company that builds or improves buildings or structures."): [
        "We hired a contractor to remodel our kitchen.",
    ],
    ("conveniently", "In a convenient manner, form, or situation; without difficulty."): [
        "The hotel is conveniently located opposite the train station.",
    ],
    ("conviction", "A firmly held belief."): [
        "She spoke from a deep conviction that everyone deserves healthcare.",
    ],
    ("cooperate", "To work or act together, especially for a common purpose or benefit."): [
        "Both towns agreed to cooperate on a recycling project.",
    ],
    ("corporation", "A body corporate, created by law or under authority of law, having a"): [
        "The founders registered their business as a nonprofit corporation.",
    ],
    ("corps", "An organized group of people united by a common purpose."): [
        "A corps of volunteers delivers meals to older residents.",
    ],
    ("correlation", "A reciprocal, parallel or complementary relationship between two or"): [
        "Researchers found a correlation between sleep duration and exam scores.",
    ],
    ("correspond", "To be equivalent or similar in character, quantity, quality, origin,"): [
        "The figures in your report correspond exactly to our records.",
    ],
    ("cough", "Sometimes followed by up: to force (something) out of the lungs or"): [
        "The child managed to cough up the piece of apple.",
    ],
    ("coward", "A person who lacks courage."): [
        "He called me a coward for refusing to face my fears.",
    ],
    ("crater", "A hemispherical pit created by the impact of a meteorite or other"): [
        "The meteorite left a huge crater in the desert.",
    ],
    ("crave", "To desire strongly, so as to satisfy an appetite; to long or yearn"): [
        "I often crave something sweet after a long run.",
    ],
    ("craving", "A strong desire; yearning."): [
        "I woke up with a craving for fresh peaches.",
    ],
    ("credible", "Believable or plausible."): [
        "Her explanation sounded credible until we checked the dates.",
    ],
    ("creek", "A small inlet, often saltwater, leading to the sea or to the main"): [
        "At high tide, boats enter the creek from the sea.",
    ],
    ("creepy", "Producing an uneasy fearful sensation, as of things crawling over"): [
        "Hearing footsteps in the empty house was genuinely creepy.",
    ],
    ("crude", "In a natural, untreated state."): [
        "The refinery processes crude oil from the nearby fields.",
    ],
    ("customary", "In accordance with, or established by, custom or common usage."): [
        "It is customary to remove your shoes before entering.",
    ],
    ("dearly", "In a dear or precious manner."): [
        "I dearly love the little house where I grew up.",
    ],
    ("debut", "A performer's first performance to the public, in sport, the arts or"): [
        "Maya made her professional debut at the local theatre.",
    ],
    ("decay", "Rot; any processes or result of organic matter being gradually"): [
        "Damp conditions accelerate the decay of fallen leaves.",
    ],
    ("dedication", "The act of dedicating or the state of being dedicated."): [
        "Her dedication to the team kept her training through winter.",
    ],
    ("degradation", "Diminution or reduction of strength, efficacy, or value;"): [
        "Repeated copying caused a noticeable degradation in image quality.",
    ],
    ("denim", "A textile often made of cotton with a distinct diagonal pattern."): [
        "The tailor used heavy cotton denim for these jeans.",
    ],
    ("dental", "Of or concerning the teeth."): [
        "Regular dental checkups help detect tooth decay early.",
    ],
    ("desperation", "The act of despairing or becoming desperate; a giving up of hope."): [
        "In desperation, she sold her last possessions to buy food.",
    ],
    ("detailed", "Characterized by attention to detail and thoroughness of treatment."): [
        "We received detailed instructions for assembling the kitchen cabinets.",
    ],
    ("dilemma", "A circumstance in which a choice must be made between two or more"): [
        "Choosing between two equally costly repairs left us in a dilemma.",
    ],
    ("dimension", "A single aspect of a given thing."): [
        "The study overlooks the social dimension of unemployment.",
    ],
    ("discharge", "The act of releasing an inpatient from hospital."): [
        "We arranged home care before her discharge from hospital.",
    ],
    ("disgrace", "The condition of being out of favor; loss of favor, regard, or"): [
        "The mayor resigned in disgrace after the corruption scandal.",
    ],
    ("dispute", "To contend in argument; to argue against something maintained,"): [
        "Several witnesses dispute the driver's account of the accident.",
    ],
    ("disrupt", "To throw into confusion or disorder."): [
        "Heavy snow could disrupt train services across the region.",
    ],
    ("distributor", "One who or that which distributes."): [
        "Our local distributor supplies fresh produce to nearby restaurants.",
    ],
    ("drain", "To lose liquid."): [
        "The sink takes ten minutes to drain completely.",
    ],
    ("dramatically", "In a dramatic manner."): [
        "The actor paused dramatically before revealing the winner's name.",
    ],
    ("dreadful", "Genuinely horrific, awful, or alarming; dangerous, risky."): [
        "We heard a dreadful scream from the next room.",
    ],
    ("eccentric", "Of a person, deviating from the norm; behaving unexpectedly or"): [
        "Our eccentric neighbor wears a tuxedo to walk his dog.",
    ],
    ("educator", "A person distinguished for their educational work, a teacher."): [
        "The award honors an educator who transformed science teaching.",
    ],
    ("effectively", "In an efficient or effective manner; with powerful effect."): [
        "These curtains block sunlight more effectively than our old blinds.",
    ],
    ("electronics", "The study and use of electrical devices that operate by controlling"): [
        "My first electronics course covered circuits and transistors.",
    ],
    ("elegant", "Characterised by or exhibiting elegance; having grace, refinement, or"): [
        "The dancer finished with an elegant turn and a bow.",
    ],
    ("elevation", "The act of raising from a lower place, condition, or quality to a"): [
        "The doctor recommended elevation of the injured leg to reduce swelling.",
    ],
    ("elusive", "Evading capture, comprehension or remembrance."): [
        "Photographers waited weeks to catch sight of the elusive leopard.",
    ],
    ("embrace", "To clasp (someone or each other) in the arms with affection; to take"): [
        "The sisters rushed to embrace each other at the airport.",
    ],
    ("employer", "A person, firm or other entity which pays for or hires the services"): [
        "My employer pays half the cost of childcare.",
    ],
    ("endeavor", "A sincere attempt; a determined or assiduous effort towards a"): [
        "We made every endeavor to contact the missing passengers.",
    ],
    ("enduring", "Long-lasting without significant alteration; continuing through time"): [
        "Their shared love of music led to an enduring friendship.",
    ],
    ("enhance", "To augment or make something greater."): [
        "A little lemon juice can enhance the flavor of lentils.",
    ],
    ("entrepreneur", "A person who sets up a business; generally, a person who owns and"): [
        "A local entrepreneur started a business renting electric bicycles.",
    ],
    ("equal", "The same in one or more respects."): [
        "Cut the dough into eight equal pieces before baking.",
    ],
    ("equip", "To supply with something necessary in order to carry out a specific"): [
        "We need to equip every classroom with a projector.",
    ],
    ("equity", "Fairness, impartiality, or justice as determined in light of \"natural"): [
        "The school reviews its admissions policy for fairness and equity.",
    ],
    ("erect", "To put up by the fitting together of materials or parts."): [
        "Volunteers helped erect a large tent for the festival.",
    ],
    ("eruption", "A violent ejection, such as the spurting out of lava from a volcano."): [
        "The volcanic eruption sent lava flowing down the hillside.",
    ],
    ("estimate", "To calculate roughly, often from imperfect data."): [
        "Can you estimate the cost of repairing this roof?",
    ],
    ("ethnic", "Of or relating to a group of people having common racial, ancestral,"): [
        "The festival celebrates the traditions of several ethnic groups.",
    ],
    ("evidently", "In a manner which makes the fact or conclusion evident; obviously; as"): [
        "Demand had evidently exceeded supply because every shelf was empty.",
    ],
    ("exact", "Precisely agreeing with a standard, a fact, or the truth; perfectly"): [
        "The receipt shows the exact amount you paid.",
    ],
    ("exceptional", "Forming an exception; not ordinary; uncommon; rare."): [
        "We grant extensions only in exceptional circumstances, such as illness.",
    ],
    ("exclude", "To bar (someone or something) from entering; to keep out."): [
        "The fine mesh helps exclude insects from the greenhouse.",
    ],
    ("execution", "The act, manner or style of executing (actions, maneuvers,"): [
        "The judges praised the flawless execution of her final jump.",
    ],
    ("exhausting", "Very tiring."): [
        "The climb was exhausting even for experienced hikers.",
    ],
    ("explode", "To fly apart with sudden violent force; to blow up, to burst, to"): [
        "We heard a balloon explode behind the stage.",
    ],
    ("explorer", "One who explores something"): [
        "The explorer mapped several caves beneath the mountain.",
    ],
    ("exterior", "Relating to the outside parts or surface of something."): [
        "We painted the exterior walls of the house white.",
    ],
    ("extract", "To draw out; to pull out; to remove forcibly from a fixed position,"): [
        "The dentist had to extract a badly damaged tooth.",
    ],
    ("fabrication", "The act of fabricating, framing, or constructing; construction;"): [
        "The factory specializes in the fabrication of steel beams.",
    ],
    ("fatigue", "A weariness caused by exertion; exhaustion."): [
        "After hours of climbing, fatigue forced us to rest.",
    ],
    ("firstly", "In the first place; before anything else; first."): [
        "Firstly, check that everyone has received the agenda.",
    ],
    ("fiscal", "Related to the treasury of a country, company, region or city,"): [
        "The city faces a serious fiscal crisis after losing tax revenue.",
    ],
    ("flame", "The visible part of fire; a stream of burning vapour or gas, emitting"): [
        "A small blue flame appeared beneath the kettle.",
    ],
    ("flesh", "The soft tissue of the body, especially muscle and fat."): [
        "The tight strap pressed into the flesh of my arm.",
    ],
    ("flexibility", "The quality of being flexible, whether physically or metaphorically."): [
        "Regular stretching can improve flexibility in your hips.",
    ],
    ("foreman", "The leader of a work crew."): [
        "The foreman assigned each worker a different task.",
    ],
    ("forensic", "Relating to the use of science and technology in the investigation"): [
        "A forensic examination of the remains established the victim's identity.",
    ],
    ("fossil", "The mineralized remains of an animal or plant."): [
        "We found a fossil of a fern in the rock.",
    ],
    ("fragrance", "A pleasant smell or odour."): [
        "The sweet fragrance of jasmine filled the courtyard.",
    ],
    ("functional", "In good working order."): [
        "Despite the cracked screen, my phone remains fully functional.",
    ],
    ("fusion", "The act of merging separate things, or the result thereof."): [
        "Her music is a fusion of jazz and folk traditions.",
    ],
    ("gateway", "A passage that can be closed by use of a gate."): [
        "A gravel path leads through the gateway into the garden.",
    ],
    ("genome", "The complete genetic information (either DNA or, in some viruses,"): [
        "Scientists mapped the entire genome of this rare plant.",
    ],
    ("genuine", "Not counterfeit, spurious, false, or adulterated."): [
        "The jeweler confirmed that the necklace contained genuine diamonds.",
    ],
    ("geographic", "Pertaining to geography (or to geographics)."): [
        "The survey covers a wide geographic area spanning three countries.",
    ],
    ("glamorous", "Having glamour; stylish, attractive."): [
        "She looked glamorous in a silver evening gown.",
    ],
    ("governmental", "Relating to a government."): [
        "The report recommends greater transparency in governmental decision making.",
    ],
    ("gross", "Remarkably great, big, vast in an often unpleasant way; (of"): [
        "Ignoring repeated safety warnings was an act of gross negligence.",
    ],
    ("grounds", "Basis or justification for something."): [
        "The judge found no grounds for a new trial.",
    ],
    ("hairy", "Having a lot of body hair."): [
        "The puppy curled up against my uncle's hairy chest.",
    ],
    ("handicap", "Something that prevents, hampers, or hinders."): [
        "Limited internet access proved a serious handicap during online classes.",
    ],
    ("harassment", "Deliberate pestering or intimidation."): [
        "Staff reported repeated harassment from callers making abusive remarks.",
    ],
    ("harbor", "A sheltered expanse of water, adjacent to land, in which ships may"): [
        "Fishing boats sheltered in the harbor during the storm.",
    ],
    ("harbour", "A sheltered expanse of water, adjacent to land, in which ships may"): [
        "We watched the ferry leave the harbour at sunrise.",
    ],
    ("haunting", "Remaining in the mind; not easily forgotten."): [
        "That haunting melody stayed with me for weeks.",
    ],
    ("heartbreaking", "That causes great grief, anguish or distress."): [
        "Losing both dogs in one week was heartbreaking.",
    ],
    ("herald", "To proclaim or announce an event."): [
        "Church bells will herald the start of the festival.",
    ],
    ("homestead", "A house together with surrounding land and buildings, especially on a"): [
        "The family homestead includes a farmhouse and two barns.",
    ],
    ("honorable", "Worthy of respect; respectable."): [
        "Returning the lost money was the honorable thing to do.",
    ],
    ("hostile", "Not friendly; appropriate to an enemy; showing the disposition of an"): [
        "The crowd grew hostile and began shouting insults.",
    ],
    ("hybrid", "Of or composed of mixed origin or composition."): [
        "The course uses a hybrid format combining online and classroom instruction.",
    ],
    ("hypothetical", "Based upon a hypothesis; conjectural."): [
        "Let's consider a hypothetical situation in which rent doubles.",
    ],
    ("ideally", "In an ideal way; perfectly."): [
        "The flat terrain is ideally suited to cycling.",
    ],
    ("imitation", "The act of imitating."): [
        "Children learn many social skills through imitation of adults.",
    ],
    ("immense", "Huge, gigantic, very large."): [
        "An immense glacier filled the valley below us.",
    ],
    ("import", "Something brought in from an exterior source, especially for sale or"): [
        "Coffee is a major import from Brazil for our company.",
    ],
    ("indefinitely", "For a long time, with no defined end."): [
        "The theatre closed indefinitely after the roof collapsed.",
    ],
    ("induce", "To lead by persuasion or influence; incite or prevail upon."): [
        "The company offered bonuses to induce staff to stay.",
    ],
    ("induction", "An act of inducting."): [
        "Her induction into the academy took place last Friday.",
    ],
    ("infringement", "A violation or breach, as of a law."): [
        "Publishing the photograph without permission constituted copyright infringement.",
    ],
    ("initiative", "A beginning; a first move."): [
        "Leo took the initiative and arranged our first meeting.",
    ],
    ("injection", "The act of injecting, or something that is injected."): [
        "The nurse gave me an injection in my upper arm.",
    ],
    ("injustice", "Unfairness; the state of not being fair or just."): [
        "Workers protested the injustice of unequal pay for identical work.",
    ],
    ("innate", "Inborn; existing or having existed since birth."): [
        "Newborn babies have an innate ability to suck.",
    ],
    ("innovative", "Characterized by the creation of new ideas or inventions."): [
        "Students designed an innovative way to collect drinking water from fog.",
    ],
    ("insult", "To be insensitive, insolent, or rude to (somebody); to affront or"): [
        "Please don't insult my brother by calling him lazy.",
    ],
    ("integration", "The act or process of making whole or entire."): [
        "The integration of three databases took nearly a year.",
    ],
    ("intellectual", "Pertaining to, or performed by, the intellect; mental or cognitive."): [
        "Solving puzzles provides intellectual stimulation during long train journeys.",
    ],
    ("interactive", "Interacting with or communicating with and reacting to each other;"): [
        "The interactive map updates whenever you select a different route.",
    ],
    ("interrogation", "The act of interrogating or questioning; an examination by questions;"): [
        "The suspect requested a lawyer during the police interrogation.",
    ],
    ("intersection", "The junction of two (or more) paths, streets, highways, or other"): [
        "Turn left at the intersection of Oak and Pine Streets.",
    ],
    ("intuition", "Immediate cognition without the use of conscious rational processes."): [
        "With no evidence to guide me, I relied on intuition.",
    ],
    ("investor", "A person who invests money in order to make a profit."): [
        "An early investor earned a profit when the company expanded.",
    ],
    ("involvement", "The act of involving, or the state of being involved."): [
        "Parents welcomed the chance for greater involvement in school decisions.",
    ],
    ("irony", "The quality of a statement that, when taken in context, may actually"): [
        "The irony of calling a downpour lovely weather escaped him.",
    ],
    ("irrational", "Not rational; unfounded, nonsensical or wrong-headed."): [
        "I have an irrational fear of harmless garden spiders.",
    ],
    ("irresistible", "Impossible to resist."): [
        "The smell of freshly baked bread was irresistible.",
    ],
    ("irritating", "Causing irritation, annoyance or pain."): [
        "The constant buzzing of the light was incredibly irritating.",
    ],
    ("isolated", "Placed or standing apart or alone; in isolation."): [
        "An isolated cottage stood miles from the nearest village.",
    ],
    ("journalism", "The aggregating, writing, editing, and presenting of news or news"): [
        "Local journalism keeps residents informed about city council decisions.",
    ],
    ("juvenile", "Young; not fully developed."): [
        "The juvenile birds still lack their parents' bright feathers.",
    ],
    ("kangaroo", "A member of the Macropodidae family of large marsupials with strong"): [
        "A kangaroo hopped across the road in front of us.",
    ],
    ("knowledgeable", "Having knowledge, especially of a particular subject."): [
        "Our guide was especially knowledgeable about local bird species.",
    ],
    ("landslide", "A natural disaster that involves the breakup and downhill flow of"): [
        "A landslide buried the mountain road under rocks and mud.",
    ],
    ("latter", "Near (or nearer) to the end."): [
        "Most repairs took place during the latter half of June.",
    ],
    ("leash", "A strap, cord or rope with which to restrain an animal, often a dog."): [
        "Please keep your dog on a leash in the park.",
    ],
    ("legendary", "Having unimaginable greatness; excellent to such an extent to evoke"): [
        "Her legendary memory allowed her to recall every customer's birthday.",
    ],
    ("legitimate", "In accordance with the law or established legal forms and"): [
        "Only the legitimate owner can legally sell the property.",
    ],
    ("lifetime", "The duration of the life of someone or something."): [
        "My grandmother visited six continents during her lifetime.",
    ],
    ("locomotive", "The power unit of a train that pulls the coaches or wagons."): [
        "A single diesel locomotive pulled all twelve carriages.",
    ],
    ("lucrative", "Producing a surplus; profitable."): [
        "Selling homemade soap became a lucrative business for her.",
    ],
    ("luxurious", "Very fine in quality and comfortable."): [
        "Our luxurious hotel room had silk sheets and a private pool.",
    ],
    ("luxury", "Something desirable but expensive and that one can live without."): [
        "A second car is a luxury we can live without.",
    ],
    ("magnetic", "Of, relating to, operating by, or caused by magnetism."): [
        "A compass needle responds to Earth's magnetic field.",
    ],
    ("maneuver", "The planned movement of troops, vehicles etc.; a strategic"): [
        "The driver completed a tricky parking maneuver in one attempt.",
    ],
    ("manufacture", "To make things, usually on a large scale, with tools and either"): [
        "These factories manufacture millions of glass bottles every year.",
    ],
    ("marathon", "A 42.195-kilometre (26-mile-385-yard) road race."): [
        "She finished her first marathon in under four hours.",
    ],
    ("marvel", "To become filled with wonderment or admiration; to be amazed at"): [
        "Visitors marvel at the intricate carvings on the ceiling.",
    ],
    ("masterpiece", "A piece of work that has been given much critical praise, especially"): [
        "Critics hailed her final novel as a masterpiece.",
    ],
    ("mediation", "Negotiation to resolve differences conducted by an impartial party."): [
        "The neighbors settled their dispute through mediation with a neutral lawyer.",
    ],
    ("memorial", "Something, such as a monument, by which someone or something is"): [
        "Each name on the memorial belongs to a local firefighter.",
    ],
    ("menace", "A perceived threat or danger."): [
        "Loose dogs pose a menace to cyclists on this trail.",
    ],
    ("merger", "The act or process of merging two or more parts into a single unit."): [
        "The merger of two airlines created a single regional carrier.",
    ],
    ("merit", "A claim to commendation or a reward."): [
        "The committee awards scholarships solely on academic merit.",
    ],
    ("metric", "Of or relating to the metric system of measurement."): [
        "Most recipes here use metric units such as grams.",
    ],
    ("midst", "A place in the middle of something; may be used of a literal or"): [
        "A tiny island sits in the midst of the lake.",
    ],
    ("mobility", "The ability to move; capacity for movement."): [
        "Daily walks helped restore mobility in my injured knee.",
    ],
    ("moonlight", "The light reflected from the Moon, which seems to emanate from it."): [
        "We could see the path clearly in the moonlight.",
    ],
    ("mortar", "A mixture of lime or cement, sand and water used for bonding building"): [
        "Rain had washed the mortar from between the bricks.",
    ],
    ("mortgage", "A legal agreement in which a borrower pledges real property as"): [
        "We took out a mortgage to buy our first home.",
    ],
    ("multiply", "To increase the amount, degree or number of (something)."): [
        "A successful ad campaign could multiply our sales tenfold.",
    ],
    ("muscular", "Of, relating to, or connected with muscles."): [
        "Regular exercise helps maintain muscular strength as we age.",
    ],
    ("musical", "Of, belonging or relating to music, or to its performance or notation."): [
        "Can you read musical notation without playing an instrument?",
    ],
    ("navigation", "The theory, practice and technology of charting a course for a road"): [
        "Sailors once relied on the stars for navigation.",
    ],
    ("neglect", "To fail to care for or attend to something."): [
        "Don't neglect your teeth just because you're busy.",
    ],
    ("nicely", "Pleasantly; satisfactorily."): [
        "Your suggestions fit nicely into our revised plan.",
    ],
    ("niche", "A cavity, hollow, or recess, generally within the thickness of a"): [
        "A stone statue stood in a niche in the wall.",
    ],
    ("nominee", "A person named, or designated, by another, to any office, duty, or"): [
        "The president's nominee for the vacant judgeship appeared before the committee.",
    ],
    ("notable", "Worthy of note; remarkable; memorable; noted or distinguished."): [
        "Her most notable achievement was discovering a new species.",
    ],
    ("numerical", "Of or pertaining to numbers."): [
        "Please arrange the numbered tickets in ascending numerical order.",
    ],
    ("offence", "A crime or sin."): [
        "Dropping litter in a public park is an offence here.",
    ],
    ("offense", "A crime or sin."): [
        "Driving without a license is a criminal offense here.",
    ],
    ("olive", "Of a grayish green color, that of an unripe olive."): [
        "She wore an olive jacket with dark green buttons.",
    ],
    ("orchard", "A garden or an area of land for the cultivation of fruit or nut trees."): [
        "We picked apples in the orchard behind the farmhouse.",
    ],
    ("organizer", "A person who arranges the details of a public event."): [
        "The festival organizer arranged transport for all the performers.",
    ],
    ("outline", "To draw an outline of; to describe."): [
        "Could you outline the main steps in your proposal?",
    ],
    ("outrageous", "Violating morality or decency; provoking indignation or affront."): [
        "Charging families for emergency drinking water is outrageous.",
    ],
    ("paddle", "To propel something through water with a paddle, oar, hands, etc."): [
        "We learned to paddle a canoe across the lake.",
    ],
    ("pandemic", "Of a disease: epidemic over a wide geographical area and affecting a"): [
        "The study compared seasonal flu with pandemic influenza.",
    ],
    ("paradox", "An apparently self-contradictory statement, which can only be true if"): [
        "The paradox is that having more choices can make choosing harder.",
    ],
    ("parameter", "A value kept constant during an experiment, equation, calculation, or"): [
        "We kept one parameter constant throughout the experiment.",
    ],
    ("paramount", "Highest, supreme; also, chief, leading, pre-eminent."): [
        "Passenger safety remains our paramount concern during severe weather.",
    ],
    ("partisan", "An adherent to a party or faction."): [
        "A lifelong partisan, he defended his party at every debate.",
    ],
    ("partnership", "The state of being associated with a partner."): [
        "The bakery operates in partnership with a local farm.",
    ],
    ("passionate", "Given to strong feeling, sometimes romantic, sexual, or both."): [
        "Our new conductor is passionate about teaching children music.",
    ],
    ("pastoral", "Of or pertaining to shepherds or herders of other livestock."): [
        "The museum documents the pastoral traditions of local sheep herders.",
    ],
    ("peach", "Any tree of species Prunus persica, native to China and now widely"): [
        "The peach in our backyard blossomed early this year.",
    ],
    ("pearl", "A smooth lustrous round structure inside the shell of a clam or"): [
        "Inside the oyster lay a single round white pearl.",
    ],
    ("penetrate", "To enter into; to make way into the interior of; to pierce."): [
        "Very little sunlight can penetrate the dense forest canopy.",
    ],
    ("pentagon", "A polygon with five sides and five angles."): [
        "Each side of a regular pentagon has the same length.",
    ],
    ("persist", "To go on stubbornly or resolutely."): [
        "Despite repeated setbacks, we persist in our search for answers.",
    ],
    ("perspective", "A view, vista or outlook."): [
        "The rooftop terrace offers a different perspective on the harbor.",
    ],
    ("petty", "Having little or no importance."): [
        "We wasted an hour arguing over petty details.",
    ],
    ("phase", "A distinguishable part of a sequence or cycle occurring over time."): [
        "The final phase of construction begins next summer.",
    ],
    ("phenomenal", "Very remarkable; highly extraordinary; amazing."): [
        "The young pianist displayed phenomenal talent at her first concert.",
    ],
    ("philosophical", "Of, or pertaining to, philosophy."): [
        "We discussed the philosophical question of whether free will exists.",
    ],
    ("physiological", "Of, or relating to physiology."): [
        "Sweating is a normal physiological response to heat.",
    ],
    ("plague", "To harass, pester or annoy someone persistently or incessantly."): [
        "Software errors continue to plague users of the older version.",
    ],
    ("plausible", "Seemingly or apparently valid, likely, or acceptable; conceivably"): [
        "A power outage seemed a plausible explanation for the delay.",
    ],
    ("plunge", "To thrust into liquid, or into any penetrable substance; to immerse."): [
        "Plunge the cooked beans into cold water immediately.",
    ],
    ("pneumonia", "Inflammation of the lungs caused by viruses, bacteria or other"): [
        "A chest X-ray helped the doctor diagnose pneumonia.",
    ],
    ("politically", "In a political manner."): [
        "The mayor benefited politically from the popular tax cuts.",
    ],
    ("postpone", "To delay or put off an event, appointment, etc."): [
        "We decided to postpone the picnic until the rain stopped.",
    ],
    ("potentially", "In a manner showing much potential; with the possibility of happening"): [
        "A routine inspection uncovered a potentially serious electrical fault.",
    ],
    ("practitioner", "A person who practices a profession or art, especially law or"): [
        "Our general practitioner referred me to a heart specialist.",
    ],
    ("predecessor", "One who precedes; one who has preceded another in any state,"): [
        "The new director kept the team her predecessor had hired.",
    ],
    ("premise", "A proposition antecedently supposed or proved; something previously"): [
        "His argument rests on the premise that demand will rise.",
    ],
    ("presidential", "Pertaining to a president or presidency."): [
        "Both presidential candidates promised to reduce university fees.",
    ],
    ("preventive", "Preventing, hindering, or acting as an obstacle to."): [
        "Regular dental cleanings are an important form of preventive care.",
    ],
    ("privately", "In a private manner."): [
        "Could we discuss your test results privately after class?",
    ],
    ("privileged", "Having special privileges."): [
        "Only a privileged few had access to the private gardens.",
    ],
    ("procedural", "Related to procedure."): [
        "A procedural error forced the committee to repeat the vote.",
    ],
    ("procedure", "A particular method for performing a task."): [
        "What is the procedure for reporting a lost passport?",
    ],
    ("profoundly", "With depth, meaningfully."): [
        "The experience profoundly changed how I think about friendship.",
    ],
    ("proliferation", "The act of increasing, rising, or proliferating; augmentation,"): [
        "The proliferation of online stores has changed shopping habits.",
    ],
    ("prolific", "Fertile; producing offspring or fruit in abundance, applied to plants"): [
        "Our most prolific tomato plant produced sixty tomatoes last summer.",
    ],
    ("prominence", "The state of being prominent: widely known or eminent."): [
        "The singer rose to prominence after winning a national competition.",
    ],
    ("promptly", "Both soon and quickly."): [
        "The receptionist promptly sent a taxi to meet us.",
    ],
    ("proportional", "At a constant ratio (to). Two magnitudes (numbers) are said to be"): [
        "At a constant speed, distance is proportional to travel time.",
    ],
    ("proposition", "An idea, plan, or suggestion offered."): [
        "We accepted her proposition to share the cost of repairs.",
    ],
    ("proprietary", "Of or relating to property or ownership."): [
        "The contract protects the author's proprietary rights in the manuscript.",
    ],
    ("prosecute", "To start criminal proceedings against."): [
        "Authorities decided to prosecute the motorist for reckless driving.",
    ],
    ("province", "A region of the earth or of a continent; a district or country."): [
        "Heavy rain flooded villages across the northern province.",
    ],
    ("provincial", "Of or pertaining to a province."): [
        "The provincial government funds hospitals throughout the province.",
    ],
    ("psychiatrist", "A medical doctor specializing in psychiatry."): [
        "My psychiatrist reviewed my medication at our last appointment.",
    ],
    ("publicity", "Advertising or other activity designed to rouse public interest in"): [
        "The band played free concerts to generate publicity for its album.",
    ],
    ("query", "To question or call into doubt."): [
        "Several accountants began to query the accuracy of the figures.",
    ],
    ("quirky", "Given to quirks or idiosyncrasies; strange in a somewhat silly,"): [
        "Her quirky habit of naming every houseplant amused us.",
    ],
    ("quotation", "A fragment of a human expression that is repeated by somebody else,"): [
        "She opened her speech with a quotation from Shakespeare.",
    ],
    ("rainbow", "A multicoloured arch in the sky, produced by prismatic refraction of"): [
        "A rainbow stretched across the valley after the shower.",
    ],
    ("rally", "To collect one's vital powers or forces; to regain health or"): [
        "The patient began to rally after several difficult days.",
    ],
    ("reconcile", "To restore a friendly relationship; to bring back or return to"): [
        "Our aunt tried to reconcile the two feuding brothers.",
    ],
    ("recruit", "To enroll or enlist new members or potential employees on behalf of"): [
        "The choir hopes to recruit ten new members this autumn.",
    ],
    ("rectangular", "Having a shape like a rectangle."): [
        "A long rectangular table occupied most of the room.",
    ],
    ("redundant", "Superfluous; exceeding what is necessary (and therefore no longer"): [
        "The new database makes the second registration form redundant.",
    ],
    ("refuge", "A state of safety, protection or shelter."): [
        "Hikers sought refuge from the storm in an empty barn.",
    ],
    ("regulatory", "Of or pertaining to regulation."): [
        "The bank needs regulatory approval before opening new branches.",
    ],
    ("rejection", "The act of rejecting."): [
        "The board gave no reason for its rejection of our proposal.",
    ],
    ("remotely", "At a distance, far away."): [
        "I work remotely from a village hundreds of miles away.",
    ],
    ("replacement", "A person or thing that takes the place of another; a substitute."): [
        "The shop sent a replacement for my broken kettle.",
    ],
    ("resilience", "The mental ability to recover quickly from depression, illness or"): [
        "She showed remarkable resilience by returning to work after the setback.",
    ],
    ("restriction", "A regulation or limitation that restricts."): [
        "The city lifted its restriction on outdoor watering.",
    ],
    ("retention", "The act of retaining or something retained."): [
        "Flexible working hours have improved staff retention at our firm.",
    ],
    ("retrieve", "To regain or get back something."): [
        "I went back to retrieve my umbrella from the café.",
    ],
    ("revealing", "Informative; providing new information."): [
        "The interview was particularly revealing about her early career.",
    ],
    ("revenue", "The income returned by an investment."): [
        "Rental revenue from our investment property covers the mortgage.",
    ],
    ("reverse", "To turn something around so that it faces the opposite direction or"): [
        "Press this button to reverse the direction of the fan.",
    ],
    ("revival", "Renewed interest, performance, cultivation, or flourishing state of"): [
        "Young musicians have sparked a revival of traditional folk songs.",
    ],
    ("rhetoric", "The art of using language, especially public speaking, as a means to"): [
        "Studying rhetoric helped her persuade audiences during public debates.",
    ],
    ("ridge", "The line along which two sloping surfaces meet which diverge towards"): [
        "A row of tiles runs along the ridge of the roof.",
    ],
    ("rusty", "Marked or corroded by rust."): [
        "The rusty gate left orange stains on my hands.",
    ],
    ("ruthless", "Without pity or compassion; cruel, pitiless."): [
        "The ruthless landlord evicted families in the middle of winter.",
    ],
    ("salsa", "A spicy tomato sauce of Mexican origin, often including onions and"): [
        "We served tortilla chips with spicy homemade tomato salsa.",
    ],
    ("salty", "Tasting of salt."): [
        "The soup tasted too salty after I added bacon.",
    ],
    ("sandstone", "A sedimentary rock produced by the consolidation and compaction of"): [
        "The cliffs are made of layers of red sandstone.",
    ],
    ("sanitation", "The hygienic disposal or recycling of waste."): [
        "The village improved sanitation by installing a sewage system.",
    ],
    ("scarlet", "A brilliant red colour sometimes tinged with orange."): [
        "The leaves turned a brilliant shade of scarlet in October.",
    ],
    ("scheduled", "Planned; according to schedule (timetable)."): [
        "Our train arrived ten minutes before its scheduled departure.",
    ],
    ("screenplay", "A script for a movie or (less commonly) a television show."): [
        "She adapted her first novel into a screenplay.",
    ],
    ("secure", "To make safe; to relieve from apprehensions of, or exposure to,"): [
        "We need to secure the balcony before children visit.",
    ],
    ("segment", "A length of some object."): [
        "We replaced the damaged segment of the water pipe.",
    ],
    ("seismic", "Related to, or caused by an earthquake or other vibration of the"): [
        "Sensors recorded seismic waves from the earthquake within seconds.",
    ],
    ("senator", "A member, normally elected, in the house or chamber of a legislature"): [
        "Our senator introduced a bill to protect coastal wetlands.",
    ],
    ("sentimental", "Characterized by sentiment, sentimentality or excess emotion;"): [
        "I get sentimental whenever I hear our wedding song.",
    ],
    ("serial", "Having to do with or arranged in a series."): [
        "The magazine published the novel in serial form.",
    ],
    ("shipping", "The transportation of goods."): [
        "The price includes shipping from the warehouse to your door.",
    ],
    ("signal", "A sign made to give notice of some occurrence, command, or danger, or"): [
        "A green light was our signal to start recording.",
    ],
    ("simplicity", "The quality or state of being not complex, or of consisting of few"): [
        "The simplicity of the design makes repairs easy.",
    ],
    ("simultaneous", "Happening at the same moment."): [
        "Two simultaneous concerts forced fans to choose between their favorite bands.",
    ],
    ("sketch", "A rapidly executed freehand drawing that is not intended as a"): [
        "He drew a quick sketch of the bridge in pencil.",
    ],
    ("skilled", "Having or showing skill; skillful."): [
        "A skilled tailor can shorten these sleeves without disturbing the embroidery.",
    ],
    ("slack", "Lax; not tense; not firmly extended."): [
        "The rope hung slack between the two posts.",
    ],
    ("slight", "The act of ignoring or snubbing; a deliberate act of neglect or"): [
        "She took the deliberate omission of her name as a slight.",
    ],
    ("snail", "Any of very many animals (either hermaphroditic or"): [
        "A snail left a shiny trail across the pavement.",
    ],
    ("solar", "Of or pertaining to the sun; proceeding from the sun."): [
        "Thick clouds reduce the amount of solar energy reaching Earth.",
    ],
    ("sophisticated", "Of a person: having obtained worldly experience, and lacking naiveté;"): [
        "Years abroad had made him a sophisticated dinner companion.",
    ],
    ("sparkling", "Of an object, reflecting light as if giving off tiny sparks or"): [
        "Sunlight danced across the sparkling surface of the lake.",
    ],
    ("specimen", "An individual instance that represents a class; an example."): [
        "The museum displays a rare specimen of this butterfly species.",
    ],
    ("speculate", "To make an inference based on inconclusive evidence; to surmise or"): [
        "Without reliable data, we can only speculate about the cause.",
    ],
    ("splash", "To hit or agitate liquid so that part of it separates from the"): [
        "Please don't splash water on the clean towels.",
    ],
    ("sprint", "To run, cycle, etc. at top speed for a short period."): [
        "The runners usually sprint the final hundred metres.",
    ],
    ("stability", "The condition of being stable or in equilibrium, and thus resistant"): [
        "A wider base gives the lamp greater stability.",
    ],
    ("stain", "To discolor, as by spilling or other contact with a fluid or"): [
        "Red wine can permanently stain a white tablecloth.",
    ],
    ("starvation", "A condition of severe suffering due to a lack of nutrition."): [
        "The stranded animals faced starvation when their food ran out.",
    ],
    ("stern", "Having a hardness and severity of nature or manner."): [
        "The librarian gave the noisy students a stern look.",
    ],
    ("strait", "A narrow channel of water connecting two larger bodies of water."): [
        "A narrow strait connects the two inland seas.",
    ],
    ("strand", "An individual length of any fine, string-like substance."): [
        "A single strand of hair lay on the pillow.",
    ],
    ("stretching", "The act by which something is stretched."): [
        "Gentle stretching of the fabric helps remove wrinkles.",
    ],
    ("strive", "To try to achieve a result; to make strenuous effort; to try"): [
        "Our volunteers strive to make every guest feel welcome.",
    ],
    ("stroke", "An act of hitting; a blow, a hit."): [
        "A single stroke of the hammer flattened the metal.",
    ],
    ("structural", "Of, relating to, or having structure."): [
        "Engineers found structural damage in two supporting columns.",
    ],
    ("succession", "An act of following in sequence."): [
        "A succession of storms delayed our departure by three days.",
    ],
    ("suppress", "To put an end to, especially with force, to crush, do away with; to"): [
        "The government tried to suppress protests by arresting the organizers.",
    ],
    ("surge", "To rush, flood, or increase suddenly."): [
        "Ticket sales usually surge when the lineup is announced.",
    ],
    ("surveillance", "Close observation of an individual or group; person or persons under"): [
        "Police kept the suspect under surveillance for several weeks.",
    ],
    ("suspension", "A temporary or conditional delay, interruption or discontinuation."): [
        "The storm forced a temporary suspension of ferry services.",
    ],
    ("synthesis", "The formation of something complex or coherent by combining simpler"): [
        "The report presents a synthesis of findings from ten studies.",
    ],
    ("tactic", "A maneuver, or action calculated to achieve some end."): [
        "Offering free samples was a clever tactic to attract customers.",
    ],
    ("tactical", "Of or relating to tactics."): [
        "The coach made a tactical substitution to strengthen the midfield.",
    ],
    ("tease", "To poke fun at, either cruelly or affectionately in a playful way."): [
        "My cousins still tease me about my childhood haircut.",
    ],
    ("temptation", "Something attractive, tempting or seductive; an inducement,"): [
        "The chocolate cake in the fridge was a constant temptation.",
    ],
    ("terrifying", "Frightening or intimidating."): [
        "Getting trapped in the elevator was a terrifying experience.",
    ],
    ("therapist", "Someone who provides therapy, usually professionally."): [
        "My physical therapist recommended exercises to improve my balance.",
    ],
    ("therapy", "Attempted remediation of a health problem following a diagnosis,"): [
        "After his stroke, Dad started speech therapy in March.",
    ],
    ("thesis", "A proposition or statement supported by arguments."): [
        "The author supports her thesis with evidence from court records.",
    ],
    ("thrill", "A trembling or quivering, especially one caused by emotion; a frisson."): [
        "A thrill of excitement ran down my spine.",
    ],
    ("thrilling", "Causing a feeling of sudden excitement."): [
        "A last-minute goal gave the match a thrilling finish.",
    ],
    ("trace", "To follow the trail of."): [
        "We could trace the fox by its tracks in the snow.",
    ],
    ("tract", "An area or expanse."): [
        "The family donated a large tract of forest to the park.",
    ],
    ("trainer", "A person who trains another; a coach."): [
        "My trainer showed me how to improve my running posture.",
    ],
    ("transition", "The process of change from one form, state, style or place to another."): [
        "Flexible hours eased my transition from college to work.",
    ],
    ("trauma", "Any injury to the body of a living thing."): [
        "The cyclist suffered head trauma in the fall.",
    ],
    ("triangle", "A polygon with three sides and three angles."): [
        "Draw a triangle with three sides of equal length.",
    ],
    ("trivial", "Ignorable; of little significance or value."): [
        "A trivial spelling mistake delayed the entire application.",
    ],
    ("troop", "A collection of people; a number; a multitude (in general)."): [
        "A troop of children crowded around the ice cream van.",
    ],
    ("tuition", "The training or instruction provided by a teacher or tutor."): [
        "Beginners receive individual tuition from an experienced piano teacher.",
    ],
    ("tunnel", "An underground or underwater passage."): [
        "Our train passed through a tunnel beneath the river.",
    ],
    ("twitch", "To perform a twitch; spasm."): [
        "My eyelid sometimes starts to twitch when I'm tired.",
    ],
    ("ultimate", "Final; last in a series."): [
        "The ultimate stage of the race ends in Paris.",
    ],
    ("ultimately", "In the end; finally."): [
        "We considered several venues but ultimately chose the library.",
    ],
    ("unauthorized", "Without official authorization."): [
        "The museum prohibits unauthorized photography of its collections.",
    ],
    ("unchanged", "Not changed or altered; remaining in an original state."): [
        "The ticket price has remained unchanged for five years.",
    ],
    ("underestimate", "To estimate too low; to perceive (someone or something) as having a"): [
        "People often underestimate the time needed to pack.",
    ],
    ("unfamiliar", "Strange, not familiar."): [
        "The streets looked unfamiliar in the early morning fog.",
    ],
    ("unlimited", "Limitless or without bounds; unrestricted."): [
        "This pass gives you unlimited travel on local buses.",
    ],
    ("unpopular", "Lacking popularity."): [
        "The new parking fees proved unpopular with local shoppers.",
    ],
    ("unreasonable", "Not reasonable; going beyond what could be expected or asked for."): [
        "Expecting a reply at midnight seems unreasonable to me.",
    ],
    ("usher", "To guide people to their seats."): [
        "Volunteers will usher guests to their seats before the ceremony.",
    ],
    ("utility", "The state or condition of being useful; usefulness."): [
        "Poor battery life limits the utility of this device.",
    ],
    ("utilization", "The act of using something."): [
        "Shared scheduling improved utilization of the hospital's operating rooms.",
    ],
    ("utter", "Sometimes preceded by forth, out, etc.: to produce (a cry, speech, or"): [
        "He was too startled to utter a single word.",
    ],
    ("vacant", "Not occupied; empty."): [
        "We found two vacant seats near the window.",
    ],
    ("variation", "The act of varying; a partial change in the form, position, state, or"): [
        "The chef tried a slight variation on the traditional recipe.",
    ],
    ("ventilation", "The replacement of stale or noxious air with fresh."): [
        "Open both windows to improve ventilation in the classroom.",
    ],
    ("venture", "To undertake a risky or daring journey."): [
        "Few hikers venture beyond the last marked trail.",
    ],
    ("versatile", "Capable of doing many things competently."): [
        "A versatile musician, Ana plays drums, piano and violin.",
    ],
    ("veteran", "A person with long experience of a particular activity."): [
        "A veteran of twelve campaigns managed the election team.",
    ],
    ("victorious", "Being the winner in a contest, struggle, war, etc."): [
        "The victorious team carried the trophy around the stadium.",
    ],
    ("villa", "A house, often larger and more expensive than average, in the"): [
        "We rented a spacious villa overlooking the vineyards.",
    ],
    ("virtue", "An attribute of a personality (a \"personality trait\") which"): [
        "Patience is a virtue I admire in a teacher.",
    ],
    ("vitamin", "Any of a specific group of organic compounds essential in small"): [
        "Citrus fruits are a good source of vitamin C.",
    ],
    ("vocational", "That provides a special skill rather than academic knowledge."): [
        "The college offers vocational training in plumbing and carpentry.",
    ],
    ("voter", "Someone who votes or is entitled to vote."): [
        "Each registered voter received a polling card by mail.",
    ],
    ("waterfront", "The land alongside a body of water."): [
        "Cafés and shops line the waterfront near the ferry terminal.",
    ],
    ("weaken", "To make weaker or less strong."): [
        "Years of exposure to moisture can weaken wooden beams.",
    ],
    ("whisky", "Alternative form of whiskey, an alcoholic liquor distilled from"): [
        "He poured a little Scotch whisky into his glass.",
    ],
    ("winding", "Sinuous, turning, or twisting in form."): [
        "A narrow winding road leads up to the village.",
    ],
    ("withdraw", "To draw or pull (something) away or back from its original position"): [
        "The turtle can withdraw its head into its shell.",
    ],
    ("withdrawal", "Receiving from someone's care what one has earlier entrusted to them."): [
        "My bank charges a fee for each cash withdrawal.",
    ],
    ("withdrawn", "Introverted; not inclined to interact with other people."): [
        "After changing schools, he became withdrawn and rarely spoke to classmates.",
    ],
    ("worrying", "Inducing worry."): [
        "The sudden drop in attendance is particularly worrying.",
    ],
    ("wound", "An injury, such as a cut, stab, or tear, to a (usually external) part"): [
        "The nurse cleaned the wound on my knee.",
    ],
}

# Retain the botanical reading after the fruit became the default.
OTHER_READINGS = {
    ("mango", "Any of species Mangifera indica of tropical Asian fruit trees."): [
        "The mango outside our kitchen window finally bore fruit.",
    ],
}

EXAMPLES = {**EVIDENCE_EXAMPLES, **READING_EXAMPLES, **OTHER_READINGS}

_BY_WORD = {}
for (word, fragment), lines in (READING_EXAMPLES | OTHER_READINGS).items():
    _BY_WORD.setdefault(word, []).append((fragment, lines))


def add_reading_examples(word, sense):
    """Attach display-only sentences to their specific gloss before pagination of examples."""
    for fragment, lines in _BY_WORD.get(word, ()):
        if fragment in sense["definition"]:
            for line in lines:
                if line not in sense["examples"]:
                    sense["examples"].append(line)
                    sense["exampleSources"][line] = "editorial"
