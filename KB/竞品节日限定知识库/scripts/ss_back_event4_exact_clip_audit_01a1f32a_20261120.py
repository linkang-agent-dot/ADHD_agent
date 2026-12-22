"""Exact reachable clip events and binding-type inventory, not whole-bundle event counts."""
import json,sys,hashlib,struct
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');O=E/'GameEvent4'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
logical=read(O/'原逻辑依赖已解包.json')['records'];bycab={n['name'].lower():r for r in logical for n in r['nodes'] if n['flags']&4};records=[]
for row in read(O/'十根原对象引用闭包.json')['records']:
 clips=[]
 for c in row['original_clips']:
  src=bycab[c['cab']];env=UnityPy.load(src['path']);af=next(o.assets_file for o in env.objects if str(o.assets_file.name).lower()==c['cab']);obj=af.objects[int(c['path_id'])];t=obj.read_typetree();bindings=t.get('m_ClipBindingConstant',{}).get('genericBindings',[])
  clips.append(dict(name=t['m_Name'],source_bundle=src['path'],source_bundle_sha256=src['sha256'],path_id=c['path_id'],events=t.get('m_Events',[]),binding_shape=list(bindings[0]) if bindings else [],mono_bindings=[b for b in bindings if b.get('typeID')==114 or b.get('typeId')==114],binding_types=sorted({b.get('typeID',b.get('typeId',-1)) for b in bindings})))
 records.append(dict(id=row['id'],clips=clips,exact_event_count=sum(len(c['events']) for c in clips),exact_mono_binding_count=sum(len(c['mono_bindings']) for c in clips)))
p=O/'精确引用片段事件与绑定审计.json';p.write_text(json.dumps(dict(records=records,source_mutated=False),ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([dict(id=r['id'],events=r['exact_event_count'],mono_bindings=r['exact_mono_binding_count'],bindings=[dict(name=c['name'],types=c['binding_types'],shape=c['binding_shape']) for c in r['clips']]) for r in records],ensure_ascii=False))
