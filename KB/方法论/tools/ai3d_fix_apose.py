"""修 Tripo rig_model 套 Mixamo 动作后「手臂不像人」：动作库按 T-pose 静止姿势写的局部旋转被原样拷到 A-pose 静止骨骼上，手臂多拧 60°+。本脚本把肩/上臂/前臂/手的局部旋转按「A→T 静止姿势差」换算回来。blender -b --python ai3d_fix_apose.py -- <in.glb> <out.glb> [out.fbx]"""
# Root cause (2026-10-21, X3 AI 3D 试做): rig_model(tripo, animation=mixamo:<id>) bakes the clip by copying
# Mixamo local rotations (authored against a T-pose rest) onto the Tripo skeleton whose rest is the input
# image's A-pose. Arms end up swung ~65 deg (hands behind the hips, elbows/palms turned out).
# Fix: for each arm bone b, build the T-pose rest Rt_b = Delta_b * Ra_b (minimal rotation that lays the bone
# along the body's lateral axis) and convert every key:  Basis' = (Ra_p^-1 Ra_b)^-1 (Rt_p^-1 Rt_b) Basis
import bpy, sys, math
from mathutils import Vector, Matrix

a = sys.argv[sys.argv.index('--') + 1:]
src, dst = a[0], a[1]
dst_fbx = a[2] if len(a) > 2 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
for o in list(sc.objects):  # Tripo stray bone-shape icosphere
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None:
        bpy.data.objects.remove(o)
A = next(o for o in sc.objects if o.type == 'ARMATURE')
P = 'mixamorig:' if 'mixamorig:LeftArm' in A.data.bones else ''
B = A.data.bones
lat = (B[P + 'LeftUpLeg'].head_local - B[P + 'RightUpLeg'].head_local).normalized()  # points to character's left
up = (B[P + 'Head'].head_local - B[P + 'Hips'].head_local); up = (up - lat * up.dot(lat)).normalized()

CHAIN = ['Shoulder', 'Arm', 'ForeArm', 'Hand']
Ra = {b.name: b.matrix_local.to_3x3() for b in B}
Rt = dict(Ra)
for side, sgn in (('Left', 1), ('Right', -1)):
    for c in CHAIN:
        n = P + side + c
        if n not in B: continue
        y = Ra[n].col[1].normalized()
        # v3 (2026-10-21 验收 #3)：每侧按自己的实际静止角估，只在「正面平面」里绕身体前后轴转平，
        # 不再用最短旋转（最短旋转会把骨骼的前后分量 / 滚转一起拧，左臂因此多纠 ~20°）
        fwd_ax = up.cross(lat).normalized()
        yf = (y - fwd_ax * y.dot(fwd_ax)).normalized()          # projection on the frontal plane
        ang = yf.angle(lat * sgn)
        sign = 1 if yf.cross(lat * sgn).dot(fwd_ax) > 0 else -1
        Rt[n] = Matrix.Rotation(sign * ang, 3, fwd_ax) @ Ra[n]
        print('REST', n, 'frontal-plane angle to T', round(math.degrees(ang), 1))

def rel(R, n):
    p = B[n].parent
    return (R[p.name].inverted() @ R[n]) if p else R[n]

C = {}
for side in ('Left', 'Right'):
    for c in CHAIN:
        n = P + side + c
        if n in B:
            C[n] = rel(Ra, n).inverted() @ rel(Rt, n)

act = A.animation_data.action
f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
# collect keyed times (glb keys sit on fractional frames such as 0.8 -> sample at exact sub-frames)
times = set()
for fc in act.fcurves:
    for n in C:
        if fc.data_path.startswith(f'pose.bones["{n}"]'):
            times.update(round(k.co.x, 4) for k in fc.keyframe_points)
times = sorted(times) or [float(f) for f in range(f0, f1 + 1)]
frames = times
vals = {}
for t in times:
    sc.frame_set(int(t), subframe=t - int(t))
    for n, Cm in C.items():
        pb = A.pose.bones[n]
        q = pb.rotation_quaternion.copy() if pb.rotation_mode == 'QUATERNION' else pb.rotation_euler.to_quaternion()
        vals[(t, n)] = (Cm @ q.to_matrix()).to_quaternion()
# drop the old rotation curves of these bones, then write corrected keys at the same times
for fc in list(act.fcurves):
    for n in C:
        if fc.data_path in (f'pose.bones["{n}"].rotation_quaternion', f'pose.bones["{n}"].rotation_euler'):
            act.fcurves.remove(fc); break
for (t, n), q in vals.items():
    pb = A.pose.bones[n]; pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = q
    pb.keyframe_insert('rotation_quaternion', frame=t)
print('FIXED bones', list(C), 'frames', len(frames))
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_animations=True)
if dst_fbx:
    bpy.ops.export_scene.fbx(filepath=dst_fbx, add_leaf_bones=False, bake_anim=True, path_mode='COPY', embed_textures=True)
print('DONE', dst)
