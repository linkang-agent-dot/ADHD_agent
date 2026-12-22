"""Read cached SS original data only; record camera/settings evidence without downloading an APK."""
import sys,json,hashlib
from pathlib import Path
from collections import Counter
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
sys.stdout.reconfigure(encoding='utf-8')
B=Path('D:/gamelab_cache/State_of_Survival/source_trace_20261117');E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120/来源证据')
p=B/'data.unity3d';env=UnityPy.load(str(p));rows=[];containers=[];failures=[];contexts=[];camera_scripts=[];pipeline=[];mono_examined=0
files={str(o.assets_file.name).lower():o.assets_file for o in env.objects}
def local_ref(obj,ref):
 return obj.assets_file.objects.get(ref['m_PathID']) if ref['m_FileID']==0 else None
def any_ref(obj,ref):
 if ref['m_FileID']==0:return local_ref(obj,ref)
 path=obj.assets_file.externals[ref['m_FileID']-1].path.replace('\\','/').split('/')[-1].lower()
 f=files.get(path);return f.objects.get(ref['m_PathID']) if f is not None else None
def mono_identity(obj):
 tree=obj.read_typetree(check_read=False);s=any_ref(obj,tree['m_Script']);assert s is not None and s.type.name=='MonoScript'
 return {'path_id':str(obj.path_id),'file':str(obj.assets_file.name),'base_header_only':True,'custom_fields_not_decoded':True,'header':tree,'script':s.read_typetree()}
def hierarchy(obj):
 result=[];seen=set()
 while obj is not None and obj.path_id not in seen:
  seen.add(obj.path_id);tree=obj.read_typetree();go=local_ref(obj,tree['m_GameObject']);name=go.read_typetree()['m_Name'] if go else '?'
  result.append({'name':name,'path_id':str(obj.path_id),'file':str(obj.assets_file.name),'transform':tree});obj=local_ref(obj,tree['m_Father'])
 return result
for obj in env.objects:
 if obj.type.name in ('Camera','PlayerSettings','TagManager','GraphicsSettings','RenderSettings'):
  try:
   tree=obj.read_typetree();rows.append({'type':obj.type.name,'file':str(obj.assets_file.name),'path_id':str(obj.path_id),'tree':tree})
   if obj.type.name=='GraphicsSettings':
    target=any_ref(obj,tree['m_CustomRenderPipeline']);assert target is not None;pipeline.append(mono_identity(target))
   if obj.type.name=='Camera':
    go=local_ref(obj,tree['m_GameObject']);gt=go.read_typetree();transforms=[local_ref(go,r['component']) for r in gt['m_Component']];transforms=[o for o in transforms if o is not None and o.type.name in ('Transform','RectTransform')]
    contexts.append({'camera_path_id':str(obj.path_id),'game_object':gt,'hierarchy':[hierarchy(t) for t in transforms]})
  except Exception as exc:failures.append({'type':obj.type.name,'error':str(exc)[:250]})
 if obj.type.name=='AssetBundle':
  try:containers.extend([{'key':k,'binding':v} for k,v in obj.read_typetree()['m_Container'] if any(t in k.lower() for t in ('main_camera','world_map_camera','kingdom_camera'))])
  except Exception as exc:failures.append({'type':'AssetBundle','error':str(exc)[:250]})
 if obj.type.name=='ResourceManager':
  tree=obj.read_typetree();containers.extend([{'key':k,'binding':v,'file':str(obj.assets_file.name)} for k,v in tree['m_Container'] if any(t in k.lower() for t in ('main_camera','world_map_camera','kingdom_camera'))])
 if obj.type.name=='MonoBehaviour':
  try:
   identity=mono_identity(obj);cls=identity['script']['m_ClassName'];mono_examined+=1
   if cls in ('KingdomCamera','KingdomCameraData','KingdomCameraDataOrthographic','KingdomCameraDataPerspective','WorldMapCamera','DressUpPreview','SimpleKingdomCameraBillboard'):
    camera_scripts.append(dict(identity,original_class=cls))
  except Exception as exc:
   failures.append({'type':'MonoBehaviour_identity_only','file':str(obj.assets_file.name),'path_id':str(obj.path_id),'error':str(exc)[:250]})
counts=Counter(o.type.name for o in env.objects)
proof={'source':str(p),'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'object_counts':dict(counts),'camera_and_settings':rows,'camera_contexts':contexts,'camera_scripts':camera_scripts,'pipeline_identity':pipeline,'mono_identity_examined':mono_examined,'camera_container_matches':containers,'errors':failures,'scope':'Original cached game data only; MonoBehaviour base headers identify scripts but do not decode custom fields; no installed game, new APK download, or rendering claim.'}
E.mkdir(parents=True,exist_ok=True);out=E/'原包摄像机与PlayerSettings.json';out.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'evidence':str(out),'counts':dict(counts),'camera_and_settings':[(r['type'],r['path_id']) for r in rows],'containers':containers,'errors':failures},ensure_ascii=False))
