"""Resolve all native PS transforms, mesh dependencies and material branches.

Preparation only. It does not claim ParticleSystem simulation or a finished GIF.
"""
import json,hashlib
from collections import Counter
from lz_march_native_20261119 import CACHE,OUT,Source,write
from UnityPy.helpers.MeshHelper import MeshHandler

def main():
 inv=json.loads((CACHE/'inventory.json').read_text(encoding='utf-8'))
 root=next(r for r in inv['records'] if r['id']=='50016')
 ps=json.loads((CACHE/'effects_source/particles/50016.json').read_text(encoding='utf-8'))
 prepared=json.loads((CACHE/'models/WorldTroop_005_newUp2/prepared.json').read_text(encoding='utf-8'))
 ts={t['path']:t for t in root['transforms']};s=Source();cab=next(k for k,v in s.index.items() if v==inv['apk_member'])
 meshes={};parts=[]
 for p in ps['parts']:
  path=p['path'];chain=[ts['/'.join(path.split('/')[:i])]['data'] for i in range(1,len(path.split('/'))+1)]
  assert chain[-1]['m_GameObject']==p['source']['m_GameObject']
  rest=[(prepared['animator_path']+('/'+rp if rp else ''),rp) for rp in prepared['samples']['rest']]
  parents=[(full,rp) for full,rp in rest if path==full or path.startswith(full+'/')]
  nearest=max(parents,key=lambda pair:len(pair[0])) if parents else None
  rd=p['renderer']['data'];refs=[]
  for key in ['m_Mesh','m_Mesh1','m_Mesh2','m_Mesh3']:
   ptr=rd.get(key,{})
   if not ptr.get('m_PathID'):continue
   mc,mo=s.resolve(cab,ptr);mk=mc+'_'+str(mo.path_id);refs.append({'slot':key,'key':mk})
   if mk in meshes:continue
   mesh=mo.read();handler=MeshHandler(mesh);handler.process();triangles=handler.get_triangles()
   assert handler.m_Vertices and all(0<=i<len(handler.m_Vertices) for sub in triangles for tri in sub for i in tri)
   assert not handler.m_UV0 or len(handler.m_UV0)==len(handler.m_Vertices)
   meshes[mk]={'key':mk,'name':mesh.m_Name,'cab':mc,'path_id':str(mo.path_id),'vertices':handler.m_Vertices,'normals':handler.m_Normals,'uv0':handler.m_UV0,'triangles_by_submesh':triangles}
  initial=p['source']['InitialModule']
  fixed_billboard=(rd['m_RenderMode']==0 and not p['shape_enabled'] and initial['startSpeed']['minMaxState']==0 and initial['startSpeed']['scalar']==0)
  parts.append({'path':path,'source_id':p['source_id'],'transform_chain':chain,'nearest_avatar_ancestor':{'full_path':nearest[0],'avatar_path':nearest[1]} if nearest else None,'local_chain_after_avatar_ancestor':[t for i,t in enumerate(chain) if nearest and i+1>len(nearest[0].split('/'))],'renderer_mode':rd['m_RenderMode'],'render_alignment':rd['m_RenderAlignment'],'pivot':rd['m_Pivot'],'mesh_bindings':refs,'materials':p['materials'],'static_position_billboard_candidate':fixed_billboard,'source_modules':p['enabled_modules'],'auto_random_seed':p['source']['autoRandomSeed'],'emission_module':p['source']['EmissionModule'],'simulation_space_source':p['source']['moveWithTransform'],'scaling_mode_source':p['source']['scalingMode']})
 assert len(parts)==41
 shaders=Counter((m['shader_name'],tuple(m['material']['m_ValidKeywords'])) for m in ps['materials'].values())
 result={'id':'50016','status':'source_bindings_prepared_not_simulated','source_ps':str(CACHE/'effects_source/particles/50016.json'),'source_ps_sha256':hashlib.sha256((CACHE/'effects_source/particles/50016.json').read_bytes()).hexdigest(),'parts':parts,'meshes':meshes,'materials':ps['materials'],'source_files':s.files,'source_animator_path':prepared['animator_path'],'source_prepared':str(CACHE/'models/WorldTroop_005_newUp2/prepared.json'),'source_prepared_sha256':hashlib.sha256((CACHE/'models/WorldTroop_005_newUp2/prepared.json').read_bytes()).hexdigest(),'not_yet_implemented':['native birth/death and random sequence','all original shape/size/color/velocity/noise/UV modules','renderer modes and shader variants','native client or original ParticleSystem runtime verification']}
 path=CACHE/'effects_source/particles/50016_bindings.json';write(path,result)
 summary={'id':'50016','source_particle_count':41,'transform_bindings_resolved':len(parts),'mesh_renderer_nodes':sum(p['renderer_mode']==4 for p in parts),'distinct_original_meshes':len(meshes),'mesh_names':[m['name'] for m in meshes.values()],'static_position_billboard_candidates':sum(p['static_position_billboard_candidate'] for p in parts),'source_material_variant_groups':[{'shader':shader,'keywords':list(kw),'materials':n} for (shader,kw),n in shaders.items()],'bindings':str(path),'bindings_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'new_particle_gif_count':0,'complete_presentation_accepted':False,'website_modified':False}
 write(OUT/'50016_粒子源绑定准备.json',summary)
 print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
