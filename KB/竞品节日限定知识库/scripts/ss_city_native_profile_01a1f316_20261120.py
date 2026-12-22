"""Profile the selected original roots for render setup; no source mutation or media qualification."""
import json,sys,hashlib
from pathlib import Path
from collections import Counter
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
sys.stdout.reconfigure(encoding='utf-8')
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
plan=read(O/'十根与依赖下载计划_原生组件10.json');records=[]
for row in plan['selected_roots']:
 p=O/'roots'/(row['id']+'.unity3d');env=UnityPy.load(str(p));objects=list(env.objects);counts=Counter(o.type.name for o in objects);systems=[];renderers=[];animators=[];transforms=[]
 assert not counts['MonoBehaviour']
 byid={o.path_id:o for o in objects};ab=next(o for o in objects if o.type.name=='AssetBundle');bindings=[v for k,v in ab.read_typetree()['m_Container'] if k==row['resource_key']];assert len(bindings)==1 and bindings[0]['asset']['m_FileID']==0
 rootgo=bindings[0]['asset']['m_PathID'];transform_trees={o.path_id:o.read_typetree() for o in objects if o.type.name=='Transform'};roottransforms=[pid for pid,t in transform_trees.items() if t['m_GameObject']['m_PathID']==rootgo];assert len(roottransforms)==1
 todo=roottransforms[:];gids=set();paths={};attached=Counter()
 while todo:
  pid=todo.pop();t=transform_trees[pid];gid=t['m_GameObject']['m_PathID'];assert gid not in gids;gids.add(gid)
  go=byid[gid].read_typetree();attached.update(byid[c['component']['m_PathID']].type.name for c in go['m_Component']);todo.extend(c['m_PathID'] for c in t['m_Children'])
 for obj in objects:
  if obj.type.name not in ('ParticleSystem','SpriteRenderer','ParticleSystemRenderer','MeshRenderer','SkinnedMeshRenderer','Animator','Transform'):continue
  t=obj.read_typetree();base={'path_id':str(obj.path_id),'type':obj.type.name,'game_object':t['m_GameObject']}
  if t['m_GameObject']['m_FileID']!=0 or t['m_GameObject']['m_PathID'] not in gids:continue
  if obj.type.name=='ParticleSystem':
   systems.append(dict(base,**{k:t[k] for k in ('lengthInSec','simulationSpeed','looping','prewarm','playOnAwake','startDelay','stopAction','cullingMode')},startLifetime=t['InitialModule']['startLifetime'],emission=t['EmissionModule']['enabled'],maxParticles=t['InitialModule']['maxNumParticles'],trails_enabled=t['TrailModule']['enabled']))
  elif obj.type.name=='Animator':animators.append(dict(base,tree=t))
  elif obj.type.name=='Transform':transforms.append(dict(base,tree=t))
  else:renderers.append(dict(base,**{k:v for k,v in t.items() if k in ('m_Enabled','m_Materials','m_SortingLayerID','m_SortingLayer','m_SortingOrder','m_Sprite','m_Color','m_RenderMode','m_TrailMaterial')}))
 records.append({'id':row['id'],'resource_key':row['resource_key'],'root_game_object_path_id':str(rootgo),'root_transform':transform_trees[roottransforms[0]],'root_hierarchy_game_objects':len(gids),'source_path':str(p),'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bundle_component_counts':dict(counts),'component_counts':dict(attached),'systems':systems,'renderers':renderers,'animators':animators,'transforms':transforms,'external_files':[{'serialized_file':str(f.name),'externals':[{'path':e.path,'type':e.type,'guid':e.guid.hex() if isinstance(e.guid,bytes) else str(e.guid)} for e in f.externals]} for f in {o.assets_file for o in objects}],'GIF_count':0,'ready':False})
out=O/'十根原生渲染输入预检.json';out.write_text(json.dumps({'selected_ids':plan['selected_ids'],'records':records,'source_unity':'2022.3.62f2','original_activeColorSpace':0,'camera_status':'original world camera not found in cached source; UI camera is not world-camera proof','source_scripts_removed':False,'scope':'Static original-root render inputs only, not captured media.'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'evidence':str(out),'roots':[{'id':r['id'],'PS':len(r['systems']),'Animator':len(r['animators']),'PS_duration_range':[min(s['lengthInSec'] for s in r['systems']),max(s['lengthInSec'] for s in r['systems'])],'external_count':sum(len(f['externals']) for f in r['external_files'])} for r in records]},ensure_ascii=False))
