"""Bind original serialized VisualEffect fields and transform paths for one claimed source batch."""
import argparse,hashlib,json,sys
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--revision',required=True);a=ap.parse_args();assert a.revision.replace('_','').isalnum()
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=E/'批量303'/('前段Visibility_'+a.revision)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
c=read(A/('认领_前段Visibility_'+a.revision+'.json'));assert c['family']=='effects'
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
profiles={r['id']:r for r in read(B/'原根与闭包/十根原生渲染输入预检.json')['records']};rows=[]
for r in c['records']:
 sid=r['id'];f=Path(r['source_profile']);assert sha(f)==r['source_profile_sha256'];sp=read(f);root=B/'原根与闭包/roots'/(sid+'.unity3d');assert sha(root)==sp['source_sha256']
 env=UnityPy.load(str(root));found=[o for o in env.objects if o.type.name=='GameObject' and str(o.path_id)==str(profiles[sid]['root_game_object_path_id'])];assert len(found)==1;objects=found[0].assets_file.objects
 transforms={o.path_id:o.read_typetree() for o in objects.values() if o.type.name=='Transform'};go_to_tr={t['m_GameObject']['m_PathID']:pid for pid,t in transforms.items()};roottr=go_to_tr[found[0].path_id]
 def path_of(gid):
  pid=go_to_tr[gid];t=transforms[pid];name=objects[gid].read_typetree()['m_Name']
  if pid==roottr:return name+'(Clone)'
  assert t['m_Father']['m_FileID']==0
  return path_of(transforms[t['m_Father']['m_PathID']]['m_GameObject']['m_PathID'])+'/'+name
 effects=[]
 for s in r['other_scripts']:
  if s['class']=='RendererSortingLayerModifier':continue
  assert s['class'] in ['ParticleVisualEffect','SimpleVisualEffect'];fields=s['source_fields'];assert fields['m_GameObject']['m_FileID']==0
  ex={'path':path_of(fields['m_GameObject']['m_PathID']),'className':'NexgenDragon.'+s['class']}
  for k in ['duration','delay','simulateStartTime','speed','offset','rotation','scale']:ex[k]=fields[k]
  for k in ['autoPlay','autoDisable','autoDelete','updateLoopingOnAwake','loopingOnAwake']:assert fields[k] in (0,1,False,True);ex[k]=bool(fields[k])
  effects.append(ex)
 assert len(effects)==r['effect_count'] and profiles[sid]['component_counts']['MonoBehaviour']==r['night_count']+r['sorter_count']+len(effects)
 rows.append({'id':sid,'original_effects':effects,'source_profile':str(f),'source_profile_sha256':sha(f),'root_sha256':sha(root),'original_fields_unchanged':True,'added_Unity_lifecycle_or_forced_Play':False,'method':'Existing original ARM64 VisualEffect/Simple/Particle player branch from V7; no new runtime behavior.'})
p=B/'原VisualEffect字段绑定.json';assert not p.exists();p.write_text(json.dumps({'records':rows,'qualified_count':0,'source_modified':False},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'bindings':str(p),'ids':c['ids'],'effects':sum(len(r['original_effects']) for r in rows)},ensure_ascii=False))
