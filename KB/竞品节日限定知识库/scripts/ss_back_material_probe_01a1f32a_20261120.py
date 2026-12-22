"""Read original renderer/material/mesh slots and clip PPtr curves for a failed SS root."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);ap.add_argument('--node',required=True);a=ap.parse_args();E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');O=E/'脚本8';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));logical=read(O/'原逻辑依赖已解包.json')['records'];bycab={}
for r in logical:
 for n in r['nodes']:
  if n['flags']&4:bycab[n['name'].lower()]=r
cache={}
def load(cab):
 if cab not in cache:
  env=UnityPy.load(bycab[cab]['path']);cache[cab]=(env,next(o.assets_file for o in env.objects if str(o.assets_file.name).lower()==cab))
 return cache[cab][1]
def resolve(obj,ptr):
 if not ptr['m_PathID']:return None
 af=obj.assets_file;cab=str(af.name).lower()
 if ptr['m_FileID']:cab=af.externals[ptr['m_FileID']-1].path.replace('\\','/').split('/')[-1].lower();af=load(cab)
 return af.objects[ptr['m_PathID']]
graph=next(r for r in read(O/'十根原对象引用闭包.json')['records'] if r['id']==a.id);root=next(r for r in read(O/'取源计划.json')['selected_roots'] if r['id']==a.id);row=next(r for r in logical if r['catalog']['id']==root['bundle']['id']);cab=next(n['name'].lower() for n in row['nodes'] if n['flags']&4);af=load(cab);objects=list(af.objects.values());gos={o.path_id:o.read_typetree() for o in objects if o.type.name=='GameObject'};records=[]
for obj in objects:
 if obj.type.name not in ('MeshRenderer','SkinnedMeshRenderer','ParticleSystemRenderer','SpriteRenderer'):continue
 tree=obj.read_typetree();go=gos.get(tree['m_GameObject']['m_PathID'])
 if not go or go['m_Name']!=a.node:continue
 mats=[]
 for ptr in tree['m_Materials']:
  m=resolve(obj,ptr);info={'PPtr':ptr,'is_original_null':m is None}
  if m:
   t=m.read_typetree();s=resolve(m,t['m_Shader']);st=s.read_typetree() if s else {};info.update(name=t.get('m_Name'),shader_PPtr=t['m_Shader'],shader_name=st.get('m_ParsedForm',{}).get('m_Name'),shader_platforms=st.get('platforms'),material_source_bundle=bycab[str(m.assets_file.name).lower()]['path'])
  mats.append(info)
 components=[]
 for c in go['m_Component']:
  o=af.objects[c['component']['m_PathID']]
  if o.type.name in ('ParticleSystem','MeshFilter'):
   t=o.read_typetree();components.append({'type':o.type.name,'tree':t if o.type.name=='MeshFilter' else {k:t.get(k) for k in ('playOnAwake','looping','lengthInSec','TrailModule','EmissionModule')}})
 mesh=resolve(obj,tree['m_Mesh']) if 'm_Mesh' in tree else None;mt=mesh.read_typetree() if mesh else {};records.append({'renderer_path_id':str(obj.path_id),'type':obj.type.name,'go_name':go['m_Name'],'activeSelf':go.get('m_IsActive'),'renderer_enabled':tree.get('m_Enabled'),'render_mode':tree.get('m_RenderMode'),'mesh_PPtr':tree.get('m_Mesh'),'mesh_exists':mesh is not None,'mesh_name':mt.get('m_Name'),'mesh_submeshes':mt.get('m_SubMeshes'),'mesh_vertex_count':mt.get('m_VertexData',{}).get('m_VertexCount'),'materials':mats,'same_go_components':components})
curves=[]
for c in graph['original_clips']:
 obj=load(c['cab']).objects[int(c['path_id'])];t=obj.read_typetree();curves.append({'clip':c['name'],'PPtr_curves':t.get('m_PPtrCurves',[]),'events':t.get('m_Events',[])})
result={'id':a.id,'node':a.node,'renderers':records,'original_clip_reference_curves':curves,'source_mutated':False};out=E/'原材质诊断'/(a.id+'.json');out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False)[:10500])
