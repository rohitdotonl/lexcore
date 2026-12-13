"""Fixed descriptions with acceptable answers. Keep misses visible in the report."""
import os
from lexcore import LexCore

# An engineering diagnostic. Some prompts have further valid alternatives.
PROMPTS = """
a place to keep money|bank,safe
a place to borrow books|library
a place where bread is made|bakery
a place where trains stop|station,train station,railway station
a place where planes take off and land|airport,airfield,aerodrome
a place where paintings are displayed|gallery,art gallery,museum
a place to sleep|bed,bedroom,berth,accommodation,lodging
a place where sick people are treated|hospital,clinic
a place where animals are kept for people to see|zoo,menagerie
a place where dead people are buried|cemetery,graveyard,burial ground
a person who collects stamps|philatelist,stamp collector
someone who repairs shoes|cobbler,shoemaker
someone who writes poems|poet
a person who writes books|author,writer
someone who studies stars|astronomer,astrophysicist
a person who looks after teeth|dentist
a person who makes furniture from wood|carpenter,cabinetmaker,woodworker
someone who flies a plane|pilot,aviator
someone who cannot read or write|illiterate
a person who speaks several languages|polyglot,multilingual
fear of heights|acrophobia
fear of enclosed spaces|claustrophobia
fear of spiders|arachnophobia
fear of water|aquaphobia,hydrophobia
fear of flying|aviophobia,aerophobia
strong desire to travel|wanderlust,itchy feet
deep sadness|sorrow,grief,melancholy,misery,despair
feeling of longing for the past|nostalgia
feeling of having seen something before|déjà vu,deja vu
feeling of relief after danger|relief
study of birds|ornithology
study of insects|entomology
study of the mind|psychology
study of plants|botany
study of earthquakes|seismology
study of the origin of words|etymology
study of human societies|sociology,anthropology
study of living things|biology
study of weather|meteorology
study of fossils|palaeontology,paleontology
instrument for measuring temperature|thermometer
instrument for measuring air pressure|barometer
instrument for measuring speed|speedometer
instrument for seeing distant objects|telescope,binoculars
instrument for measuring time|clock,watch,chronometer,timepiece,timer
tool for cutting paper|scissors,knife,paper cutter
a book of maps|atlas
a book of synonyms|thesaurus
a book of words and their meanings|dictionary,lexicon
a small portable timepiece|watch
government by the people|democracy
government by a king or queen|monarchy
government by a small group|oligarchy
an animal that eats plants|herbivore
an animal that eats meat|carnivore
an animal that eats both plants and meat|omnivore
a large grey animal with a trunk|elephant
a large gray animal with a trunk|elephant
a bird that cannot fly|flightless bird,penguin,ostrich,emu,kiwi
a word with the opposite meaning|antonym
""".strip()


# Additional check, written after development without inspecting the results.
CHECK = """
a place where prisoners are kept|prison,jail,gaol
a place where monks live|monastery,abbey
a place where coins are made|mint
a place where ships are repaired|shipyard,dockyard,dry dock
a place where fish are kept|aquarium,fish tank,fishpond
a person who writes plays|playwright,dramatist
a person who studies the past|historian,archaeologist,archeologist
someone who cuts hair|barber,hairdresser,hairstylist
a person who designs buildings|architect
a person who makes or repairs clothes|tailor,dressmaker,seamstress
the study of languages|linguistics,philology
study of animals|zoology
study of the sea|oceanography,oceanology
study of numbers|mathematics,arithmetic,number theory
study of the earth|geology,geography,earth science
instrument for measuring rainfall|rain gauge,pluviometer,raingauge
instrument for measuring wind speed|anemometer
instrument for measuring angles|protractor,goniometer,sextant
a book about someone's life|biography,memoir
a collection of poems|anthology,poetry collection
fear of open spaces|agoraphobia
fear of snakes|ophidiophobia,ophiophobia
fear of the dark|nyctophobia,achluophobia
a word with the same meaning|synonym
a word that reads the same backwards|palindrome
a person who walks in their sleep|sleepwalker,somnambulist
a person who travels on foot|pedestrian,walker,hiker
a person who studies the weather|meteorologist
an animal that is active at night|nocturnal animal,nocturnal
a person who lives alone|hermit,recluse,solitary
""".strip()


# Frozen before scoring the first person-role refinement.
ROLES = """
a person who repairs cars|mechanic,car mechanic,auto mechanic,motor mechanic
someone who makes bread|baker
a person who studies rocks|geologist,petrologist
a person who studies plants|botanist
a person who keeps bees|beekeeper,apiarist,bee keeper
someone who takes photographs|photographer
someone who flies aircraft|pilot,aviator
a person who makes statues|sculptor
someone who treats sick animals|vet,veterinarian,veterinary surgeon
someone who makes pots|potter,ceramist
someone who repairs pipes|plumber
a person who builds houses|builder,housebuilder,house builder,carpenter
someone who writes music|composer,songwriter
a person who directs an orchestra|conductor
a person who makes jewellery|jeweller,jeweler,goldsmith
a person who makes jewelry|jeweller,jeweler,goldsmith
someone who repairs watches|watchmaker,horologist
someone who looks after a garden|gardener,groundskeeper
a person who writes for a newspaper|journalist,reporter,columnist
a person who makes hats|hatter,milliner
a person who cannot see|blind person,blind,blind man
someone who collects coins|numismatist,coin collector
a person who designs clothes|designer,fashion designer,dressmaker
a person who translates books|translator
someone who plays the piano|pianist,piano player
someone who sells flowers|florist,flower seller
a person who makes maps|cartographer,mapmaker,map maker
a person who studies the ocean|oceanographer,oceanologist,marine scientist
someone who fits electrical wiring|electrician
a person who writes novels|novelist,author,writer
""".strip()


def cases(prompts=PROMPTS):
    for row in prompts.splitlines():
        clue, answers = row.split("|")
        yield clue, set(answers.split(","))


def audit(engine, prompts=PROMPTS):
    first = five = total = 0
    for clue, valid in cases(prompts):
        words = [r["word"] for r in engine.reverse(clue, limit=5)["results"]]
        total += 1
        first += bool(valid.intersection(words[:1]))
        five += bool(valid.intersection(words))
        if not valid.intersection(words[:1]):
            print(clue, "=>", words)
    return total, first, five


if __name__ == "__main__":
    with LexCore() as engine:
        total, first, five = audit(engine)
        extra, top, included = audit(engine, CHECK)
        roles, matched, reachable = audit(engine, ROLES)
        previews = [hit for clue, _ in cases() for hit in engine.reverse(clue, limit=5)["results"]]
        consistent = 0
        for hit in previews:
            groups = engine.lookup(hit["word"], context=hit["definition"]).get("groups", [])
            consistent += bool(groups and groups[0]["pos"] == hit["pos"])
        print(f"Preview part of speech retained {consistent}/{len(previews)}")
        line = f"Reverse search ({engine.data_profile}) — first {first}/{total}, top five {five}/{total}, extra prompts first {top}/{extra}, top five {included}/{extra}, roles first {matched}/{roles}, top five {reachable}/{roles}"
        print(line)
        if path := os.getenv("GITHUB_STEP_SUMMARY"):
            with open(path, "a") as output:
                print(line, file=output)
