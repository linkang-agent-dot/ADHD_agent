from objects import *
from night import *
d=B/'trial/2026-12-17';h=get(d/'snapshot.json')['sha'];t=tree(h)
for p,b in blobs({p:k for p,k in t.items() if p.endswith('.cs') and ('MonsterMonopoly' in p or '/XmasCannon/' in p) and '/Scripts/UI/' in p}):
 matches=[(i,x.strip()[:160]) for i,x in enumerate(b.decode('utf-8-sig').splitlines(),1) if re.search(r'VideoClip|Download.*(Video|Media)|MediaPlaybackUrlResolver|\.clip\b|SkipVideo|videoClips|PrepareVideo',x,re.I) and not re.search(r'http|token|secret',x,re.I)]
 if matches:
  print(p.split('/')[-1],len(matches))
  for i,x in matches[:8]:print(i,x)

