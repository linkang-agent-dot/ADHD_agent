"""Read only the six reclaimed exact prefab subtrees; write fresh source evidence on D."""
import sys,json,hashlib,collections
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8');sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import UnityPy
B=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a')
U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120')
O=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/bulk004接回_2003/六根原prefab动态审计.json')
assert not O.exists()
scope=json.loads((B/'范围与进度.json').read_text(encoding='utf-8-sig'))
ids=scope['bulk004_pending_reclaimed_ids'];records=[]
for sid in ids:
 own=next(r for r in scope['records'] if r['id']==sid);key=own['resource_key'];p=U/'批量303/批004/roots'/(sid+'.unity3d')
 assert p.is_file();env=UnityPy.load(str(p));objects={o.path_id:o for o in env.objects}
 ab=next(o for o in objects.values() if o.type.name=='AssetBundle').read_typetree()
 matches=[v for k,v in ab['m_Container'] if k==key];assert len(matches)==1
 ptr=matches[0]['asset'];assert ptr['m_FileID']==0;goid=ptr['m_PathID']
 trs={pid:o.read_typetree() for pid,o in objects.items() if o.type.name in ('Transform','RectTransform')}
 roots=[pid for pid,t in trs.items() if t['m_GameObject']['m_PathID']==goid];assert len(roots)==1
 todo=[(roots[0],'')];seen=set();counts=collections.Counter();dynamic=[];scripts=[]
 while todo:
  tid,parent=todo.pop();assert tid not in seen;seen.add(tid);t=trs[tid];go=objects[t['m_GameObject']['m_PathID']].read_typetree();path=parent+'/'+go['m_Name']
  for c in go['m_Component']:
   ptr=c['component'];assert ptr['m_FileID']==0;o=objects[ptr['m_PathID']];kind=o.type.name;counts[kind]+=1
   if kind in ('ParticleSystem','Animator','Animation'):
    q=o.read_typetree();dynamic.append(dict(component=kind,path=path,path_id=str(o.path_id),original_enabled=q.get('m_Enabled'),original_playOnAwake=q.get('playOnAwake'),original_looping=q.get('looping')))
   elif kind=='MonoBehaviour':scripts.append(dict(path=path,path_id=str(o.path_id),script=o.read_typetree()['m_Script']))
  todo.extend((c['m_PathID'],path) for c in t['m_Children'])
 assert dynamic
 evidence=f"原资源精确容器键 {key} 的根Transform子树：{counts['ParticleSystem']} ParticleSystem、{counts['Animator']} Animator、{counts['Animation']} Animation；组件路径和PathID逐项留档。"
 records.append(dict(id=sid,resource_key=key,source_path=str(p),source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),root_game_object_path_id=str(goid),component_counts=dict(counts),dynamic_components=dynamic,original_attached_scripts=scripts,has_dynamic=True,dynamic_verdict='有动态',dynamic_evidence=evidence,source_mutated=False))
O.write_text(json.dumps(dict(records=records,dynamic_count=len(records),static_count=0,unknown_count=0,media_qualification_not_implied=True),ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(path=str(O),records=[dict(id=r['id'],counts=r['component_counts'],scripts=len(r['original_attached_scripts'])) for r in records]),ensure_ascii=False))
