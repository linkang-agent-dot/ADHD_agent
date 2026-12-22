"""Original964 offline-only shadow-slot audit. No device or source mutation."""
import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import UnityPy
D=Path('D:/CompetitorRender/SSNightSound4_01a1f6a7_20261121');O=D/'964_离线核源';O.mkdir(exist_ok=True)
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
row=next(r for r in rd(D/'正式交接原文.json')['records'] if r['id']=='29200964')
assert row['prior_known_failure_count']==2 and not row['retry_allowed']
logical=rd(D/'原源闭包/原逻辑依赖已解包.json')['records'];bycab={n['name'].lower():r for r in logical for n in r['nodes'] if n['name'].lower().startswith('cab-') and not n['name'].lower().endswith(('.ress','.resource'))};cache={}
def load(cab):
 if cab not in cache:
  env=UnityPy.load(str(bycab[cab]['path']));cache[cab]=(env,next(o.assets_file for o in env.objects if o.assets_file.name.lower()==cab))
 return cache[cab][1]
def ref(af,p):
 if not p['m_PathID']:return None
 cab=af.name.lower() if not p['m_FileID'] else af.externals[p['m_FileID']-1].path.replace('\\','/').split('/')[-1].lower()
 return load(cab).objects[p['m_PathID']]
root=Path(row['original_source']);assert sha(root)==row['original_source_sha256'];env=UnityPy.load(str(root));objects=list(env.objects)
target=[]
for obj in objects:
 if obj.type.name!='SkinnedMeshRenderer':continue
 t=obj.read_typetree();go=ref(obj.assets_file,t['m_GameObject']).read_typetree()
 if go['m_Name']!='wanshengjiegaojisishen_shadow':continue
 mesh=ref(obj.assets_file,t['m_Mesh']);mt=mesh.read_typetree();components=[]
 for c in go['m_Component']:
  pointer=c.get('component',c) if isinstance(c,dict) else c[1];component=ref(obj.assets_file,pointer)
  if component.type.name=='Transform':
   tr=component.read_typetree();ancestry=[]
   while tr['m_Father']['m_PathID']:
    parent=ref(component.assets_file,tr['m_Father']);tr=parent.read_typetree();pg=ref(parent.assets_file,tr['m_GameObject']).read_typetree();ancestry.append(dict(name=pg['m_Name'],active=pg['m_IsActive']));component=parent
   components=ancestry
 target.append(dict(renderer_path_id=str(obj.path_id),game_object=go['m_Name'],source_active_self=go['m_IsActive'],source_enabled=t['m_Enabled'],source_material_slots=t['m_Materials'],source_mesh_pointer=t['m_Mesh'],mesh=dict(name=mt['m_Name'],cab=mesh.assets_file.name,path_id=str(mesh.path_id),vertex_count=mt.get('m_VertexData',{}).get('m_VertexCount'),compressed_vertex_items=mt.get('m_CompressedMesh',{}).get('m_Vertices',{}).get('m_NumItems'),index_bytes=len(mt.get('m_IndexBuffer',[])),submeshes=mt.get('m_SubMeshes'),bounds=mt.get('m_LocalAABB')),source_ancestry=components))
assert len(target)==1 and all(x['m_PathID']==0 for x in target[0]['source_material_slots'])
closure=next(r for r in rd(D/'原源闭包/四根原对象引用闭包.json')['records'] if r['id']=='29200964');clips=[]
for c in closure['original_clips']:
 t=load(c['cab']).objects[int(c['path_id'])].read_typetree();clips.append(dict(**c,events=t.get('m_Events',[]),PPtrCurves=t.get('m_PPtrCurves',[]),PPtrCurveMapping=t.get('m_ClipBindingConstant',{}).get('pptrCurveMapping',[]),generic_bindings=t.get('m_ClipBindingConstant',{}).get('genericBindings',[])))
receipts=[]
for a in row['original_own_job_attempts']:
 p=Path(a['receipt']);assert sha(p)==a['receipt_sha256'];receipts.append(dict(job=a['job'],path=str(p),sha256=sha(p),captured=a['captured'],error=a['error'].split('\n')[0]))
result=dict(id='29200964',original_root_sha256=sha(root),offline_only=True,new_native_jobs=0,prior_known_failures=2,retry_allowed=False,shadow=target[0],original_clips=clips,prior_failures=receipts,conclusion='施工中·原资源启用阴影网格材质槽为空；既有两次原生失败，停止原生复试。原客户端是否另行赋材质未闭合，不能断言原游戏缺陷；不补材质、不禁用网格。')
(O/'核源结论.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k not in ['original_clips','prior_failures']},ensure_ascii=False))
