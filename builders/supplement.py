"""Build supplemental data. Run on a fresh packed.db, never on the installed file."""
import bz2, gzip, json, re, sqlite3, zlib, sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

def key(w):
    w = ' '.join(w.casefold().replace('’', "'").split())
    return w if len(w)<=80 and re.fullmatch(r"[^\W\d_]+(?:[ '-][^\W\d_]+)*", w) else ''

def pack(obj):
    return zlib.compress(json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode(),3)

def shorten(s):
    return ' '.join(s.split())

def parse_wn():
    with gzip.open('wn.gz') as f:
        tree=ET.iterparse(f,events=('start','end'))
        root=None
        for event,e in tree:
            if event=='start' and e.tag=='Lexicon':
                root=e
            if event=='end' and e.tag in ('LexicalEntry','Synset'):
                yield e
                root.clear()

db=sqlite3.connect(sys.argv[1])
db.executescript("""
PRAGMA journal_mode=OFF;
PRAGMA synchronous=OFF;
PRAGMA cache_size=-60000;
PRAGMA temp_store=FILE;
CREATE TABLE supplements(key TEXT PRIMARY KEY, data BLOB) WITHOUT ROWID;
CREATE TEMP TABLE wn(word, pos, syn, family);
CREATE TEMP TABLE defs(syn PRIMARY KEY, gloss, examples) WITHOUT ROWID;
CREATE TEMP TABLE simple(word, pos, gloss, examples);
CREATE TEMP TABLE corpus(word,sentence);
""")
for e in parse_wn():
    if e.tag=='LexicalEntry':
        lemma=e.find('Lemma')
        word=key(lemma.get('writtenForm'))
        if not word: continue
        pos={'n':'noun','a':'adj','s':'adj','v':'verb','r':'adv'}.get(lemma.get('partOfSpeech'))
        if not pos: continue
        for sense in e.findall('Sense'):
            family=[key(r.get('target').split('__')[0].removeprefix('oewn-').replace('_',' ')) for r in sense.findall('SenseRelation') if r.get('relType')=='derivation']
            db.execute('insert into wn values(?,?,?,?)',(word,pos,sense.get('synset'),json.dumps(family)))
    else:
        db.execute('insert into defs values(?,?,?)',(e.get('id'),e.findtext("Definition"),json.dumps([t.text for t in e.findall("Example") if t.text])))
for obj in map(json.loads,open('simple.jsonl')):
    word=key(obj['word'])
    if not word or obj['pos']=='name': continue
    for sense in obj.get('senses',[]):
        if sense.get('form_of') or not sense.get('glosses'): continue
        text=shorten(sense['glosses'][-1])
        if not 6<len(text)<350 or text.endswith(':'): continue
        ex=[shorten(t['text']) for t in sense.get('examples',[]) if t.get('text')]
        db.execute('insert into simple values(?,?,?,?)',(word,obj['pos'],text,json.dumps(ex[:8])))
with bz2.open('cc0.bz2','rt') as lines:
    for line in lines:
        text=line.split('\t')[2].strip()
        if not 25<=len(text)<=100 or not text.endswith(('.','?','!')) or not text[0].isupper(): continue
        for term in set(re.findall(r"\b[a-z]{5,}\b",text)):
            db.execute('insert into corpus values(?,?)',(term,text))
db.executescript("""
CREATE INDEX w ON wn(word);
CREATE INDEX syn ON wn(syn);
CREATE INDEX s ON simple(word);
CREATE INDEX c ON corpus(word);
""")
pairs=defaultdict(list)
for row in json.load(open('pairs.json'))['data']:
    pairs[row['pair']].append(row)
notes={}
for rows in pairs.values():
    if len(rows)!=2: continue
    terms=[key(r['word']) for r in rows]
    if not all(terms): continue
    assert not any(set('<>[]&') & set(r['example']+r['meaning']+r['word']) for r in rows)
    note=' '.join('['+r['word'].capitalize()+'] means “'+r['meaning'].rstrip('.')+'.”' for r in rows)
    examples=[re.sub(r"\b"+re.escape(r['word'])+r"\b",r"[\g<0>]",r['example'],count=1,flags=re.I) for r in rows]
    for i,term in enumerate(terms):
        notes.setdefault(term,dict(word=terms[1-i],terms=terms,note=note,examples=examples))
def supplemental(word):
    items=[]
    for pos,gloss,examples in db.execute('select pos,gloss,examples from simple where word=? order by rowid',(word,)):
        items.append(['simple',pos,gloss,json.loads(examples),[],[]])
    for pos,syn,family,gloss,examples in db.execute('select pos,wn.syn,family,gloss,examples from wn join defs using(syn) where word=? order by wn.rowid',(word,)):
        if not gloss: continue
        siblings=[w for (w,) in db.execute('select word from wn where syn=?',(syn,)) if w!=word]
        ex=[x for x in json.loads(examples) if re.search(r'\b'+re.escape(word)+r'\b',x,re.I)]
        items.append(['wn',pos,gloss,ex,siblings[:7],[w for w in json.loads(family) if w and w!=word]])
    return items
def extra_entry(word,items):
    groups=defaultdict(list)
    for source,pos,definition,examples,syn,family in items:
        if source=='wn':
            definition=definition[0].upper()+definition[1:]
            if not definition.endswith(('.','!','?')): definition+='.'
        groups[pos].append(dict(definition=definition,examples=examples,tags=[],synonyms=syn,antonyms=[],inflection=False))
    for pos,senses in groups.items():
        entry=dict(pos=pos,senses=senses,sounds={},recordings={},commonLemmas=[],etymology='',lemmaOnly=False)
        db.execute('insert into entries values(?,?,?)',(word,word,pack(entry)))
count=0
for (word,) in db.execute('select word from wn union select word from simple order by 1'):
    if not word: continue
    items=supplemental(word)
    if not items: continue
    if not db.execute('select 1 from entries where key=?',(word,)).fetchone():
        if ' ' not in word: continue
        extra_entry(word,items)
        count+=1
        continue
    corpus=[x for (x,) in db.execute('select sentence from corpus where word=? limit 12',(word,))]
    db.execute('insert into supplements values(?,?)',(word,pack([items,corpus,notes.get(word)])))
db.execute('pragma user_version=2')
db.execute('analyze')
db.commit()
print('multiword',count,'supplements',db.execute('select count(*) from supplements').fetchone())
