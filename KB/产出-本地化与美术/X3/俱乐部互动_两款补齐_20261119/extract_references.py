import json,subprocess,re,hashlib
from pathlib import Path
R=Path(__file__).parent;REF=R/'references';REF.mkdir(exist_ok=True)
j=json.loads((R/'intake_sources.json').read_text(encoding='utf-8'));repo=r'E:\x3p-wt-club-two-skins-df-20261119';sha=j['df'];args=['git','-C',repo]
paths={}
for x in j['skins']:
 sid=x['row']['ID']
 if sid in ['103603','101705']:
  for kind in ['fullbody','entrance']:paths[x[kind]['paths'][0]['path']]=sid+'_'+kind+Path(x[kind]['paths'][0]['path']).suffix
for group,sid in [('1036','103602'),('1036','0'),('1017','101703'),('1017','101704')]:
 p=f'client/Assets/Res/Video/HeroClubVideo/RoleF{group}_{sid}_idle_sbs.mp4';paths[p]=Path(p).name
blobs={p:subprocess.check_output(args+['show',sha+':'+p]) for p in paths}
lfs=[p for p,raw in blobs.items() if raw.startswith(b'version https://git-lfs')]
if lfs:subprocess.run(args+['lfs','fetch','--include='+','.join(lfs),'--exclude=','origin','dev_festival'],check=True)
media=Path(re.search(r'^LocalMediaDir=(.+)$',subprocess.check_output(args+['lfs','env']).decode(),re.M)[1].strip());result=[]
for p,name in paths.items():
 raw=blobs[p]
 if p in lfs:
  oid=re.search(rb'oid sha256:(\w+)',raw)[1].decode();raw=(media/oid[:2]/oid[2:4]/oid).read_bytes();assert hashlib.sha256(raw).hexdigest()==oid
 out=REF/name;out.write_bytes(raw);result.append({'source':p,'path':str(out),'size':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
(R/'reference_manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
for x in result:print(x['path'],x['size'])

