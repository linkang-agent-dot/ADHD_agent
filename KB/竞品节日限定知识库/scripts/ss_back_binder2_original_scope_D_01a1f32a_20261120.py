"""Resolve exact original MeshBinder roots' script types/activation; archive why the event-free Mecanim host cannot be assumed sufficient."""
import json,sys,hashlib
from pathlib import Path
from datetime import datetime
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import UnityPy
B=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a');E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
bycab={};cache={}
for p in [U/'批量303/全部原逻辑源.json',E/'U2D10/原逻辑依赖已解包.json',E/'GameEvent4/原逻辑依赖已解包.json']:
 for r in rd(p)['records']:
  for n in r.get('nodes',[]):
   cab=n['name'].lower()
   if cab.startswith('cab-') and not cab.endswith(('.ress','.resource')):
    assert cab not in bycab or bycab[cab]['sha256']==r['sha256'];bycab[cab]=r
def load(cab):
 if cab not in cache:
  row=bycab[cab];p=Path(row['path']);assert sha(p)==row['sha256'];env=UnityPy.load(str(p));af=next(o.assets_file for o in env.objects if str(o.assets_file.name).lower()==cab);cache[cab]=(env,af)
 return cache[cab][1]
rows=[]
for source in rd(B/'后半原prefab动态审计.json')['records']:
 if source['id'] not in ['29200848','29200849']:continue
 p=Path(source['source_path']);assert sha(p)==source['source_sha256'];env=UnityPy.load(str(p));objects={o.path_id:o for o in env.objects};af=next(o.assets_file for o in env.objects if o.type.name=='AssetBundle');cab=str(af.name).lower();bycab[cab]=dict(path=str(p),sha256=sha(p));cache[cab]=(env,af)
 trans={o.path_id:o.read_typetree() for o in objects.values() if o.type.name=='Transform'};root=next(pid for pid,t in trans.items() if t['m_GameObject']['m_PathID']==int(source['root_game_object_path_id']));todo=[(root,True,[])];active={};paths={}
 while todo:
  pid,parent,path=todo.pop();t=trans[pid];gid=t['m_GameObject']['m_PathID'];g=objects[gid].read_typetree();state=parent and bool(g['m_IsActive']);active[gid]=state;paths[gid]=path+[g['m_Name']];todo.extend((c['m_PathID'],state,paths[gid]) for c in t['m_Children'])
 scripts=[]
 for entry in source['original_attached_scripts']:
  obj=objects[int(entry['path_id'])];t=obj.read_typetree();gid=t['m_GameObject']['m_PathID'];ref=t['m_Script'];target=cab if not ref['m_FileID'] else af.externals[ref['m_FileID']-1].path.replace('\\','/').split('/')[-1].lower();r=dict(original_component_path_id=str(obj.path_id),path='/'.join(paths[gid]),activeInHierarchy=active[gid],enabled=bool(t['m_Enabled']),original_tree=t,original_script_ref=ref,external_cab=target)
  if target in bycab:
   f=load(target);script=f.objects[ref['m_PathID']];assert script.type.name=='MonoScript';r.update(original_MonoScript=script.read_typetree(),original_script_bundle=bycab[target]['path'],original_script_bundle_sha256=bycab[target]['sha256'],type_resolved=True)
  else:r.update(type_resolved=False,unresolved_reason='Exact CAB absent from verified local source indexes; do not guess type or install a shim')
  scripts.append(r)
 rows.append(dict(id=source['id'],source_original_prefab=str(p),source_original_prefab_sha256=sha(p),scripts=scripts,active_GameEventReceiver_type1=sum(r['activeInHierarchy'] and r['enabled'] and r['original_tree'].get('_type')==1 for r in scripts),qualified=False,native_eligible_under_R11_type0=False))
calls=E/'原脚本证据/世界事件_原调用链.json';selected=[r for r in rd(calls)['records'] if r['type']=='GameEventReceiver' and any(k in r['signature'] for k in ['CreateGameAnimator',' Awake(',' Update(',' LateUpdate('])]
native=E/'原脚本证据/世界事件_原ARM64.txt';text=native.read_text(encoding='utf-8');assert '85fa5b0: cmp w8, #1' in text and '85fa5f4: bl #0x85f7d44' in text
out=D/'MeshBinder2原源补证';out.mkdir(exist_ok=True);proof=dict(at=datetime.now().astimezone().isoformat(),records=rows,original_native_calls=selected,original_call_evidence=str(calls),original_call_evidence_sha256=sha(calls),original_ARM64=str(native),original_ARM64_sha256=sha(native),type1_branch_evidence='CreateGameAnimator VA0x85fa52c reads _type; cmp1 goes0x85fa5dc then calls GameAnimatorMeshAnimator ctor0x85f7d44. Both exact roots have source active type1 receivers; do not change type1 to0 or treat it as inactive U2D.',source_mutated=False,new_A_B_C=[0,0,0],AWM_jobs=0)
(out/'原脚本类型与激活.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(dict(proof=str(out/'原脚本类型与激活.json'),roots=[dict(id=r['id'],active_type1=r['active_GameEventReceiver_type1'],scripts=[dict(type=s.get('original_MonoScript',{}).get('m_ClassName'),active=s['activeInHierarchy'],resolved=s['type_resolved']) for s in r['scripts']]) for r in rows]),ensure_ascii=False))
