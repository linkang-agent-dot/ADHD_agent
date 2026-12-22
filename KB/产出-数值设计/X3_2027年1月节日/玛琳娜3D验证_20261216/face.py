import bpy as b,os
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=os.path.abspath('C_Wave.glb'))
o=next(x for x in b.context.scene.objects if x.name=='char1');arm=o.find_armature()
print('armature',arm.name,arm.animation_data.action)
b.ops.object.select_all(action='DESELECT')
o.select_set(True);arm.select_set(True)
b.context.view_layer.objects.active=o
mod=o.modifiers.new('test','DECIMATE');mod.ratio=.135;mod.use_collapse_triangulate=True
group=o.vertex_groups.new(name='body')
from mathutils import Vector
for v in o.data.vertices:
 p=o.matrix_world @ v.co
 r=((p.x/.137)**2+((p.z-1.48)/.169)**2+((p.y+.110)/.117)**2)**.5
 group.add([v.index],min(1.,max(0.,(r-.92)*2.2)),'REPLACE')
mod.vertex_group=group.name;mod.vertex_group_factor=2.8
b.ops.object.modifier_move_to_index(modifier=mod.name,index=0);b.ops.object.modifier_apply(modifier=mod.name)
if o.vertex_groups.get('body'):o.vertex_groups.remove(o.vertex_groups['body'])
print('faces',len(o.data.polygons))
b.context.scene.frame_end=144
b.ops.export_scene.gltf(filepath=os.path.abspath('C_Face_Wave.glb'),export_format='GLB',use_selection=True,export_animations=True,export_image_format='AUTO',export_frame_range=True)


