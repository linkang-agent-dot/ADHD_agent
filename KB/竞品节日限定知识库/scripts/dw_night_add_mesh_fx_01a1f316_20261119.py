"""Original rigid mesh TRS and exact selected Almighty_D arithmetic in Blender.
Particles remain separate. Original native keyword/code bindings are retained.
"""
import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
from render_original_march_walk import S,trs
D=Path(r'D:\gamelab_cache\dw_night_01a1f316_20261119')
DATA=json.loads((D/'remaining_meshes_prepared.json').read_text(encoding='utf-8'))
PROGRAMS={r['key']:r for r in json.loads((D/'selected_material_programs.json').read_text(encoding='utf-8'))['materials']}

def shader(source,mesh):
 raw=source['data'];f=dict(raw['m_SavedProperties']['m_Floats']);c=dict(raw['m_SavedProperties']['m_Colors']);kw=set(raw['m_ValidKeywords'])
 key=next(k for k,v in DATA['materials'].items() if v is source);program=PROGRAMS[key]
 assert program['shader']=='Effect_D/Almighty_D' and len(program['matching_programs'])==1
 code=Path(program['matching_programs'][0]['path']).read_text(encoding='utf-8')
 assert f['_Particle_SpeedUV']==0 and f['_Mask_Tex_Rotator']==0
 assert kw<=set(['_MASK_TEX_NO_ON','_DISS_TEX_NO_ON','_TURB_TEX_ON_ON','_REMAP_NO_ON'])
 mat=bpy.data.materials.new(raw['m_Name']+'_night_native_math');mat.use_nodes=True;mat.use_backface_culling=f.get('_Cull',0)==2;mat.surface_render_method='BLENDED'
 ns=mat.node_tree.nodes;ns.clear();ls=mat.node_tree.links;updates=[]
 def scalar(op,a,b=None):
  n=ns.new('ShaderNodeMath');n.operation=op
  for i,x in enumerate([a] if b is None else [a,b]):
   if isinstance(x,bpy.types.NodeSocket):ls.new(x,n.inputs[i])
   else:n.inputs[i].default_value=x
  return n.outputs[0]
 def clamp(x):return scalar('MINIMUM',scalar('MAXIMUM',x,0),1)
 def smooth01(x):return scalar('MULTIPLY',scalar('MULTIPLY',x,x),scalar('SUBTRACT',3,scalar('MULTIPLY',2,x)))
 def multiply_color(a,b):
  n=ns.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY';n.inputs[0].default_value=1
  for i,x in [(1,a),(2,b)]:
   if isinstance(x,bpy.types.NodeSocket):ls.new(x,n.inputs[i])
   else:n.inputs[i].default_value=x
  return n.outputs[0]
 uv=ns.new('ShaderNodeTexCoord');vertex=ns.new('ShaderNodeVertexColor');vertex.layer_name='OriginalRGBA'
 def texture(prop,velocity,offset_noise=None,noise_scale=0):
  info=source['textures'][prop];st=info['ST'];scale=ns.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(st['m_Scale']['x'],st['m_Scale']['y'],1);ls.new(uv.outputs['UV'],scale.inputs[0])
  off=ns.new('ShaderNodeVectorMath');off.operation='ADD';ls.new(scale.outputs[0],off.inputs[0]);base=(st['m_Offset']['x'],st['m_Offset']['y'],0);off.inputs[1].default_value=base
  updates.append((off,base,velocity));coords=off.outputs[0]
  if offset_noise is not None and noise_scale:
   shifted=ns.new('ShaderNodeVectorMath');shifted.operation='ADD';ls.new(coords,shifted.inputs[0]);combine=ns.new('ShaderNodeCombineXYZ');amount=scalar('MULTIPLY',offset_noise,noise_scale);ls.new(amount,combine.inputs[0]);ls.new(amount,combine.inputs[1]);ls.new(combine.outputs[0],shifted.inputs[1]);coords=shifted.outputs[0]
  tex=ns.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(info['path'],check_existing=True);tex.image.colorspace_settings.name='sRGB' if info['color_space']==1 else 'Non-Color';settings=info['texture_settings'];wu,wv=settings['m_WrapU'],settings['m_WrapV'];assert wu==wv and wu in [0,1],(prop,wu,wv)
  tex.extension='REPEAT' if wu==0 else 'EXTEND';tex.interpolation='Linear';ls.new(coords,tex.inputs['Vector']);sep=ns.new('ShaderNodeSeparateColor');sep.mode='RGB';ls.new(tex.outputs['Color'],sep.inputs[0]);return tex.outputs['Color'],sep.outputs['Red'],tex.outputs['Alpha']
 def speed(prop):return (c.get(prop,{}).get('r',0),c.get(prop,{}).get('g',0))
 noise=None
 if '_TURB_TEX_ON_ON' in kw:
  _,noise,_=texture('_Turb_Noise',speed('_Turb_UV'));assert 'vec2(u_xlat16_' in code
 main,red,alpha=texture('_Main_Tex',speed('_Main_UV'),noise,f['_Turb_MainTex_Value'])
 alpha=scalar('ADD',alpha,scalar('MULTIPLY',f['_Alpha_NO_R'],scalar('SUBTRACT',red,alpha)))
 col=c['_Main_Color'];rgb=multiply_color(main,(col['r'],col['g'],col['b'],1));rgb=multiply_color(rgb,vertex.outputs['Color']);alpha=scalar('MULTIPLY',alpha,col['a']*f['_Alpha']);alpha=scalar('MULTIPLY',alpha,vertex.outputs['Alpha'])
 if '_MASK_TEX_NO_ON' in kw:
  _,r,a=texture('_Mask_Tex',speed('_Mask_UV'));mask=scalar('ADD',r,scalar('MULTIPLY',f['_Mask_A_NO_R'],scalar('SUBTRACT',a,r)));alpha=scalar('MULTIPLY',alpha,mask)
 if '_DISS_TEX_NO_ON' in kw:
  assert f['_Diss_Particle_ON']==0 and f['_Diss_Edge_NO']==0 and f['_EdgeWidth']==0
  _,r,_=texture('_Diss_Tex',speed('_Diss_UV'));soft=f['_Diss_Soft_value'];x=scalar('SUBTRACT',scalar('ADD',r,1),f['_Diss_value']*(2-soft)+soft);x=clamp(scalar('DIVIDE',x,1-soft));alpha=scalar('MULTIPLY',alpha,smooth01(x))
 if '_REMAP_NO_ON' in kw:
  remap,r,a=texture('_Remap_Tex',speed('_Remap_UV'),noise,f['_Turb_Remap_Value']);rgb=multiply_color(rgb,remap);ra=scalar('ADD',a,scalar('MULTIPLY',f['_Remap_A_NO_R'],scalar('SUBTRACT',r,a)));alpha=scalar('MULTIPLY',alpha,ra)
 alpha=clamp(alpha);emission=ns.new('ShaderNodeEmission');ls.new(rgb,emission.inputs['Color']);transparent=ns.new('ShaderNodeBsdfTransparent');output=ns.new('ShaderNodeOutputMaterial')
 assert f['_Src']==5 and f['_Dst'] in [1,10]
 if f['_Dst']==1:
  ls.new(scalar('MULTIPLY',alpha,f['_Brightness']),emission.inputs['Strength']);add=ns.new('ShaderNodeAddShader');ls.new(transparent.outputs[0],add.inputs[0]);ls.new(emission.outputs[0],add.inputs[1]);ls.new(add.outputs[0],output.inputs['Surface'])
 else:
  emission.inputs['Strength'].default_value=f['_Brightness'];mix=ns.new('ShaderNodeMixShader');ls.new(alpha,mix.inputs[0]);ls.new(transparent.outputs[0],mix.inputs[1]);ls.new(emission.outputs[0],mix.inputs[2]);ls.new(mix.outputs[0],output.inputs['Surface'])
 def update(time):
  for n,base,v in updates:n.inputs[1].default_value=(base[0]+time*v[0],base[1]+time*v[1],0)
 mesh.materials.append(mat)
 return update,{'material':raw['m_Name'],'keywords':sorted(kw),'original_program':program['matching_programs'][0],'source_blend':[f['_Src'],f['_Dst']],'source_textures':{k:{'id':v['source_id'],'sha256':v['sha256']} for k,v in source['textures'].items()},'scope':'Exact selected native UV/main/mask/dissolve/turbulence/remap arithmetic; Blender blend/raster/color-management equivalence not claimed'}

def add(name,clip,body_frames):
 root=next(r for r in DATA['roots'] if r['model']==name);updates=[];restored=[]
 if name=='WorldTroopSkin_Huochetou':
  from dw_train_fresnel_blender_20261119 import add_original_train_fx
  m,u=add_original_train_fx(name,clip,body_frames);updates.append(u);restored.extend(m['restored_parts'])
 for n in root['nodes']:
  if name=='WorldTroopSkin_Huochetou' and n['name'].startswith('Eff_Mod_huochetou'):continue
  assert n['renderer_type']=='MeshRenderer' and not n['requires_particle_evaluation'];src=DATA['meshes'][n['mesh_key']]
  mesh=bpy.data.meshes.new(n['name']+'_native_night');verts=[S@Vector(v) for v in src['vertices']];tri=[(c,b,a) for group in src['triangles_by_submesh'] for a,b,c in group];mesh.from_pydata(verts,[],tri);mesh.update()
  uv=mesh.uv_layers.new(name='OriginalUV0');uv.data.foreach_set('uv',[v for loop in mesh.loops for v in src['uv0'][loop.vertex_index]])
  colors=src['colors']
  if colors:
   channel=src['color_channel'];assert channel and channel['dimension']==4 and channel['format'] in [0,2],channel
   if channel['format']==2:colors=[[v/255 for v in row] for row in colors]
   assert all(0<=v<=1 for row in colors for v in row),'Vertex shader color must be normalized'
  attr=mesh.color_attributes.new(name='OriginalRGBA',type='FLOAT_COLOR',domain='CORNER')
  attr.data.foreach_set('color',[v for loop in mesh.loops for v in (colors[loop.vertex_index] if colors else [1,1,1,1])])
  obj=bpy.data.objects.new(n['name']+'_native_night',mesh);bpy.context.scene.collection.objects.link(obj)
  assert len(n['materials'])==1;u,matinfo=shader(DATA['materials'][n['materials'][0]],mesh);updates.append(u)
  chain=n['chain'];actor=clip.get('actor_path')
  # Match the same original animator node used to sample this exact source run.
  candidates=[i for i,t in enumerate(chain) if t['name'].endswith('_skin')];assert len(candidates)==1,(name,[t['name'] for t in chain]);actor_index=candidates[0]
  def transform(time,source_obj=obj,chain=chain,actor_index=actor_index):
   frame=round(time*clip['fps']);frame=frame%body_frames if clip['source_loop_time'] else min(frame,body_frames);pose=clip['frames'][frame]['pose'];world=Matrix.Identity(4);relative=None
   for i,node in enumerate(chain):
    if i==actor_index:relative=''
    elif relative is not None:relative=(relative+'/'+node['name']).lstrip('/')
    t=node['data'];p=pose.get(relative,{}) if relative is not None else {};assert 'e' not in p;world=world@trs(p.get('t',[t['m_LocalPosition'][k] for k in 'xyz']),p.get('q',[t['m_LocalRotation'][k] for k in 'xyzw']),p.get('s',[t['m_LocalScale'][k] for k in 'xyz']))
   source_obj.matrix_world=S@world@S
  updates.append(transform);restored.append({'name':n['name'],'source_renderer':n['renderer_id'],'mesh_key':n['mesh_key'],'vertices':len(src['vertices']),'original_vertex_color_present':bool(colors),'ancestor_TRS_exact':True,'material':matinfo})
 def update(time):
  for u in updates:u(time)
 return {'restored_parts':restored,'source_skeletal_loop':clip['source_loop_time'],'body_cycle_frames':body_frames,'combined_cycle_frames':round(6*clip['fps']),'combined_period_seconds':6,'presentation_is_excerpt':True,'remaining_PS_counts':{'WorldTroopSkin_Huochetou':3,'WorldTroopSkin_FoodCar':7,'WorldTroopSkin_DiaoYuQianShuiTing':5,'WorldTroopSkin_VehicleAiXinChe':10},'scope':'Six-second source-run plus original independent FX mesh excerpt; PS remain unrestored, not complete appearance'},update
