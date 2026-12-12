import json,sqlite3,re,zlib,sys
from collections import defaultdict
db=sqlite3.connect(sys.argv[1])
db.execute('create table combinations(key text primary key, words text) without rowid')
phrases=defaultdict(lambda:defaultdict(list))
links=defaultdict(list)
for filename,col,pos in [('idioms','idiom','idiom'),('phrasal-verbs','phrasal_verb','phrasal'),('collocations','collocation','collocation')]:
    source=json.load(open(filename+'.json'))
    assert 'CC BY 4.0' in source['license']
    for r in source['data']:
        word=r[col].lower().replace('’',"'").strip()
        if not re.fullmatch(r"[^\W\d_]+(?:[-' ][^\W\d_]+)*",word) or ' ' not in word: continue
        gloss=r['meaning'].strip()
        gloss=gloss[0].upper()+gloss[1:].rstrip('.')+'.'
        tags=[v for v in [r.get('register'),r.get('type')] if v and v!='neutral']
        sense=dict(definition=gloss,examples=[r['example']],tags=tags,inflection=False,
                   synonyms=[x.strip() for x in r.get('synonyms','').split(';') if x.strip()],antonyms=[])
        if sense not in phrases[word][pos]: phrases[word][pos].append(sense)
        if pos=='collocation':
            for w in {r['headword'],word.split()[0],word.split()[-1]}-{'a','an','the','of','to','in','on','for','up','with','at'}:
                if word not in links[w]: links[w].append(word)
for word,groups in phrases.items():
    for pos,senses in groups.items():
        entry=dict(pos=pos,senses=senses,sounds={},recordings={},commonLemmas=[],etymology='',lemmaOnly=False)
        db.execute('insert into entries values(?,?,?)',(word,word,zlib.compress(json.dumps(entry).encode())))
    db.execute('insert or ignore into usage_hints values(?,?)',(word,next(iter(groups))))
for word,values in links.items():
    db.execute('insert into combinations values(?,?)',(word,json.dumps(values)))
db.commit()
print(len(phrases),len(links),db.execute("select count(distinct key) from entries where instr(key,' ')>0").fetchone())
