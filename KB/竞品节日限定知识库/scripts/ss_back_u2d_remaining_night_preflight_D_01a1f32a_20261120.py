"""Read exact remaining U2D roots' original Night fields and activation before staging; no native job or source mutation."""
from pathlib import Path
from datetime import datetime
import json,sys,hashlib
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import UnityPy
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/U2D10');D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ids=['29200810','29200811','29201126','29201134','29201160'];script_path=E/'原脚本闭包_U2D仅字段待方法.json';original={r['id']:r for r in rd(script_path)['records']};graph={r['id']:r for r in rd(E/'十根原对象引用闭包.json')['records']};rows=[]
for sid in ids:
 s=original[sid];p=Path(s['original_root_path']);assert sha(p)==s['original_root_sha256'];env=UnityPy.load(str(p));objects={o.path_id:o for o in env.objects};ab=next(o for o in objects.values() if o.type.name=='AssetBundle');binding=[v for k,v in ab.read_typetree()['m_Container'] if k==graph[sid]['resource_key']];assert len(binding)==1;gid=binding[0]['asset']['m_PathID'];trans={o.path_id:o.read_typetree() for o in objects.values() if o.type.name=='Transform'};root=next(pid for pid,t in trans.items() if t['m_GameObject']['m_PathID']==gid);todo=[(root,True)];active={}
 while todo:
  pid,parent=todo.pop();t=trans[pid];goid=t['m_GameObject']['m_PathID'];g=objects[goid].read_typetree();value=parent and bool(g['m_IsActive']);active[goid]=value;todo.extend((c['m_PathID'],value) for c in t['m_Children'])
 nights=[]
 for entry in s['original_scripts']:
  if entry['class']!='NightElement':continue
  obj=objects[int(entry['path_id'])];t=obj.read_typetree();assert t['m_GameObject']['m_PathID'] in active
  supported=t['type'] in (0,2147483647) and not any(t[k]['m_PathID'] for k in ['inAnim','inSprite','inLight']) and not t['inAmbientIntensity'] and not t['inBloom']
  nights.append(dict(path_id=str(obj.path_id),game_object_name=entry['game_object_name'],activeInHierarchy=active[t['m_GameObject']['m_PathID']],m_Enabled=bool(t['m_Enabled']),supported_visibility_fields=supported,original_tree=t))
 rows.append(dict(id=sid,source=str(p),source_sha256=sha(p),Night_count=len(nights),active_Night_count=sum(n['activeInHierarchy'] and n['m_Enabled'] for n in nights),all_source_fields_supported=all(n['supported_visibility_fields'] for n in nights),original_Night_nodes=nights,native_tested=False,qualified=False))
out=D/'U2D14/剩余五根原Night预检.json';proof=dict(at=datetime.now().astimezone().isoformat(),source_script_closure=str(script_path),source_script_closure_sha256=sha(script_path),records=rows,source_mutated=False,AWM_jobs=0,new_A_B_C=[0,0,0]);out.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(dict(proof=str(out),roots=[{k:r[k] for k in ['id','Night_count','active_Night_count','all_source_fields_supported']} for r in rows]),ensure_ascii=False))
