import sqlite3,zlib
db=sqlite3.connect('file:packed.db?mode=ro',uri=True)
db.execute("attach database 'file:old.db?mode=ro' as old")
assert db.execute('PRAGMA main.integrity_check').fetchone()==('ok',)
db.create_function('unpack',1,lambda x:zlib.decompress(x).decode())
for table in ['usage_hints','forms']:
 assert not db.execute(f'select * from old.{table} except select * from main.{table} limit 1').fetchone()
assert not db.execute('select 1 from old.entries o left join main.entries e on e.rowid=o.rowid where e.key is null or o.key!=e.key or o.word!=e.word or o.entry!=unpack(e.entry) limit 1').fetchone()
print('Integrity check and lossless base comparison passed')
