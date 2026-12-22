# 坐着打盹：在坐姿循环上叠加 胸/颈/头 前倾 + 慢点头（整段 2 个周期，首尾相接）
import bpy, sys, math
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index('--') + 1:]
src, out_glb, sign = a[0], a[1], float(a[2]) if len(a) > 2 else 1.0
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=src)
arm = next(o for o in sc.objects if o.type == 'ARMATURE')
act = arm.animation_data.action; f0, f1 = map(int, act.frame_range)
P = 'mixamorig:'
pb = arm.pose.bones
sc.frame_set(f0)
W = arm.matrix_world
lft = (W @ pb[P + 'LeftUpLeg'].head) - (W @ pb[P + 'RightUpLeg'].head); lft.z = 0; lft.normalize()
plan = [('Spine2', 6, 0), ('Neck', 12, 1.5), ('Head', 16, 3.5)]  # (骨, 前倾度, 点头幅度)
N = f1 - f0
frames = {}
for f in range(f0, f1 + 1):
    sc.frame_set(f); bpy.context.view_layer.update()
    ph = 2 * math.pi * 2 * (f - f0) / N
    for nm, base, nod in plan:
        b = pb[P + nm]
        M = W @ b.matrix; h = M.translation.copy()
        ang = math.radians(sign * (base + nod * (0.5 - 0.5 * math.cos(ph))))
        R = Matrix.Translation(h) @ Matrix.Rotation(ang, 4, lft) @ Matrix.Translation(-h)
        b.matrix = W.inverted() @ (R @ M)
        bpy.context.view_layer.update()
        frames.setdefault(nm, {})[f] = b.rotation_quaternion.copy()
for nm, d in frames.items():
    b = pb[P + nm]
    for f, q in d.items():
        b.rotation_quaternion = q; b.keyframe_insert('rotation_quaternion', frame=f)
bpy.ops.export_scene.gltf(filepath=out_glb, export_format='GLB', export_animations=True)
print('DOZE ok', f0, f1)
