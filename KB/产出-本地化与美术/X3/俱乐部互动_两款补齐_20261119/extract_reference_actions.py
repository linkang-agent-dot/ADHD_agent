import subprocess,json,re,hashlib
from pathlib import Path
R=Path(__file__).parent;O=R/'reference_actions';O.mkdir(exist_ok=True);repo=r'E:\x3p-wt-club-two-skins-df-20261119';args=['git','-C',repo];sha=json.loads((R/'intake_sources.json').read_text(encoding='utf-8'))['df'];acts=['greet','idle','reject','touch_head_low','touch_head_high','touch_hand_low','touch_hand_high','touch_body_low','touch_body_high'];paths=[]
for hero,skin in [('1036','103602'),('1017','101704')]:
 for a in acts:paths.append(f'client/Assets/Res/Video/HeroClubVideo/RoleF{hero}_{skin}_{a}_sbs.mp4')
 paths.append(f'client/Assets/Res/UI/Spirits/Club/images/mask/RoleF{hero}_{skin}_mask.png')
raws={p:subprocess.check_output(args+['show',sha+':'+p]) for p in paths};lf=[p for p,b in raws.items() if b.startswith(b'version https://git-lfs')]
subprocess.run(args+['lfs','fetch','--include='+','.join(lf),'--exclude=','origin','dev_festival'],check=True)
media=Path(re.search(r'^LocalMediaDir=(.+)$',subprocess.check_output(args+['lfs','env']).decode(),re.M)[1].strip());manifest=[]
for p,raw in raws.items():
 if p in lf:
  oid=re.search(rb'oid sha256:(\w+)',raw)[1].decode();raw=(media/oid[:2]/oid[2:4]/oid).read_bytes();assert hashlib.sha256(raw).hexdigest()==oid
 out=O/Path(p).name;out.write_bytes(raw);manifest.append({'git_path':p,'source_sha':sha,'path':str(out),'sha256':hashlib.sha256(raw).hexdigest()})
(R/'reference_actions_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8');print('existing reference files frozen',len(manifest))
