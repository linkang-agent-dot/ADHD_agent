"""Read source event receiver fields and same-object components; no runtime compatibility guesses."""
import json,sys
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
scope={r['id'] for r in read(D/'范围与进度.json')['records'] if not r.get('delegated_to') and not r['qualified']}
records=[]
for row in read(D/'后半原prefab动态审计.json')['records']:
 scripts=[s for s in row.get('original_attached_scripts',[]) if s['class']=='GameEventReceiver']
 if row['id'] not in scope or not scripts:continue
 env=UnityPy.load(row['source_path']);objects={o.path_id:o for o in env.objects}
 for script in scripts:
  obj=objects[int(script['path_id'])];t=obj.read_typetree();go=objects[t['m_GameObject']['m_PathID']].read_typetree()
  same=[objects[c['component']['m_PathID']] for c in go['m_Component']]
  records.append(dict(id=row['id'],name=row['name'],original_source=row['source_path'],original_source_sha256=row['source_sha256'],script=script,serialized_tree=t,game_object=go['m_Name'],activeSelf=go['m_IsActive'],same_object_component_types=[o.type.name for o in same],same_object_animators=[dict(path_id=str(o.path_id),enabled=o.read_typetree()['m_Enabled'],controller=o.read_typetree()['m_Controller']) for o in same if o.type.name=='Animator']))
p=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/原脚本证据/世界事件原字段.json');p.write_text(json.dumps(dict(records=records,source_mutated=False,runtime_not_implemented=True),ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(records,ensure_ascii=False)[:8000])
