"""Read exact source PPtr0 mesh-material slots; do not fill, remove or alter them."""
import json,sys,hashlib
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));audit=read(D/'后半原prefab动态审计.json');records=[]
for r in audit['records']:
 if r['id'] not in {'29201292','29201053'}:continue
 env=UnityPy.load(r['source_path']);objs={o.path_id:o for o in env.objects};trs={pid:o.read_typetree() for pid,o in objs.items() if o.type.name=='Transform'};gos={pid:o.read_typetree() for pid,o in objs.items() if o.type.name=='GameObject'};rootgo=int(r['root_game_object_path_id']);root=next(pid for pid,t in trs.items() if t['m_GameObject']['m_PathID']==rootgo);paths={}
 def walk(pid,path):
  t=trs[pid];gid=t['m_GameObject']['m_PathID'];p=(path+'/' if path else '')+gos[gid]['m_Name'];paths[gid]=p
  for c in t['m_Children']:assert c['m_FileID']==0;walk(c['m_PathID'],p)
 walk(root,'');slots=[]
 for obj in objs.values():
  if obj.type.name not in {'MeshRenderer','SkinnedMeshRenderer'}:continue
  t=obj.read_typetree();gid=t['m_GameObject']['m_PathID']
  if gid not in paths:continue
  for i,ref in enumerate(t['m_Materials']):
   if not ref['m_PathID']:slots.append({'path':paths[gid],'renderer_type':obj.type.name,'renderer_path_id':str(obj.path_id),'slot':i,'original_PPtr':ref,'original_renderer_enabled':t.get('m_Enabled'),'original_GameObject_activeSelf':gos[gid]['m_IsActive'],'key':paths[gid]+' | slot='+str(i)})
 records.append({'id':r['id'],'source':r['source_path'],'source_sha256':r['source_sha256'],'root_name':gos[rootgo]['m_Name'],'original_null_mesh_material_slots':slots,'source_assets_changed':False,'new_qualification_count':0})
p=D/'SS两根原网格空材质槽_只读证据.json';assert not p.exists();p.write_text(json.dumps({'records':records,'scope':'Source PPtr0 only. Never replace material or disable renderer. Native source-as-is preview still needs visual acceptance.'},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'proof':str(p),'records':[{'id':r['id'],'slots':r['original_null_mesh_material_slots']} for r in records]},ensure_ascii=False))
