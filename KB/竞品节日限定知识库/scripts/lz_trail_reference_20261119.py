"""Native tire-mark reference render, separated from accepted original body deliveries.

Straight steady march at the source host's reference speed .9; not a captured
server march. Geometry is an analytical ribbon from original emitter TRS,
TrailRenderer width/gradient/min distance. Native UberFX base variant is evaluated
in nodes. Separate ground/body passes avoid rendering repeated bone frames.
"""
import sys,json,math,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy,numpy as np
import lz_march_blender_20261119 as base

C=base.C
SOURCE=C/'effects_source/trails.json'
ALL=json.loads(SOURCE.read_text(encoding='utf-8'))
TARGETS=[r for r in ALL['rows'] if r['id']!='50016']

def build(d,scene):
 row=next(r for r in TARGETS if r['model']==d['model'])
 selected=[t for t in row['trails'] if '/Trail_1/' in t['path']]
 assert len(selected)==2
 direction=np.array([0.,1.,0.]) # Unity +Z converted by the same source basis.
 view=np.array([1.35,1.8,1.5]);view/=np.linalg.norm(view)
 side=np.cross(direction,view);side/=np.linalg.norm(side)
 items=[];updates=[];details=[]
 for t in selected:
  src=t['source'];p=src['m_Parameters'];assert p['alignment']==0 and p['textureMode']==1
  assert len(p['widthCurve']['m_Curve'])==1
  material=ALL['materials'][t['materials'][0]];raw=material['material'];assert raw['m_ValidKeywords']==[]
  props=raw['m_SavedProperties'];floats=dict(props['m_Floats']);colors=dict(props['m_Colors'])
  assert floats['_Src']==1 and floats['_Dst']==10 and floats['_MNBlendMode']==0
  assert all(floats[k]==0 for k in ['_BlackOff','_HeightFade','_Desaturate','_ScreenSpaceUV_ON','_particleUV','_UVChannel','_WPOIntensity','_MainAngle'])
  texinfo=material['textures']['_MainTex'];st=texinfo['transform'];scroll=colors['_mainUVMove']
  assert scroll['b']==1 and scroll['r']==-3 and scroll['g']==0
  speed=.9;lifetime=3.2/(speed/.9);length=speed*lifetime;step=src['m_MinVertexDistance']
  distances=np.linspace(0,length,math.ceil(length/step)+1);fractions=distances/length
  anchor=(base.S@np.asarray(base.chain(t['transform_chain']))@np.array([0,0,0,1]))[:3]
  width=p['widthMultiplier']*p['widthCurve']['m_Curve'][0]['value']
  positions=np.array([anchor-direction*dist+side*width*edge for dist in distances for edge in [-.5,.5]])
  faces=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(distances)-1)]
  mesh=bpy.data.meshes.new('OriginalTrail_'+t['id']);mesh.from_pydata(positions.tolist(),[],faces);mesh.update()
  obj=bpy.data.objects.new(mesh.name,mesh);scene.collection.objects.link(obj)
  uv=mesh.uv_layers.new(name='NativeTileUV')
  # Tile mode uses accumulated world length, transformed by native material ST.
  uv.data.foreach_set('uv',[v for loop in mesh.loops for v in (distances[loop.vertex_index//2],loop.vertex_index%2)])
  gradient=p['colorGradient'];assert gradient['m_Mode']==0
  ct=[gradient[f'ctime{i}']/65535 for i in range(gradient['m_NumColorKeys'])]
  at=[gradient[f'atime{i}']/65535 for i in range(gradient['m_NumAlphaKeys'])]
  cols=np.array([[np.interp(f,ct,[gradient[f'key{i}'][k] for i in range(len(ct))]) for k in 'rgb']+[np.interp(f,at,[gradient[f'key{i}']['a'] for i in range(len(at))])] for f in fractions])
  attr=mesh.color_attributes.new(name='NativeTrailColor',type='FLOAT_COLOR',domain='CORNER')
  attr.data.foreach_set('color',[v for loop in mesh.loops for v in cols[loop.vertex_index//2]])
  mat=bpy.data.materials.new(raw['m_Name']);mat.use_nodes=True;mat.surface_render_method='BLENDED';mat.use_backface_culling=False
  ns=mat.node_tree.nodes;ns.clear();ls=mat.node_tree.links
  output=ns.new('ShaderNodeOutputMaterial');em=ns.new('ShaderNodeEmission');em.inputs['Strength'].default_value=1
  texture=ns.new('ShaderNodeTexImage');texture.image=bpy.data.images.load(texinfo['path'],check_existing=True);texture.extension='REPEAT'
  tc=ns.new('ShaderNodeTexCoord');mapping=ns.new('ShaderNodeMapping')
  mapping.inputs['Scale'].default_value=(st['m_Scale']['x'],st['m_Scale']['y'],1)
  mapping.inputs['Location'].default_value=(st['m_Offset']['x'],st['m_Offset']['y'],0)
  ls.new(tc.outputs['UV'],mapping.inputs['Vector']);ls.new(mapping.outputs['Vector'],texture.inputs['Vector'])
  vc=ns.new('ShaderNodeVertexColor');vc.layer_name='NativeTrailColor'
  mul=ns.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1
  ls.new(texture.outputs['Color'],mul.inputs[1]);ls.new(vc.outputs['Color'],mul.inputs[2]);ls.new(mul.outputs[0],em.inputs['Color'])
  alpha=ns.new('ShaderNodeMath');alpha.operation='MULTIPLY';ls.new(texture.outputs['Alpha'],alpha.inputs[0]);ls.new(vc.outputs['Alpha'],alpha.inputs[1])
  transparent=ns.new('ShaderNodeBsdfTransparent');mix=ns.new('ShaderNodeMixShader');ls.new(alpha.outputs[0],mix.inputs[0]);ls.new(transparent.outputs[0],mix.inputs[1]);ls.new(em.outputs[0],mix.inputs[2]);ls.new(mix.outputs[0],output.inputs['Surface'])
  assert all(colors['_MainColor'][k]==1 for k in 'rgba') and floats['_MainColorIntensity']==1
  mesh.materials.append(mat);items.append((obj,lambda w,pts=positions:pts,{'path':t['path']}))
  updates.append((mapping,st,scroll));details.append({'path':t['path'],'source_id':t['id'],'emitter_world':anchor.tolist(),'width_world':width,'length_world':length,'material':t['materials'][0],'min_vertex_distance':step})
 def update(time):
  for mapping,st,scroll in updates:
   mapping.inputs['Location'].default_value=(st['m_Offset']['x']+(time*scroll['r'])%1,st['m_Offset']['y']+(time*scroll['g'])%1,0)
 return {'items':items,'update':update,'phase_count':10,'evidence':{'source':str(SOURCE),'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'speed':.9,'speed_basis':'source host normalization constant, selected display input, not measured live speed','scenario':'steady straight Unity+Z march, camera follows root; analytical trail ribbon; no turn/start/stop claims','lifetime_formula':'3.2 / (MarchInfo.speed / 0.9)','lifetime_seconds':3.2,'selected_group':'Trail_1; source initial equal-active branch enables Trail_1 and disables Trail_2','active_renderers':details,'UV':'Tile accumulated world length; original ST(8,1) + fract(time*(-3,0)); ten phases at30fps','shader':'Effect_C/UberFX no-keyword GLES base variant, original premultiplied output represented by straight RGB plus alpha over background','limitations':['Not Unity TrailRenderer engine execution or live march capture','Analytical steady ribbon, source minimum distance bounded tessellation; frame-specific Unity point insertion and exact Tile UV phase unverified','Ground layer assembled beneath body; original game terrain/light/camera not reproduced'],'source_code_lines':{'WorldTroop.lua lifetime_and_groups':'1174-1214','WorldTroop.lua GetSpeed':'2758-2766'}}}

if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 for row in TARGETS:
  if args and row['model'] not in args and row['id'] not in args:continue
  base.render(row['model'],effect_builder=build,output_folder=C/'trail_reference_r1'/row['model'])
