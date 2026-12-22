from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib,json,shutil
from prestige_runtime_20261120 import OWNER,SESSION,ROOT,MAIN
assert json.loads(OWNER.read_text(encoding='utf-8-sig'))['current_owner']==SESSION
assert not (ROOT/'file-baseline.json').exists()
previous=ROOT.parent/'runtime/file-baseline.json';paths=set(json.loads(previous.read_text(encoding='utf-8')))
for rel in ['server/GameServer/bin/Debug/net8.0','server/MapServer/bin/Debug/net8.0','server/Resource/Hotfix/Debug']:
    d=MAIN/rel;assert d.is_dir()
    paths.update(p.relative_to(MAIN).as_posix() for p in d.rglob('*') if p.is_file() and not any(x.lower() in ['logs','crashreports'] for x in p.relative_to(d).parts))
def save(rel):
    p=MAIN/rel;item={'exists':p.exists()}
    if p.exists():
        data=p.read_bytes();dest=ROOT/'original'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
        item.update(sha256=hashlib.sha256(data).hexdigest(),size=len(data))
    return rel,item
with ThreadPoolExecutor(max_workers=8) as pool:manifest=dict(pool.map(save,sorted(paths)))
(ROOT/'file-baseline.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print('Fresh baseline backed up',len(manifest),'bytes',sum(x.get('size',0) for x in manifest.values()))
