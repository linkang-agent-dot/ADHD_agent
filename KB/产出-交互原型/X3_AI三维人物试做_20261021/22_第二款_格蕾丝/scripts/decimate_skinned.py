"""带骨骼的 glb 减面（保留权重和动作）→ glb。Decimate 放到修改器栈第一位再应用，避免把当前姿势烤进网格。
blender -b --python decimate_skinned.py -- <in.glb> <out.glb> <目标三角面>"""
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]
src, dst, target = a[0], a[1], int(a[2])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
ms = [o for o in sc.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)]
tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
tot = sum(tri(o) for o in ms)
for o in ms:
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('Dec', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = min(1.0, target / tot); m.use_collapse_triangulate = True
    bpy.ops.object.modifier_move_to_index(modifier='Dec', index=0)
    bpy.ops.object.modifier_apply(modifier='Dec')
new = sum(tri(o) for o in ms)
A = next(o for o in sc.objects if o.type == 'ARMATURE')
act = A.animation_data.action if A.animation_data else None
info = ''
if act:
    for fc in act.fcurves:
        if fc.data_path == 'pose.bones["mixamorig:Hips"].location':
            v = [k.co[1] for k in fc.keyframe_points]; info += ' hips[%d] %.3f..%.3f' % (fc.array_index, min(v), max(v))
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB')
print('DECIMATED', tot, '->', new, dst, info)
