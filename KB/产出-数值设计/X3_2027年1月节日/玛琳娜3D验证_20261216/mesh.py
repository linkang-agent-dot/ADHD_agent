import bpy as b,sys,numpy as np,os
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
p=os.path.abspath(sys.argv[-2]);k=sys.argv[-1]
if p.lower().endswith('fbx'):b.ops.import_scene.fbx(filepath=p)
else:b.ops.import_scene.gltf(filepath=p)
for s in b.context.scene.objects:
 if s.type=='ARMATURE':
  print('rig',s.name,len(s.data.bones))
  for bn in s.data.bones:
   if any(q in bn.name.lower() for q in ('head','neck','spine','foot','hand','pelvis','hips')) and not 'finger' in bn.name.lower():print(bn.name, (s.matrix_world@bn.head_local)[:])
for im in b.data.images:print('image',im.name,im.size[:])
for ii,s in enumerate([o for o in b.context.scene.objects if o.type=='MESH']):
 me=s.data;me.calc_loop_triangles();n=len(me.vertices);v=np.empty(n*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
 M=np.array(s.matrix_world);v=v@M[:3,:3].T+M[:3,3]
 print('mesh',ii,s.name,n,len(me.loop_triangles),np.min(v,0),np.max(v,0),len(me.materials),len(me.uv_layers),len(me.shape_keys.key_blocks) if me.shape_keys else 0)
 if not me.uv_layers:continue
 nor=np.empty(n*3,'f');me.vertices.foreach_get('normal',nor);nor=nor.reshape(-1,3)@np.linalg.inv(M[:3,:3]);nor/=np.maximum(1e-8,np.linalg.norm(nor,axis=1)[:,None])
 uv=np.empty(len(me.loops)*2,'f');me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
 f=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',f)
 l=np.empty_like(f);me.loop_triangles.foreach_get('loops',l)
 mi=np.empty(len(f)//3,np.int32);me.loop_triangles.foreach_get('material_index',mi)
 for j,m in enumerate(me.materials):
  if not m or not m.use_nodes:continue
  links=[x for x in m.node_tree.links if x.to_socket.name=='Base Color' and x.from_node.type=='TEX_IMAGE']
  im=links[0].from_node.image if links else next((x.image for x in m.node_tree.nodes if x.type=='TEX_IMAGE'),None)
  stem=k+'_'+str(ii)+'_'+str(j)
  if im and k!='A':
   print(stem,im.name,im.size[:]);im.save_render(os.path.abspath(stem+'.png'),scene=b.context.scene) if False else None
   if im.packed_file:open(stem+'.png','wb').write(im.packed_file.data)
   else:im.file_format='PNG';im.filepath_raw=os.path.abspath(stem+'.png');im.save()
  a=(mi==j).repeat(3);np.savez(stem+'.npz',v=v,n=nor,f=f[a],uv=uv[l[a]])
