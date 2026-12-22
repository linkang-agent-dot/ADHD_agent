"""Resolve remaining native FX mesh/material data from the exact cached APK.
Only source preparation. ParticleSystemRenderer mesh slots are not rigid meshes.
"""
import json,zipfile,hashlib,sys,re,shutil
from pathlib import Path
from dw_single_rig_batch_20261119 import OUT,CACHE,ROOT,read_json,write_json,load_bundle
from UnityPy.helpers.MeshHelper import MeshHandler
from UnityPy.helpers import CompressionHelper
from UnityPy.export.ShaderConverter import ShaderProgram
from UnityPy.streams import EndianBinaryReader
import UnityPy
D=Path(r'D:\gamelab_cache\dw_night_01a1f316_20261119');D.mkdir(exist_ok=True)
assert shutil.disk_usage('D:/').free>=5*2**30
inv=read_json(OUT/'inventory.json');world=Path(inv['source_bundle']);apk=Path(r'D:\gamelab_cache\_awm\20261117\darkwar_smoke\input\install_time_pack.apk')
cabmap=read_json(CACHE/'dark_war_survival/march_motion/original_index/cab_to_bundle.json');rootcab=read_json(CACHE/'march_prefab_original_components.json')['cab']
def payload(raw):return raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw
zipper=zipfile.ZipFile(apk);members={Path(m.filename).name:m for m in zipper.infolist() if m.filename.endswith('.bundle')}
assert payload(zipper.read(members[world.name]))==payload(world.read_bytes()),'Do not mix APK/native prefab revisions'
loaded={};files={};meshes={};materials={};shaders={}
def cab(name):
 if name not in loaded:
  source_apk=apk
  if name in ['unity default resources','unity_builtin_extra']:
   source_apk=apk.parent/'com.readygo.dark.gp.apk';member='assets/bin/Data/'+('Resources/' if name=='unity_builtin_extra' else '')+name
   with zipfile.ZipFile(source_apk) as base:raw=base.read(member)
  else:
   m=members[Path(cabmap[name]).name];assert m.file_size<32*2**20;member=m.filename;raw=zipper.read(m)
  env=UnityPy.load(payload(raw));objects={o.path_id:o for o in env.objects};a=next(iter(objects.values())).assets_file
  if name.startswith('cab-'):assert a.name.lower()==name.lower(),(name,a.name)
  loaded[name]=(objects,[str(e.path).rsplit('/',1)[-1].lower() for e in a.externals],env)
  files[name]={'apk':str(source_apk),'member':member,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
 return loaded[name]
def resolve(current,ptr):
 assert ptr['m_PathID'];objs,ext,env=cab(current);target=current if not ptr['m_FileID'] else ext[ptr['m_FileID']-1]
 return target,cab(target)[0][int(ptr['m_PathID'])]
def material(current,ptr):
 mc,mo=resolve(current,ptr);key=mc+'_'+str(mo.path_id)
 if key not in materials:
  mt=mo.read_typetree();textures={};sc,so=resolve(mc,mt['m_Shader']);sk=sc+'_'+str(so.path_id)
  if sk not in shaders:
   shader=so.read();sd=so.read_typetree();folder=D/'shaders'/sk;folder.mkdir(parents=True,exist_ok=True);programs=[];keyword_programs=[]
   for platform,offsets,lens,sizes in zip(shader.platforms,shader.offsets,shader.compressedLengths,shader.decompressedLengths):
    if platform!=9:continue
    offsets=offsets if isinstance(offsets,list) else [offsets];lens=lens if isinstance(lens,list) else [lens];sizes=sizes if isinstance(sizes,list) else [sizes]
    raw=b''.join(CompressionHelper.decompress_lz4(bytes(shader.compressedBlob)[o:o+n],s) for o,n,s in zip(offsets,lens,sizes));seen=set()
    native=ShaderProgram(EndianBinaryReader(raw,endian='<'),shader.object_reader.version)
    for index,sub in enumerate(native.m_SubPrograms):
     code=bytes(sub.m_ProgramCode);match=re.search(rb'#version[^\x00]+',code)
     native_path=None
     if match:
      native_path=folder/('native_'+str(index).zfill(4)+'.glsl');native_path.write_bytes(match.group(0))
     keyword_programs.append({'native_index':index,'keywords':sub.m_Keywords,'local_keywords':sub.m_LocalKeywords,'program_type':int(sub.m_ProgramType),'glsl_sha256':hashlib.sha256(match.group(0)).hexdigest() if match else None,'path':str(native_path) if native_path else None})
    for match in re.finditer(rb'#version[^\x00]+',raw):
     program=match.group(0)
     if b'void main' not in program:continue
     h=hashlib.sha256(program).hexdigest()
     if h in seen:continue
     seen.add(h);p=folder/(str(len(programs)).zfill(4)+'.glsl');p.write_bytes(program);programs.append({'path':str(p),'sha256':h})
   write_json(folder/'parsed_form.json',sd['m_ParsedForm'])
   shaders[sk]={'name':sd['m_ParsedForm']['m_Name'],'programs':programs,'native_keyword_programs':keyword_programs,'parsed_form':str(folder/'parsed_form.json')}
  for name,te in mt['m_SavedProperties']['m_TexEnvs']:
   if not te['m_Texture']['m_PathID']:continue
   tc,to=resolve(mc,te['m_Texture']);image=to.read();p=D/'textures'/(tc+'_'+str(to.path_id)+'.png');p.parent.mkdir(exist_ok=True)
   if not p.is_file():image.image.save(p)
   tt=to.read_typetree();textures[name]={'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'source_id':str(to.path_id),'ST':te,'color_space':tt.get('m_ColorSpace'),'texture_settings':tt.get('m_TextureSettings')}
  materials[key]={'data':mt,'textures':textures,'shader_key':sk}
 return key
routes=read_json(OUT/'four_transform/fx_cpu_20261119/source_routes.json')['rows']+read_json(OUT/'four_transform/fx_cpu_20261119/twentieth_ai/source_routes.json')['rows'];roots=[]
objects=cab(rootcab)[0]
for row in routes:
 nodes=[]
 for route in row['routes']:
  obj=objects[int(route['renderer_id'])];rd=obj.read_typetree();go=objects[rd['m_GameObject']['m_PathID']].read_typetree();cs=[];transform=None;meshptr=None
  for cp in go['m_Component']:
   p=cp.get('component',cp);co=objects[p['m_PathID']];cs.append(co.type.name)
   if co.type.name=='Transform':transform=co.read_typetree()
   if co.type.name=='MeshFilter':meshptr=co.read_typetree()['m_Mesh']
  n={'name':route['name'],'path':route['path'],'renderer_type':obj.type.name,'renderer_id':route['renderer_id'],'renderer':rd,'components':cs,'materials':[material(rootcab,p) for p in rd['m_Materials']]}
  n['chain']=[];t=transform
  while t:
   g=objects[t['m_GameObject']['m_PathID']].read_typetree();n['chain'].append({'name':g['m_Name'],'data':t});father=t['m_Father'];t=objects[father['m_PathID']].read_typetree() if father['m_PathID'] else None
  n['chain'].reverse()
  if obj.type.name=='ParticleSystemRenderer':meshptr=rd.get('m_Mesh');n['requires_particle_evaluation']=True
  else:n['requires_particle_evaluation']=False
  if meshptr and meshptr['m_PathID']:
   mc,mo=resolve(rootcab,meshptr);key=mc+'_'+str(mo.path_id);n['mesh_key']=key
   if key not in meshes:
    mesh=mo.read();h=MeshHandler(mesh);h.process()
    channels=mesh.m_VertexData.m_Channels if mesh.m_VertexData else []
    color_channel={'format':channels[3].format,'dimension':channels[3].dimension} if len(channels)>3 and channels[3].dimension else None
    meshes[key]={'name':mesh.m_Name,'vertices':h.m_Vertices,'normals':h.m_Normals,'uv0':h.m_UV0,'colors':h.m_Colors,'color_channel':color_channel,'triangles_by_submesh':h.get_triangles(),'source_cab':mc,'source_id':str(mo.path_id)}
  nodes.append(n)
 roots.append({'model':row['model'],'nodes':nodes})
result={'roots':roots,'materials':materials,'meshes':meshes,'shaders':shaders,'source_files':files,'apk_prefab_payload_matches_cached_source':True,'scope':'Source-only; genuine MeshRenderer separated from PS mesh mode, no presumed visual completion'}
write_json(D/'remaining_meshes_prepared.json',result)
print(json.dumps({'roots':[{'model':r['model'],'nodes':[{'name':n['name'],'type':n['renderer_type'],'mesh':meshes.get(n.get('mesh_key'),{}).get('name'),'vertices':len(meshes.get(n.get('mesh_key'),{}).get('vertices',[])),'requires_PS':n['requires_particle_evaluation']} for n in r['nodes']]} for r in roots],'materials':len(materials),'shader_programs':{v['name']:len(v['programs']) for v in shaders.values()},'out':str(D/'remaining_meshes_prepared.json')},ensure_ascii=False)[:5000])
