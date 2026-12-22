"""Follow the ten exact source renderers through Material PPtrs to original Shader pass metadata."""
import json,sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
sys.stdout.reconfigure(encoding='utf-8')
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
prepared=read(O/'原逻辑依赖已解包.json');profiles=read(O/'十根原生渲染输入预检.json');bycab={};cache={};records=[];issues=[]
for r in prepared['records']:
 for n in r['nodes']:
  if n['name'].lower().startswith('cab-') and not n['name'].lower().endswith(('.ress','.resource')):bycab[n['name'].lower()]=r
def file_for(cab):
 if cab not in cache:
  env=UnityPy.load(bycab[cab]['path']);files={str(o.assets_file.name).lower():o.assets_file for o in env.objects};cache[cab]=(env,files[cab])
 return cache[cab][1]
def target(obj,ref):
 if not ref['m_PathID']:return None
 f=obj.assets_file
 if ref['m_FileID']:
  cab=f.externals[ref['m_FileID']-1].path.replace('\\','/').split('/')[-1].lower()
  if cab not in bycab:raise ValueError('Original builtin/outside file: '+cab)
  f=file_for(cab)
 return f.objects[ref['m_PathID']]
for profile in profiles['records']:
 env=UnityPy.load(profile['source_path']);objs={o.path_id:o for o in env.objects};trans={o.path_id:o.read_typetree() for o in env.objects if o.type.name=='Transform'};bygo={t['m_GameObject']['m_PathID']:pid for pid,t in trans.items()};active={}
 def is_active(gid):
  if gid in active:return active[gid]
  own=bool(objs[gid].read_typetree()['m_IsActive']);father=trans[bygo[gid]]['m_Father'];active[gid]=own and (not father['m_PathID'] or is_active(trans[father['m_PathID']]['m_GameObject']['m_PathID']));return active[gid]
 mats=[]
 for spec in profile['renderers']:
  if not spec.get('m_Enabled') or not is_active(spec['game_object']['m_PathID']):continue
  obj=objs[int(spec['path_id'])]
  for slot,ref in enumerate(spec.get('m_Materials',[])):
   row={'renderer_path_id':spec['path_id'],'renderer_type':spec['type'],'slot':slot,'material_ref':ref}
   if spec['type']=='ParticleSystemRenderer' and spec.get('m_RenderMode')==5 and slot==0:
    row['status']='source_None5_unused_main_slot_trail_still_checked';mats.append(row);continue
   try:
    material=target(obj,ref)
    if material is None:row['status']='source_null_material';mats.append(row);continue
    assert material.type.name=='Material';mt=material.read_typetree();shader=target(material,mt['m_Shader']);assert shader is not None and shader.type.name=='Shader';st=shader.read_typetree();passes=[]
    for s in st['m_ParsedForm']['m_SubShaders']:
     for p in s['m_Passes']:
      tags=p.get('m_State',{}).get('m_Tags',{}).get('tags',[]);modes=[v for k,v in tags if k.lower()=='lightmode'];passes.append({'pass_name':p.get('m_Name'),'LightModes':modes,'subshader_tags':s['m_Tags']})
    row.update(status='exact_source_Material_Shader_binding_resolved',material_name=mt['m_Name'],material_file=str(material.assets_file.name),material_path_id=str(material.path_id),shader_file=str(shader.assets_file.name),shader_path_id=str(shader.path_id),shader_name=st['m_ParsedForm']['m_Name'],platform_ids=st['platforms'],passes=passes)
   except Exception as exc:row.update(status='unresolved',error=str(exc));issues.append({'id':profile['id'],**row})
   mats.append(row)
 records.append({'id':profile['id'],'active_source_materials':mats});print(json.dumps({'id':profile['id'],'material_slots':len(mats),'shaders':sorted({r['shader_name'] for r in mats if 'shader_name' in r})},ensure_ascii=False),flush=True)
report={'records':records,'unresolved':issues,'unresolved_count':len(issues),'qualified_count':0,'scope':'Exact active source renderer Material/Shader bindings; no source edits, runtime or visual qualification.'};out=O/'十根实际材质Shader预检.json';out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'evidence':str(out),'unresolved':len(issues)},ensure_ascii=False))
