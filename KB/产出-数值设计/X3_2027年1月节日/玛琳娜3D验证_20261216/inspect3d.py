import bpy as b,sys
b.ops.wm.read_factory_settings(use_empty=True)
p=sys.argv[-1]
if p.endswith('fbx'):b.ops.import_scene.fbx(filepath=p)
else:b.ops.import_scene.gltf(filepath=p)
for o in b.context.scene.objects:
 print(o.name,o.type,tuple(round(x,4) for x in o.dimensions),o.scale[:])
 if o.type=='MESH':
  print(len(o.data.vertices),len(o.data.polygons),len(o.vertex_groups),len(o.data.uv_layers),o.data.shape_keys)
  print([g.name for g in o.vertex_groups][:60])
 if o.type=='ARMATURE':print('rig',len(o.data.bones),[i.name for i in o.data.bones][:70])
for m in b.data.materials:
 print('mat',m.name,[(x.type,x.image.name if x.type=='TEX_IMAGE' and x.image else '') for x in m.node_tree.nodes] if m.use_nodes else 'none')
for im in b.data.images:print('img',im.name,im.size[:])
print('anims',[(a.name,a.frame_range[:]) for a in b.data.actions])
