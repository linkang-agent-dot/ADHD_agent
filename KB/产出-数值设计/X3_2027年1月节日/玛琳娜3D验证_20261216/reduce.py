import bpy as b,os
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=os.path.abspath('C_Wave.glb'))
o=next(x for x in b.context.scene.objects if x.name=='char1');arm=o.find_armature()
print('armature',arm.name,arm.animation_data.action)
b.ops.object.select_all(action='DESELECT')
o.select_set(True);arm.select_set(True)
b.context.view_layer.objects.active=o
mod=o.modifiers.new('test','DECIMATE');mod.ratio=.101;mod.use_collapse_triangulate=True
b.ops.object.modifier_move_to_index(modifier=mod.name,index=0);b.ops.object.modifier_apply(modifier=mod.name)
print('faces',len(o.data.polygons))
b.context.scene.frame_end=144
b.ops.export_scene.gltf(filepath=os.path.abspath('C_30k_Wave.glb'),export_format='GLB',use_selection=True,export_animations=True,export_image_format='AUTO',export_frame_range=True)
