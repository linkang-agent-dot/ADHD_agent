"""把 Tripo 出的绑骨模型统一缩放到指定身高（默认 1.70，和第一款 kr 一致 ⇒ Unity 里同一个缩放 0.906、同一套座面/床面高度）。
blender -b --python scale_to_height.py -- <in.glb> <out.glb> [1.70]"""
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
H = float(a[2]) if len(a) > 2 else 1.70
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
sc = bpy.context.scene
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None: bpy.data.objects.remove(o)
A = next(o for o in sc.objects if o.type == 'ARMATURE'); M = [o for o in sc.objects if o.type == 'MESH']
zs = [(o.matrix_world @ v.co).z for o in M for v in o.data.vertices]; h0 = max(zs) - min(zs)
k = H / h0
bpy.ops.object.select_all(action='DESELECT')
A.scale = (k, k, k); bpy.context.view_layer.update()
for o in [A] + M: o.select_set(True)
bpy.context.view_layer.objects.active = A
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.context.view_layer.update()
zs = [(o.matrix_world @ v.co).z for o in M for v in o.data.vertices]
print('SCALE', round(h0, 4), '->', round(max(zs) - min(zs), 4), 'k', round(k, 4), 'hips', tuple(round(x, 3) for x in A.data.bones['mixamorig:Hips'].head_local))
bpy.ops.export_scene.gltf(filepath=a[1], export_format='GLB')
