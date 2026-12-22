"""把动作末帧不是整数的源动作（调参台导出的 walk 28.8 / pet 61.6）按比例拉到整数末帧（<1% 变速），
否则 ai3d_retarget_mixamo.py 按 int() 截断会丢最后 0.8 帧、循环接缝跳一下。
blender -b --python stretch_to_int.py -- <in.glb> <out.glb>"""
import bpy, sys, math
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
sc = bpy.context.scene
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None:
        bpy.data.objects.remove(o)
A = next(o for o in sc.objects if o.type == 'ARMATURE')
act = A.animation_data.action
e = act.frame_range[1]; k = math.ceil(e - 1e-6) / e
for fc in act.fcurves:
    for kp in fc.keyframe_points:
        kp.co.x *= k; kp.handle_left.x *= k; kp.handle_right.x *= k
    fc.update()
print('stretch', e, '->', tuple(act.frame_range), 'k', k)
bpy.ops.export_scene.gltf(filepath=a[1], export_format='GLB', export_animations=True)
