"""Apply verified original clip samples to the matching exported world-skin rig and render.
No invented movement, camera turntable, or image motion. Original shader/particles remain unverified.
"""
import bpy,json,struct,sys,math,hashlib
from pathlib import Path
from mathutils import Matrix,Quaternion,Vector
BASE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\blender')
S=Matrix(((1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))
def trs(t,q,s):return Matrix.LocRotScale(Vector(t),Quaternion((q[3],q[0],q[1],q[2])),Vector(s))
def original(v):return trs([v['t'][x] for x in 'xyz'],[v['q'][x] for x in 'xyzw'],[v['s'][x] for x in 'xyz'])
def node_matrix(n):
 if 'matrix' in n:return Matrix([n['matrix'][i::4] for i in range(4)])
 return trs(n.get('translation',[0,0,0]),n.get('rotation',[0,0,0,1]),n.get('scale',[1,1,1]))
def animated_glb(folder,name):
 b=(folder/(name+'.glb')).read_bytes();n=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+n]);offset=20+n;blen=struct.unpack_from('<I',b,offset)[0];binary=bytearray(b[offset+8:offset+8+blen])
 clip=json.loads((folder/'original_walk_samples.json').read_text(encoding='utf-8'));joints=d['skins'][0]['joints'];parents={c:i for i,n in enumerate(d['nodes']) for c in n.get('children',[])}
 paths={p.rsplit('/',1)[-1]:p for p in clip['rest']};mapping={j:paths[d['nodes'][j]['name']] for j in joints}
 def accessor(values,width,kind):
  while len(binary)%4:binary.append(0)
  off=len(binary);flat=[v for a in values for v in (a if isinstance(a,list) else [a])];binary.extend(struct.pack('<'+'f'*len(flat),*flat));view=len(d.setdefault('bufferViews',[]));d['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(flat)*4});idx=len(d.setdefault('accessors',[]));a={'bufferView':view,'componentType':5126,'count':len(values),'type':kind}
  if width==1:a.update(min=[min(flat)],max=[max(flat)])
  d['accessors'].append(a);return idx
 frames=clip['frames'];times=accessor([f['time'] for f in frames],1,'SCALAR');anim={'name':clip['name'],'samplers':[],'channels':[]}
 for j in joints:
  path=mapping[j];rest=clip['rest'][path];values={'translation':[],'rotation':[],'scale':[]};prevq=None
  for f in frames:
   pose=f['pose'].get(path,{});t=pose.get('t',[rest['t'][x] for x in 'xyz']);q=pose.get('q',[rest['q'][x] for x in 'xyzw']);sc=pose.get('s',[rest['s'][x] for x in 'xyz']);assert 'e' not in pose
   # Preserve the exported bone pivot; apply the original local-pose delta.
   # Propagating per-bone translation corrections makes wheel pivots orbit.
   m=node_matrix(d['nodes'][j])@(S@original(rest)@S).inverted()@S@trs(t,q,sc)@S;loc,rot,scale=m.decompose()
   if prevq is not None and prevq.dot(rot)<0:rot.negate()
   prevq=rot.copy();values['translation'].append(list(loc));values['rotation'].append([rot.x,rot.y,rot.z,rot.w]);values['scale'].append(list(scale))
  for prop,rows in values.items():
   ai=accessor(rows,4 if prop=='rotation' else 3,'VEC4' if prop=='rotation' else 'VEC3');sampler=len(anim['samplers']);anim['samplers'].append({'input':times,'output':ai,'interpolation':'LINEAR'});anim['channels'].append({'sampler':sampler,'target':{'node':j,'path':prop}})
 d['animations']=[anim];d['buffers'][0]['byteLength']=len(binary);jb=json.dumps(d,separators=(',',':')).encode();jb+=b' '*((-len(jb))%4);binary+=b'\0'*((-len(binary))%4);out=struct.pack('<III',0x46546c67,2,12+8+len(jb)+8+len(binary))+struct.pack('<II',len(jb),0x4e4f534a)+jb+struct.pack('<II',len(binary),0x004e4942)+binary;target=folder/(name+'_original_walk.glb');target.write_bytes(out);return target,clip

def render(name):
 folder=BASE/name;target,clip=animated_glb(folder,name)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 # The glTF importer converts seconds to action keyframe numbers immediately.
 # Setting fps after import compresses a 30fps clip into the default 24fps range.
 bpy.context.scene.render.fps=clip['fps']
 bpy.ops.import_scene.gltf(filepath=str(target))
 action_ranges={a.name:list(a.frame_range) for a in bpy.data.actions}
 assert action_ranges and all(abs(r[0])<.001 and abs(r[1]-clip['duration']*clip['fps'])<.001 for r in action_ranges.values()),('Imported action time range mismatch',name,action_ranges)
 # Exported world-model preview has Y-up geometry; correct the fixed presentation axis.
 roots=[o for o in bpy.context.scene.objects if o.parent is None]
 holder=bpy.data.objects.new('Presentation_Yup_to_Zup',None);bpy.context.scene.collection.objects.link(holder)
 for root in roots:root.parent=holder
 holder.rotation_euler.x=math.pi/2
 scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100;scene.render.fps=30;scene.render.image_settings.file_format='PNG';scene.world=bpy.data.worlds.new('Neutral studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.16,0.18,0.21,1);scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.8
 # The glTF importer adds an Icosphere used only as a bone display shape.
 # It is absent from the source GLB; including it at the origin distorts bounds.
 meshes=[o for o in scene.objects if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers)]
 helpers=[o for o in scene.objects if o.type=='MESH' and o not in meshes]
 for helper in helpers:helper.hide_render=True
 assert meshes,('No original skinned mesh',name)
 points=[];snapshots=[];frame_metrics=[];frame_count=round(clip['duration']*30)
 for frame in range(frame_count+1):
  scene.frame_set(frame);deps=bpy.context.evaluated_depsgraph_get();snap=[]
  for o in meshes:
   e=o.evaluated_get(deps);m=e.to_mesh();v=[e.matrix_world@x.co for x in m.vertices];points.extend(v);snap.extend(tuple(x) for x in v);e.to_mesh_clear()
  assert all(math.isfinite(value) for xyz in snap for value in xyz),('Invalid vertex position',name,frame)
  snapshots.append(snap)
  frame_metrics.append({'frame':frame,'time':frame/30,'bounds_min':[min(v[k] for v in snap) for k in range(3)],'bounds_max':[max(v[k] for v in snap) for k in range(3)]})
 delta=max((Vector(a)-Vector(b)).length for a,b in zip(snapshots[0],snapshots[frame_count//2]));assert delta>.00001,('STATIC MESH',name,delta)
 loop_delta=max((Vector(a)-Vector(b)).length for a,b in zip(snapshots[0],snapshots[-1]))
 low=Vector([min(v[k] for v in points) for k in range(3)]);high=Vector([max(v[k] for v in points) for k in range(3)]);center=(low+high)*.5;extent=max(high-low)
 bpy.ops.object.camera_add(location=center+Vector((1.25,-1.7,1.05))*extent);camera=bpy.context.object;camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=extent*1.65;scene.camera=camera
 for loc,power,size in [((3,-4,6),1300,5),((-4,-1,2),700,4),((1,4,5),1000,3)]:
  bpy.ops.object.light_add(type='AREA',location=center+Vector(loc)*extent*.6);o=bpy.context.object;o.data.energy=power*max(extent,1)**2*.15;o.data.shape='DISK';o.data.size=size*extent*.5;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
 # Geometry-derived framing is deterministic; never apply a pixel crop repeatedly.
 scene.view_settings.view_transform='Standard';scene.render.film_transparent=False;out=folder/'frames';out.mkdir(exist_ok=True)
 materials=[m for o in meshes for m in o.data.materials if m]
 texture_names=sorted({n.image.name for m in materials if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image})
 assert texture_names,('Original texture is missing',name)
 evidence={'model':name,'clip':clip['name'],'duration':clip['duration'],'source_clip_id':clip['source_clip_id'],'source_bundle':clip['source_bundle'],'animated_joints':len(clip['frames'][0]['pose']),'mesh_vertex_delta_midframe':delta,'loop_endpoint_vertex_delta':loop_delta,'bounds':[list(low),list(high)],'fixed_camera':True,'camera_framing':'all-frame original skinned-mesh bounds; importer helpers excluded','game_camera_verified':False,'particles_restored':False,'original_shader_restored':False,'frames':frame_count,'source_meshes':[o.name for o in meshes],'excluded_importer_helpers':[o.name for o in helpers],'original_texture_images':texture_names,'imported_action_frame_ranges':action_ranges,'frame_zero_is_source_time_zero':True,'source_files_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [folder/(name+'.glb'),folder/'original_walk_samples.json']},'frame_metrics':frame_metrics}
 (folder/'playback_evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8');print('MOTION_EVIDENCE',json.dumps(evidence),flush=True)
 for frame in range(frame_count):
  scene.frame_set(frame);scene.render.filepath=str(out/('%04d.png'%(frame+1)));bpy.ops.render.render(write_still=True)
 scene['preview_target']=list(camera.location+camera.rotation_euler.to_matrix()@Vector((0,0,-1))*(Vector((1.25,-1.7,1.05))*extent).length)
 bpy.ops.wm.save_as_mainfile(filepath=str(folder/'original_motion_preview.blend'))
 print('RENDER_DONE',name,flush=True)
if __name__=='__main__':
 names=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['WorldTroopSkin_Dva02','WorldTroopSkin_Jingche']
 for name in names:render(name)
