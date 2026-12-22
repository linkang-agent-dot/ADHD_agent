import json
from pathlib import Path
from gallery_external_media import sha
A=Path(__file__).resolve().parent.parent/'美术资产';E=A/'网页验收_媒体缓存迁移_20261120';F=A/'网页全站回归_20261120_0058'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
targets={p:sha(p) for p in load(E/'inspection.json')['targets']};runtime={}
paths=[F/'native-local/verification.json',F/'native-online/online-verification.json',F/'abc-local/verification.json',F/'abc-online/online-verification.json',F/'delta-local/verification.json',F/'delta-online/online-verification.json',E/'local/verification.json',E/'online/verification.json']
for p in paths:
 d=load(p);assert d['result']=='PASS',p
 for view in d['views']:
  assert all(view['tested_targets'].get(k)==v for k,v in targets.items()),(p,view['view'])
  runtime[view['view']]={**view,'tested_targets':targets,'receipt':str(p)}
g=load(E/'gui-evidence.json');g.update(targets=targets,runtime=list(runtime.values()),build={'status':'not_applicable','reason':'Storage-only relocation; HTML/source bytes and public URLs unchanged, all media SHA and local/online runtime freshly verified.'});(E/'gui-evidence.json').write_text(json.dumps(g,ensure_ascii=False,indent=2),encoding='utf-8')
r=load(A/'图库媒体缓存迁移_无删除_20261120.json');r['runtime_proofs']=[{'path':str(p),'sha256':sha(p)} for p in paths];r['gui_manifest']=str(E/'gui-evidence.json');r['gui_views']=len(runtime);r['phase']='RUNTIME_PASS_GUI_PENDING';(A/'图库媒体缓存迁移_无删除_20261120.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'RUNTIME_PASS_GUI_PENDING','proofs':len(paths),'views':len(runtime)},ensure_ascii=False))
