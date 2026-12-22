"""动作「减晃」：把指定骨骼每帧的旋转往该骨骼的平均姿势收（幅度乘系数），可选整体慢放。用来压头 / 颈 / 胸的左右摆，让大头 Q 版的发髻不扫。blender -b --python ai3d_damp_motion.py -- <in.glb> <out.glb> --bones Head=0.35,Neck=0.35,Spine2=0.6 [--speed 0.85]"""
# 2026-10-21 X3 AI 3D 验收：Q 版头+发髻占身高 30%，头歪 1° 发髻顶就扫 ~0.8 cm；验收线发髻顶摆动 <= 身高 5%。
import bpy, sys, argparse, math
from mathutils import Quaternion, Matrix, Vector
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('dst')
ap.add_argument('--bones', default='Head=0.35,Neck=0.35')
ap.add_argument('--speed', type=float, default=1.0)   # <1 = slower
ap.add_argument('--stabilize', default='')   # e.g. Head=0.7 : per frame pull the bone's world up-axis back toward its average (keeps head level while torso sways)
ap.add_argument('--level', type=int, default=0)   # 1 = stabilize toward a laterally level head (removes a constant side tilt, e.g. walk head bias)
ap.add_argument('--abduct', default='')      # e.g. Left=-8,Right=6 : rotate upper arm about body front axis, + = away from body (deg)
a = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a.src)
sc = bpy.context.scene
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None:
        bpy.data.objects.remove(o)
A = next(o for o in sc.objects if o.type == 'ARMATURE')
P = 'mixamorig:' if 'mixamorig:Hips' in A.pose.bones else ''
act = A.animation_data.action
fac = {}
for kv in a.bones.split(','):
    if kv:
        k, v = kv.split('='); fac[P + k.strip()] = float(v)
for n, f in fac.items():
    paths = [f'pose.bones["{n}"].rotation_quaternion']
    fcs = sorted([fc for fc in act.fcurves if fc.data_path == paths[0]], key=lambda c: c.array_index)
    if len(fcs) != 4: print('skip', n); continue
    times = sorted({round(k.co.x, 4) for fc in fcs for k in fc.keyframe_points})
    qs = [Quaternion([fc.evaluate(t) for fc in fcs]).normalized() for t in times]
    ref = qs[0]; acc = Quaternion((0, 0, 0, 0))
    for q in qs:
        if q.dot(ref) < 0: q = -q
        acc = Quaternion([acc[i] + q[i] for i in range(4)])
    mean = acc.normalized()
    for fc in fcs: act.fcurves.remove(fc)
    pb = A.pose.bones[n]; pb.rotation_mode = 'QUATERNION'
    for t, q in zip(times, qs):
        if q.dot(mean) < 0: q = -q
        pb.rotation_quaternion = mean.slerp(q, f)
        pb.keyframe_insert('rotation_quaternion', frame=t)
    print('DAMPED', n, f, len(times))
def world_pass(bone, fn):
    pb = A.pose.bones[bone]
    fcs = [fc for fc in act.fcurves if fc.data_path == f'pose.bones["{bone}"].rotation_quaternion']
    times = sorted({round(k.co.x, 4) for fc in fcs for k in fc.keyframe_points})
    mats = []
    for t in times:
        sc.frame_set(int(t), subframe=t - int(t)); bpy.context.view_layer.update()
        mats.append((A.matrix_world @ pb.matrix).copy())
    new = [fn(i, m, mats) for i, m in enumerate(mats)]
    out = []
    for t, nm in zip(times, new):
        sc.frame_set(int(t), subframe=t - int(t)); bpy.context.view_layer.update()
        pb.matrix = A.matrix_world.inverted() @ nm; bpy.context.view_layer.update()
        out.append((t, pb.rotation_quaternion.copy()))
    for fc in fcs: act.fcurves.remove(fc)
    pb.rotation_mode = 'QUATERNION'
    for t, q in out:
        pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=t)
B = A.data.bones
lat = (A.matrix_world.to_3x3() @ (B[P + 'LeftUpLeg'].head_local - B[P + 'RightUpLeg'].head_local)); lat.z = 0; lat.normalize()
upv = Vector((0, 0, 1)); fwd_ax = upv.cross(lat).normalized()
for kv in [x for x in a.stabilize.split(',') if x]:
    k, v = kv.split('='); k = P + k.strip(); w = float(v)
    def fn(i, m, mats, w=w):
        ups = [x.to_3x3().col[1].normalized() for x in mats]
        mean = Vector((sum(u.x for u in ups), sum(u.y for u in ups), sum(u.z for u in ups))).normalized()
        if a.level:
            mean = (mean - lat * mean.dot(lat)).normalized()
        cur = m.to_3x3().col[1].normalized()
        q = cur.rotation_difference(mean); q = Quaternion().slerp(q, w)
        r = q.to_matrix().to_4x4() @ m.to_3x3().to_4x4(); r.translation = m.translation; return r
    world_pass(k, fn); print('STABILIZED', k, w)
for kv in [x for x in a.abduct.split(',') if x]:
    k, v = kv.split('='); side = k.strip(); deg = float(v)
    sgn = 1 if side == 'Left' else -1          # rotating about verified 2026-10-21: + = hand moves away from the body (walk +13/+16 took hand-skirt gap 3.8 -> 9.2 cm)
    def fn(i, m, mats, deg=deg, side=side):
        ax = fwd_ax if side == 'Left' else -fwd_ax
        R = Matrix.Rotation(math.radians(-deg), 4, ax)
        r = R @ m.to_3x3().to_4x4(); r.translation = m.translation; return r
    world_pass(P + side + 'Arm', fn); print('ABDUCT', side, deg)
if a.speed != 1.0:
    for fc in act.fcurves:
        for k in fc.keyframe_points:
            k.co.x /= a.speed; k.handle_left.x /= a.speed; k.handle_right.x /= a.speed
    print('SPEED', a.speed)
r = act.frame_range; sc.frame_start, sc.frame_end = int(r[0]), int(r[1] + 0.999)
bpy.ops.export_scene.gltf(filepath=a.dst, export_format='GLB', export_animations=True)
print('DONE', a.dst)
