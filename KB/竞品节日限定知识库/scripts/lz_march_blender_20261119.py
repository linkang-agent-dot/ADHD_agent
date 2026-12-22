"""Render native Unity geometry using exact Avatar/clip poses and original ancestor TRS.
No GLB export basis, invented wheel speed, or camera motion.
"""
import bpy,json,sys,math,hashlib,shutil,ctypes
import numpy as np
from pathlib import Path
from mathutils import Matrix,Vector,Quaternion
C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\lastz\march_motion\native_20261119')
def trs(t,q,s):return Matrix.LocRotScale(Vector(t),Quaternion((q[3],q[0],q[1],q[2])),Vector(s))
def v(d,axes):return [d[k] for k in axes]
def original(t):return trs(v(t['t'],'xyz'),v(t['q'],'xyzw'),v(t['s'],'xyz'))
def chain(ts):
 m=Matrix.Identity(4)
 for t in ts:m=m@trs(v(t['m_LocalPosition'],'xyz'),v(t['m_LocalRotation'],'xyzw'),v(t['m_LocalScale'],'xyz'))
 return m
S=np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1]],dtype=np.float64)
def guard():
 class Mem(ctypes.Structure):_fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong),('total',ctypes.c_ulonglong),('available',ctypes.c_ulonglong),('page_total',ctypes.c_ulonglong),('page_free',ctypes.c_ulonglong),('virt_total',ctypes.c_ulonglong),('virt_free',ctypes.c_ulonglong),('ext',ctypes.c_ulonglong)]
 m=Mem();m.length=ctypes.sizeof(m);ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
 assert m.available>=3*2**30,('RAM below3GiB',m.available)
 assert shutil.disk_usage('D:/').free>=5*2**30,'D below5GiB; stop rendering'
def build_material(d):
 mat=bpy.data.materials.new(d['name']);mat.use_nodes=True;nodes=mat.node_tree.nodes;nodes.clear();links=mat.node_tree.links
 output=nodes.new('ShaderNodeOutputMaterial');em=nodes.new('ShaderNodeEmission');props=d['data']['m_SavedProperties'];colors=dict(props['m_Colors']);floats=dict(props['m_Floats']);col=colors.get('_Color',colors.get('_BaseColor',{'r':1,'g':1,'b':1,'a':1}))
 em.inputs['Color'].default_value=(*[col[k] for k in 'rgb'],1);em.inputs['Strength'].default_value=floats.get('_Intensity',1)
 main=d['textures'].get('_MainTex') or d['textures'].get('_Main_Tex') or d['textures'].get('_BaseMap')
 if main:
  tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(main['path'],check_existing=True);tex.extension='REPEAT';uv=nodes.new('ShaderNodeTexCoord');mapping=nodes.new('ShaderNodeMapping');te=main['transform'];mapping.inputs['Scale'].default_value=(te['m_Scale']['x'],te['m_Scale']['y'],1);mapping.inputs['Location'].default_value=(te['m_Offset']['x'],te['m_Offset']['y'],0);links.new(uv.outputs['UV'],mapping.inputs['Vector']);links.new(mapping.outputs['Vector'],tex.inputs['Vector'])
  mult=nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1;mult.inputs[2].default_value=(*[col[k] for k in 'rgb'],1);links.new(tex.outputs['Color'],mult.inputs[1]);links.new(mult.outputs[0],em.inputs['Color'])
 if main and floats.get('_SrcBlend')==5 and floats.get('_DstBlend')==10:
  transparent=nodes.new('ShaderNodeBsdfTransparent');mix=nodes.new('ShaderNodeMixShader');alpha=nodes.new('ShaderNodeMath');alpha.operation='MULTIPLY';alpha.inputs[1].default_value=col['a'];links.new(tex.outputs['Alpha'],alpha.inputs[0]);links.new(alpha.outputs[0],mix.inputs[0]);links.new(transparent.outputs[0],mix.inputs[1]);links.new(em.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],output.inputs['Surface']);mat.surface_render_method='BLENDED'
 else:links.new(em.outputs[0],output.inputs['Surface'])
 mat.use_backface_culling=False
 return mat
def render(model,effect_builder=None,output_folder=None):
 guard();folder=C/('s4_models' if model.startswith('Vehicle_') else 'models')/model;p=folder/'prepared.json';d=json.loads(p.read_text(encoding='utf-8'));clip=d['samples'];fps=clip['fps'];count=round(clip['duration']*fps)
 if output_folder is not None:folder=Path(output_folder);folder.mkdir(parents=True,exist_ok=True)
 revision=('_alpha_r3' if model.startswith('WorldTroop_004') else '') if effect_builder is None else '_trail_reference_r1'
 if (folder/('render_complete'+revision+'.json')).is_file():print('SKIP_COMPLETE',model,flush=True);return
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE_NEXT';scene.eevee.taa_render_samples=16;scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100;scene.render.fps=fps;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.film_transparent=True;scene.view_settings.view_transform='Standard';scene.world=bpy.data.worlds.new('Neutral');scene.world.use_nodes=True
 rest=clip['rest'];paths=sorted(rest,key=lambda x:(x.count('/'),len(x)));actor=chain(d['animator_chain']);tos={int(k)&0xffffffff:p for k,p in d['avatar']['m_TOS']};items=[];excluded=[]
 def worlds(frame):
  pose=clip['frames'][min(frame,len(clip['frames'])-1)]['pose'];world={}
  for path in paths:
   r=rest[path];pv=pose.get(path,{});assert 'e' not in pv
   loc=trs(pv.get('t',v(r['t'],'xyz')),pv.get('q',v(r['q'],'xyzw')),pv.get('s',v(r['s'],'xyz')))
   parent=path.rsplit('/',1)[0] if '/' in path else ''
   world[path]=(world[parent] if path and parent in world else actor)@loc
  return world
 for me in d['meshes']:
  if all(m['shader']['name']=='Survival/PlaneShadowOnly_GlobalParm' for m in me['materials']):excluded.append({'path':me['path'],'reason':'original planar shadow pass; no ground in asset preview'});continue
  assert len(me['vertices'])>0
  verts=np.c_[np.asarray(me['vertices'],dtype=np.float64),np.ones(len(me['vertices']))]
  if me['type']=='SkinnedMeshRenderer':
   bp=[np.array([[b['e'+str(i)+str(j)] for j in range(4)] for i in range(4)],dtype=np.float64) for b in me['bindposes']];bonepaths=[tos[int(h)&0xffffffff] for h in me['bone_name_hashes']];assert len(bp)==len(bonepaths)
   ids=me['bone_indices'];assert ids is not None
   if me['bone_weights'] is None:assert all(len(i)==1 for i in ids);weights=np.ones((len(ids),1))
   else:weights=np.asarray(me['bone_weights']);assert np.max(np.abs(weights.sum(axis=1)-1))<1e-4
   indices=np.asarray(ids,dtype=np.int32)
   def evaluate(w,verts=verts,bp=bp,bonepaths=bonepaths,weights=weights,indices=indices):
    mats=np.stack([S@np.asarray(w[path])@ib for path,ib in zip(bonepaths,bp)]);out=np.zeros((len(verts),4))
    for slot in range(indices.shape[1]):out+=np.einsum('nij,nj->ni',mats[indices[:,slot]],verts)*weights[:,slot,None]
    assert np.isfinite(out).all();return out[:,:3]
  else:
   matrix=S@np.asarray(chain(me['chain']));static=(verts@matrix.T)[:,:3]
   def evaluate(w,static=static):return static
  positions=evaluate(worlds(0));triangles=[];mat_indices=[]
  for mi,group in enumerate(me['triangles_by_submesh']):
   for a,b,c in group:triangles.append((c,b,a));mat_indices.append(min(mi,len(me['materials'])-1))
  mesh=bpy.data.meshes.new(me['mesh_name']);mesh.from_pydata(positions.tolist(),[],triangles);mesh.update();obj=bpy.data.objects.new(me['mesh_name'],mesh);scene.collection.objects.link(obj)
  for m in me['materials']:mesh.materials.append(build_material(m))
  mesh.polygons.foreach_set('material_index',mat_indices)
  if me['uv0']:
   uv=mesh.uv_layers.new(name='OriginalUV0');uv.data.foreach_set('uv',[val for loop in mesh.loops for val in me['uv0'][loop.vertex_index]])
  items.append((obj,evaluate,me))
 assert items
 body_items=list(items);effect=None
 if effect_builder is not None:
  effect=effect_builder(d,scene);items.extend(effect['items'])
 lows=[];highs=[];initial=[];maxdelta=0;frame_metrics=[]
 for frame in range(count+1):
  w=worlds(frame);allv=[]
  for i,(obj,evaluate,me) in enumerate(items):
   vs=evaluate(w);allv.append(vs)
   if frame==0:initial.append(vs)
   else:maxdelta=max(maxdelta,float(np.linalg.norm(vs-initial[i],axis=1).max()))
  pts=np.concatenate(allv);low=pts.min(axis=0);high=pts.max(axis=0);lows.append(low);highs.append(high);frame_metrics.append({'time':frame/fps,'min':low.tolist(),'max':high.tolist()})
 assert maxdelta>1e-5,('source run static',model)
 low=np.stack(lows).min(axis=0);high=np.stack(highs).max(axis=0);center=Vector((low+high)/2);extent=float(max(high-low))
 # Fixed oblique world view; coordinate conversion follows native Unity TRS only.
 bpy.ops.object.camera_add(location=center+Vector((1.35,1.8,1.5))*extent);cam=bpy.context.object;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';scene.camera=cam
 # Exact all-frame projection bounds, retaining every part and root motion.
 bpy.context.view_layer.update();inv=cam.matrix_world.inverted();maxproj=0
 for frame in range(count+1):
  w=worlds(frame)
  for obj,evaluate,me in items:
   vs=evaluate(w)
   for k in range(0,len(vs),1):
    q=inv@Vector(vs[k]);maxproj=max(maxproj,abs(q.x),abs(q.y))
 cam.data.ortho_scale=maxproj*2.22;cam.data.clip_start=.001;cam.data.clip_end=max(100,extent*20)
 frames=folder/('frames'+revision);frames.mkdir(exist_ok=True)
 if effect:
  for obj,_,_ in effect['items']:obj.hide_render=True
 for frame in range(count):
  scene.frame_set(frame);w=worlds(frame)
  for obj,evaluate,me in items:obj.data.vertices.foreach_set('co',evaluate(w).astype(np.float32).reshape(-1));obj.data.update()
  scene.render.filepath=str(frames/f'{frame:04d}.png');bpy.ops.render.render(write_still=True)
 if effect:
  for obj,_,_ in body_items:obj.hide_render=True
  for obj,_,_ in effect['items']:obj.hide_render=False
  effect_frames=folder/'trail_phases';effect_frames.mkdir(exist_ok=True)
  for phase in range(effect['phase_count']):
   effect['update'](phase/fps);scene.render.filepath=str(effect_frames/f'{phase:04d}.png');bpy.ops.render.render(write_still=True)
 evidence={'model':model,'id':d['id'],'name':d['name'],'source_clip_id':clip['source_clip_id'],'source_clip':clip['name'],'source_duration_seconds':clip['duration'],'source_loop':clip['source_loop_time'],'duration_seconds':count/fps,'fps':fps,'frames':count,'max_original_vertex_movement':maxdelta,'source_prepared_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'original_mesh_paths':[me['path'] for _,_,me in items],'excluded_scene_helpers':excluded,'bounds_min':low.tolist(),'bounds_max':high.tolist(),'frame_metrics':frame_metrics,'source_ancestor_TRS_preserved':True,'original_unity_shader_runtime':False,'ps_trails_restored':False,'ps_trails_count':len(d['source_visible_ps_or_trails']),'camera':{'position':list(cam.location),'rotation':list(cam.rotation_euler),'orthographic_scale':cam.data.ortho_scale,'game_camera_exact':False},'uv_rule':'Original UV0 and original material scale/offset; material UV offsets/sheet flags are zero/off. No invented UV speed.'}
 if effect:evidence.update(trail_reference=effect['evidence'],trail_phases_dir=str(effect_frames),trail_phase_count=effect['phase_count'],layer_compositing='Ground-facing trail layer below original body; fixed shared camera, original body and trail alpha retained')
 evidence.update(frames_dir=str(frames),render_revision=revision or 'native_r1',renderer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),alpha_blending='Original SrcAlpha/OneMinusSrcAlpha materials use source texture alpha times source color alpha')
 (folder/('render_complete'+revision+'.json')).write_text(json.dumps(evidence,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8');print('NATIVE_RENDER_DONE',model,count,flush=True)
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 for name in args:render(name)
