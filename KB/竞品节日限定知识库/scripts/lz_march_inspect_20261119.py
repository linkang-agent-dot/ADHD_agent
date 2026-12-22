import json
from pathlib import Path
R=Path(__file__).resolve().parent.parent
C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\lastz')
def brief(p):
 d=json.loads(p.read_text(encoding='utf-8'));print('\nFILE',p,'TYPE',type(d).__name__)
 if isinstance(d,dict):
  print('KEYS',list(d))
  for k,v in d.items():
   if isinstance(v,list):print(k,'LEN',len(v),'FIRST',json.dumps(v[:1],ensure_ascii=False)[:2600])
 else:print(json.dumps(d[:1],ensure_ascii=False)[:2600])
d=json.loads((C/'march_motion/native_20261119/inventory.json').read_text(encoding='utf-8'))
for row in d['records']:
 if row['id'] in ['40005','40006','40007']:print('S4',json.dumps(row['source_row'],ensure_ascii=False))
 if row['id']=='50002':
  for c in row['components']:
   if c['type']=='TrailRenderer':print('TRAIL',c['path'],json.dumps(c['data'],ensure_ascii=False))
