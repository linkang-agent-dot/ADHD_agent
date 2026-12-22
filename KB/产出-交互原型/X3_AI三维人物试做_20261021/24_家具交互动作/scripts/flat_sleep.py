"""直腿平躺睡觉循环：在现用仰躺睡觉循环上，保留骨盆/脊柱/颈/头的呼吸动画（含枕头抬头），
腿改成伸直并拢（UpLeg/Leg/Foot/ToeBase 回静止姿势 + 膝微屈 --knee 度），手臂改成贴身放两侧（世界方向瞄准），
再绕骨盆横轴调骨盆俯仰，让脚跟和背部一样贴床；时长重采样到 --sec 秒（首 = 末）。
blender -b --python flat_sleep.py -- <sleep.glb> <out.glb> [--sec 5.5] [--knee 6] [--arm_out 12] [--elbow 15]"""
import bpy, sys, math, argparse
from mathutils import Vector, Matrix, Quaternion
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst')
ap.add_argument('--sec', type=float, default=5.5); ap.add_argument('--knee', type=float, default=6)
ap.add_argument('--arm_out', type=float, default=12); ap.add_argument('--elbow', type=float, default=15)
ap.add_argument('--leg_drop', type=float, default=0); ap.add_argument('--keep_spine', type=int, default=0); ap.add_argument('--no_pitch', type=int, default=0); ap.add_argument('--head_rest', type=int, default=0); ap.add_argument('--breath', type=float, default=1.5); ap.add_argument('--cycles', type=int, default=2)
a = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 24
bpy.ops.import_scene.gltf(filepath=a.src)
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None: bpy.data.objects.remove(o)
A = next(o for o in sc.objects if o.type == 'ARMATURE'); M = A.matrix_world; Mi = M.inverted()
mesh = next(o for o in sc.objects if o.type == 'MESH')
PB = {b.name.split(':')[-1]: b for b in A.pose.bones}
src = A.animation_data.action; f0, f1 = src.frame_range
N = int(round(a.sec * 24)) + 1
# 1) 采样（重采样到 N 帧，首末同为源首帧=源末帧）
smp = []
for i in range(N):
    t = f0 + (f1 - f0) * i / (N - 1); fi = int(math.floor(t)); sc.frame_set(fi, subframe=t - fi)
    smp.append({n: (p.location.copy(), p.rotation_quaternion.copy(), p.scale.copy()) for n, p in PB.items()})
A.animation_data.action = None
LEG = [s + n for s in ('Left', 'Right') for n in ('UpLeg', 'Leg', 'Foot', 'ToeBase')]
def apply(fr, ph=0.0):
    for n, p in PB.items():
        lo, ro, so = fr[n]; p.location = lo; p.rotation_quaternion = ro; p.scale = so
    for n in (('LeftShoulder', 'RightShoulder') if a.keep_spine else ('Spine', 'Spine1', 'Spine2', 'LeftShoulder', 'RightShoulder')):   # 肩也回静止（旧睡姿手枕脑后，肩是耸起的）； 脊柱拉直（去掉旧睡姿的蜷背/抬上身），叠呼吸
        PB[n].rotation_quaternion = Quaternion()
    if a.head_rest:
        PB['Neck'].rotation_quaternion = Quaternion(); PB['Head'].rotation_quaternion = Quaternion()
    br = math.radians(a.breath) * math.sin(2 * math.pi * a.cycles * ph)
    q1 = Quaternion((1, 0, 0), br); q2 = Quaternion((1, 0, 0), br * 0.8)
    PB['Spine1'].rotation_quaternion = PB['Spine1'].rotation_quaternion @ q1; PB['Spine2'].rotation_quaternion = PB['Spine2'].rotation_quaternion @ q2
    for n in LEG:
        PB[n].rotation_quaternion = Quaternion()
    for s in ('Left', 'Right'):  # 膝微屈（绕小腿骨局部 X）
        PB[s + 'Leg'].rotation_quaternion = Quaternion((1, 0, 0), math.radians(a.knee))
    bpy.context.view_layer.update()
    if a.leg_drop:  # 大腿往床面方向压（裙子蓬的角色平躺时腿会悬空）
        for sd in ('Left', 'Right'):
            pb = PB[sd + 'UpLeg']; m = M @ pb.matrix; cur = Vector(m.col[1][:3]).normalized()
            hz = cur.copy(); hz.z = 0; hz.normalize()
            tgt = (hz * math.cos(math.radians(a.leg_drop)) - Vector((0, 0, 1)) * math.sin(math.radians(a.leg_drop))).normalized()
            q = cur.rotation_difference(tgt); h = m.translation.copy()
            pb.matrix = Mi @ (Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ m); bpy.context.view_layer.update()
    # 身体坐标：轴向(头->脚)、侧向、离床方向
    hip = M @ PB['Hips'].head; neck = M @ PB['Neck'].head
    down = (hip - neck).normalized()
    lat = ((M @ PB['RightUpLeg'].head) - (M @ PB['LeftUpLeg'].head)).normalized()
    up = Vector((0, 0, 1))
    for s, sg in (('Left', -1), ('Right', 1)):
        out = lat * sg
        tgt_up = (down * math.cos(math.radians(a.arm_out)) + out * math.sin(math.radians(a.arm_out))).normalized()
        tgt_fo = (tgt_up * math.cos(math.radians(a.elbow)) + up * math.sin(math.radians(a.elbow)) * 0.4 - out * math.sin(math.radians(a.elbow)) * 0.6).normalized()
        for bn, tgt in ((s + 'Arm', tgt_up), (s + 'ForeArm', tgt_fo), (s + 'Hand', tgt_fo)):
            pb = PB[bn]; m = M @ pb.matrix; cur = Vector(m.col[1][:3]).normalized()
            q = cur.rotation_difference(tgt); h = m.translation.copy()
            nm = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ m
            pb.matrix = Mi @ nm; bpy.context.view_layer.update()
            if DBG: print('AIM', bn, tuple(round(x, 2) for x in tgt), tuple(round(x, 2) for x in Vector((M @ pb.matrix).col[1][:3]).normalized()))
DBG = True
def lows():
    dg = bpy.context.evaluated_depsgraph_get(); oe = mesh.evaluated_get(dg); me = oe.to_mesh()
    hip = M @ PB['Hips'].head; neck = M @ PB['Neck'].head; ax = (neck - hip); L = ax.length; ax.normalize()
    back, heel = 9, 9
    for v in me.vertices:
        p = oe.matrix_world @ v.co; s = (p - hip).dot(ax)
        if -0.05 < s < L: back = min(back, p.z)
        if s < -0.55: heel = min(heel, p.z)
    oe.to_mesh_clear(); return back, heel, hip
# 2) 骨盆俯仰修正：让「颈 -> 骨盆」连线水平（躯干和床面平行；腿另由 --leg_drop 往床面压）
apply(smp[0]); back, heel, hip = lows()
neck = M @ PB['Neck'].head; ank = M @ PB['Hips'].head
v = ank - neck; lat = v.cross(Vector((0, 0, 1))); lat.normalize()
ang = math.atan2(v.z, math.hypot(v.x, v.y))   # 脚端相对颈的仰角
best = None
for sgn in (1, -1):
    Rm = Matrix.Translation(hip) @ Matrix.Rotation(sgn * ang, 4, lat) @ Matrix.Translation(-hip)
    mh = M @ PB['Hips'].matrix; PB['Hips'].matrix = Mi @ (Rm @ mh); bpy.context.view_layer.update()
    n2 = M @ PB['Neck'].head; a2 = M @ PB['Hips'].head
    e = abs(a2.z - n2.z); best = (e, sgn) if best is None or e < best[0] else best
    apply(smp[0])
ROT = Matrix() if a.no_pitch else Matrix.Translation(hip) @ Matrix.Rotation(best[1] * ang, 4, lat) @ Matrix.Translation(-hip)
DBG = False
print(f'PITCHFIX rot {math.degrees(best[1]*ang):+.1f}deg residual {best[0]:.3f}')
# 3) 写新动作
act = bpy.data.actions.new('flat_sleep'); A.animation_data.action = act
for i, fr in enumerate(smp):
    apply(fr, i / (N - 1))
    mh = M @ PB['Hips'].matrix; PB['Hips'].matrix = Mi @ (ROT @ mh); bpy.context.view_layer.update()
    # 腿/臂已在 apply 里相对骨盆设好，骨盆转动后重新瞄准手臂
    for s in ('Left', 'Right'):
        pass
    for n, p in PB.items():
        for path in ('location', 'rotation_quaternion', 'scale'): p.keyframe_insert(path, frame=i)
sc.frame_start, sc.frame_end = 0, N - 1
sc.frame_set(0); b, h, _ = lows()
print(f'FLAT frames {N} back_low {b:.3f} heel_low {h:.3f}')
for x in list(bpy.data.actions):
    if x is not act: bpy.data.actions.remove(x)
bpy.ops.export_scene.gltf(filepath=a.dst, export_format='GLB', export_animations=True)
