"""动作 FBX 的骨架对象缩放不是 1 时（如第一版 kr_walk：骨架 ×1.719、骨骼内部缩小抵消）：把它的动作搬到标准骨架（另一个缩放=1 的同骨 FBX）上，
位移曲线 × 缩放，旋转不变 → 导 glb。否则 Unity Generic 动画按内部骨骼尺寸驱动模型，切到这个动作人会缩一圈。
blender -b --python fbx_apply_armature_scale.py -- <动作.fbx> <标准骨架.fbx> <out.glb>"""
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=a[1])
base = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
before = set(bpy.context.scene.objects)
bpy.ops.import_scene.fbx(filepath=a[0])
new = [o for o in bpy.context.scene.objects if o not in before]
src = next(o for o in new if o.type == 'ARMATURE')
s = src.scale.x
act = src.animation_data.action.copy()
for fc in act.fcurves:
    if fc.data_path.endswith('.location'):
        for k in fc.keyframe_points:
            k.co[1] *= s; k.handle_left[1] *= s; k.handle_right[1] *= s
if not base.animation_data: base.animation_data_create()
base.animation_data.action = act
f0, f1 = act.frame_range; bpy.context.scene.frame_start, bpy.context.scene.frame_end = int(f0), int(f1)
for o in new: bpy.data.objects.remove(o)
print('RETARGET scale', round(s, 4), 'frames', int(f0), int(f1))
bpy.ops.export_scene.gltf(filepath=a[2], export_format='GLB')
