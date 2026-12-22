from resources import *
import hashlib
for t in targets:
 w=wt(t)
 guids=set(); links=set()
 for p in assets:
  f=w/p
  if p.endswith('.meta'):
   guids.add(re.search(rb'^guid: (\w+)',f.read_bytes(),re.M)[1]);continue
  assert p+'.meta' in assets,p
  if p.endswith(('.mat','.prefab','.controller','.asset','.anim')):
   links.update(re.findall(rb'guid: (\w+)',f.read_bytes()))
 videos=[p for p in assets if p.endswith('.mp4')]
 for p,blob in blobs(df,videos).items():
  assert hashlib.sha256((w/p).read_bytes()).hexdigest().encode() in blob,p
 for p in [p for p in assets if 'ItemIcons' in p and p.endswith('.meta')]:
  guid=re.search(rb'^guid: (\w+)',(w/p).read_bytes(),re.M)[1]
  assert guid in (w/atlas).read_bytes()
 print(t,len(guids),len(links),len(videos),'other refs',len(links-guids),flush=True)
 print('unresolved within batch',sorted(links-guids)[:12])
 for p in mono:
  if p.endswith('.cs'):assert b'XmasCannon' not in (w/p).read_bytes()
 print('ok',flush=True)
