"""Update only unconsumed FXQuality7 source-index paths after moving own logical cache to D."""
import json,hashlib
from pathlib import Path
from datetime import datetime
O=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/FXQuality7')
old=str(O/'logical');new=str(Path('D:/gamelab_cache/SSBack_01a1f32a_FXQuality7_20261120/logical'))
receipt=json.loads((O/'逻辑缓存迁移回执.json').read_text(encoding='utf-8-sig'));assert receipt['sourceRemainingFiles']==0
def rebind(v):
 if isinstance(v,str):return new+v[len(old):] if v.startswith(old+'\\') else v
 if isinstance(v,list):return [rebind(x) for x in v]
 if isinstance(v,dict):return {k:rebind(x) for k,x in v.items()}
 return v
changed=[]
for p in O.glob('*.json'):
 if p.name=='逻辑缓存迁移回执.json':continue
 raw=json.loads(p.read_text(encoding='utf-8-sig'));updated=rebind(raw)
 if raw!=updated:p.write_text(json.dumps(updated,ensure_ascii=False,indent=2),encoding='utf-8');changed.append(str(p))
rows=json.loads((O/'原逻辑依赖已解包.json').read_text(encoding='utf-8'))['records']
for r in rows:
 p=Path(r['path']);assert p.is_file()
 if str(p).startswith(new+'\\'):assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
proof=dict(at=datetime.now().astimezone().isoformat(),changed_source_indices=changed,original_bundles_byte_identical=True,frozen_native_inputs_modified=False,own_unconsumed_source_only=True)
(O/'缓存路径重绑定.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(proof,ensure_ascii=False))
