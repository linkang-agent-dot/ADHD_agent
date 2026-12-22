"""家具交互动作合成（一个角色一套）。输入都来自该角色 Unity 现用链的 glb（骨架缩放=1）；坐下/站起已先用 hips_edit.py --rot 90 修过根位移方向。
产出（glb，下一步走 export_unity_fbx.py）：
  stand_to_sit   = Mixamo stand_to_sit 原片（骨盆后移+下降，自带位移）
  sit_loop       = 现用坐循环，水平平移到 stand_to_sit 末帧骨盆处（接缝 0）
  sit_to_stand   = Mixamo sit_to_stand，水平平移使首帧骨盆 = stand_to_sit 末帧骨盆
  get_into_bed   = A 段：stand_to_sit 背对床长边往后坐，按下降比例把骨盆抬到「坐床沿」高度（床面 - 坐姿臀底高）
                   B 段：坐床沿姿势 -> 仰躺姿势（逐骨四元数插值 + 骨盆世界变换插值：转 90 度躺成与床长边平行、骨盆移到床中线）
  sleep_loop     = 现用睡觉循环（仰躺呼吸），整体转向/平移到 get_into_bed 末帧位置（首帧 = get_into_bed 末帧）
  get_out_of_bed = 仰躺 -> sit_to_stand 首帧坐姿（放在床沿），再接 sit_to_stand，骨盆抬高量随起身比例回到 0
角色坐标：x 右、y 上、z 前（静止姿势朝向），根 = 骨架原点。
blender -b --python compose.py -- --sitdown a.glb --standup b.glb --sit c.glb --sleep d.glb --out <dir> --prefix kr
   [--bed 0.45] [--edge_gap 0.12] [--bed_w 1.4] [--head right] [--tB 40] [--tB2 40] [--hips_to_mid 0.15]"""
import bpy, sys, os, math, argparse, json
from mathutils import Vector, Matrix, Quaternion
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser()
for k in ('sitdown', 'standup', 'sit', 'sleep', 'out', 'prefix'): ap.add_argument('--' + k, required=True)
ap.add_argument('--bed', type=float, default=0.45); ap.add_argument('--edge_gap', type=float, default=0.12)
ap.add_argument('--bed_w', type=float, default=1.4); ap.add_argument('--head', default='right')
ap.add_argument('--tB', type=int, default=40); ap.add_argument('--tB2', type=int, default=40); ap.add_argument('--hips_to_mid', type=float, default=0.15)
ap.add_argument('--lift', type=float, default=0.04); ap.add_argument('--seat', type=float, default=0.45); ap.add_argument('--back_lo', type=float, default=0.25); ap.add_argument('--back_hi', type=float, default=0.9)
a = ap.parse_args(argv); os.makedirs(a.out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 24
def imp(p):
    before = set(sc.objects); bpy.ops.import_scene.gltf(filepath=p)
    new = [o for o in sc.objects if o not in before]; return next(o for o in new if o.type == 'ARMATURE'), new
A, base_objs = imp(a.sitdown)
for o in list(sc.objects):
    if o.name.lower().startswith('ico'): bpy.data.objects.remove(o)
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None: bpy.data.objects.remove(o)
acts = {'sitdown': A.animation_data.action}
for k in ('standup', 'sit', 'sleep'):
    o, new = imp(getattr(a, k)); acts[k] = o.animation_data.action; acts[k].use_fake_user = True
    for x in new: bpy.data.objects.remove(x)
acts['sitdown'].use_fake_user = True
M = A.matrix_world.copy(); Mi = M.inverted()
db = {b.name.split(':')[-1]: b for b in A.data.bones}
PB = {b.name.split(':')[-1]: b for b in A.pose.bones}
l = M @ db['LeftUpLeg'].head_local; r = M @ db['RightUpLeg'].head_local
U = Vector((0, 0, 1)); F = U.cross(r - l); F.z = 0; F.normalize(); R = F.cross(U).normalized()
O = M.translation.copy()
def cw(x, y, z): return O + R * x + U * y + F * z
def wc(v): d = v - O; return Vector((d.dot(R), d.dot(U), d.dot(F)))
H = PB['Hips']; mesh = next(o for o in sc.objects if o.type == 'MESH' and o.parent == A or (o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)))
def sample(act):
    A.animation_data.action = act; f0, f1 = int(round(act.frame_range[0])), int(round(act.frame_range[1])); out = []
    for fr in range(f0, f1 + 1):
        sc.frame_set(fr)
        loc = {n: (p.location.copy(), p.rotation_quaternion.copy(), p.scale.copy()) for n, p in PB.items()}
        out.append({'b': loc, 'H': (M @ H.matrix).copy(), 'head': (M @ PB['Head'].head).copy()})
    return out
def seat_bottom(act, fr):
    A.animation_data.action = act; sc.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get()
    oe = mesh.evaluated_get(dg); me = oe.to_mesh(); hp = M @ H.head
    zs = [(oe.matrix_world @ v.co) for v in me.vertices]; oe.to_mesh_clear()
    near = [p.z for p in zs if math.hypot(p.x - hp.x, p.y - hp.y) < 0.15]
    return min(near), hp.z, min(p.z for p in zs)
S = {k: sample(v) for k, v in acts.items()}
ROOT0 = S['sitdown'][0]['b']['Root']  # Root 骨全程固定（不同源片 Root 静止值有微差，插值会产生 Root 位移曲线）
print('ROOTS', {k: tuple(round(x, 4) for x in v[0]['b']['Root'][0]) for k, v in S.items()})
sd_last = int(round(acts['sitdown'].frame_range[1])); sb, hz, _ = seat_bottom(acts['sitdown'], sd_last)
def body_low(act, fr):  # 躺姿贴床点 = 背部（沿身体轴 back_lo~back_hi × 骨盆到颈、侧向 ±0.1 m）最低点；默认 0.25~0.9 = 上背/肩胛；
    # 不用全身最低点：长裙裙摆（还保持站立时的喇叭形）、发辫、发髻、帽檐都会比背更低，按它们对齐背会悬空
    A.animation_data.action = act; sc.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get()
    oe = mesh.evaluated_get(dg); me = oe.to_mesh(); hp = M @ H.head; nk = M @ PB['Neck'].head; ax = nk - hp; L = ax.length; ax.normalize()
    lt = ((M @ PB['RightUpLeg'].head) - (M @ PB['LeftUpLeg'].head)).normalized()
    z = 9
    for v in me.vertices:
        p = oe.matrix_world @ v.co; s_ = (p - hp).dot(ax)
        if a.back_lo * L < s_ < a.back_hi * L and abs((p - hp).dot(lt)) < 0.1: z = min(z, p.z)
    oe.to_mesh_clear(); return z
sleep_low = body_low(acts['sleep'], int(round(acts['sleep'].frame_range[0])))
print(f'SEAT bottom {sb:.3f} hips {hz:.3f}; sleep lowest {sleep_low:.3f}')
dz_edge = a.bed - sb
def shifted(frames, dvec):
    out = []
    for f in frames:
        g = dict(f); m = f['H'].copy(); m.translation = m.translation + dvec; g['H'] = m; g['head'] = f['head'] + dvec; out.append(g)
    return out
def xform(frames, T):
    out = []
    for f in frames:
        g = dict(f); g['H'] = T @ f['H']; g['head'] = T @ f['head']; out.append(g)
    return out
def hor(v): v = v.copy(); v.z = 0; return v
def raise_down(frames, dz):   # 坐下：抬高量随下降比例 0 -> dz
    h0 = frames[0]['H'].translation.z; h1 = frames[-1]['H'].translation.z; out = []
    for f in frames: out += shifted([f], Vector((0, 0, dz * max(0.0, min(1.0, (h0 - f['H'].translation.z) / (h0 - h1))))))
    return out
def raise_up(frames, dz):     # 站起：抬高量随上升比例 dz -> 0
    g0 = frames[0]['H'].translation.z; g1 = frames[-1]['H'].translation.z; out = []
    for f in frames: out += shifted([f], Vector((0, 0, dz * (1 - max(0.0, min(1.0, (f['H'].translation.z - g0) / (g1 - g0)))))))
    return out
dz_seat = a.seat - sb
stand_to_sit = raise_down(S['sitdown'], dz_seat)
p_sit = stand_to_sit[-1]['H'].translation
sit_loop = shifted(S['sit'], p_sit - S['sit'][0]['H'].translation)
sit_to_stand = raise_up(shifted(S['standup'], hor(p_sit - S['standup'][0]['H'].translation)), dz_seat)
A_seg = raise_down(S['sitdown'], dz_edge)
edge_H = A_seg[-1]['H']
pc = wc(edge_H.translation); edge_z = pc.z + a.edge_gap; mid_z = edge_z - a.bed_w / 2
hd = R if a.head == 'right' else -R
s0 = S['sleep'][0]; dsl = hor(s0['head'] - s0['H'].translation).normalized()
ang = math.atan2(dsl.cross(hd).z, dsl.dot(hd))
target_hips = cw(pc.x, 0, mid_z) - hd * a.hips_to_mid; target_hips.z = s0['H'].translation.z + (a.bed - sleep_low)  # 睡姿最低点贴床面
ps = s0['H'].translation.copy()
T = Matrix.Translation(target_hips) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Translation(-ps)
sleep_loop = xform(S['sleep'], T)
def ss(t): t = max(0.0, min(1.0, t)); return t * t * t * (t * (6 * t - 15) + 10)
def qslerp(q1, q2, t):
    if q1.dot(q2) < 0: q2 = -q2
    return q1.slerp(q2, t)
def blend(fa, fb, n, lift):
    out = []
    qa = fa['H'].to_quaternion(); qb = fb['H'].to_quaternion(); ta = fa['H'].translation; tb = fb['H'].translation
    for i in range(1, n + 1):
        t = ss(i / n); b = {}
        for k in fa['b']:
            la, ra, sa = fa['b'][k]; lb, rb, sb_ = fb['b'][k]
            b[k] = (la.lerp(lb, t), qslerp(ra, rb, t), sa.lerp(sb_, t))
        tr = ta.lerp(tb, t) + Vector((0, 0, lift * math.sin(math.pi * i / n) ** 2))
        m = Matrix.Translation(tr) @ qslerp(qa, qb, t).to_matrix().to_4x4()
        out.append({'b': b, 'H': m, 'head': None})
    return out
get_into_bed = A_seg + blend(A_seg[-1], sleep_loop[0], a.tB, a.lift)
C_seg = raise_up(shifted(S['standup'], hor(edge_H.translation - S['standup'][0]['H'].translation)), dz_edge)
get_out_of_bed = [sleep_loop[0]] + blend(sleep_loop[0], C_seg[0], a.tB2, a.lift)[:-1] + C_seg
for x in list(bpy.data.actions): x.use_fake_user = False
def write(name, frames):
    act = bpy.data.actions.new(name); A.animation_data.action = act
    for i, f in enumerate(frames):
        sc.frame_set(i)
        for n, p in PB.items():
            if n == 'Hips': continue
            lo, ro, so = ROOT0 if n == 'Root' else f['b'][n]; p.location = lo; p.rotation_quaternion = ro; p.scale = so
        bpy.context.view_layer.update()
        H.scale = f['b']['Hips'][2]; H.matrix = Mi @ f['H']; bpy.context.view_layer.update()
        for n, p in PB.items():
            for path in ('location', 'rotation_quaternion', 'scale'): p.keyframe_insert(path, frame=i)
    sc.frame_start, sc.frame_end = 0, len(frames) - 1
    fn = os.path.join(a.out, f'{a.prefix}_{name}.glb')
    for x in list(bpy.data.actions):
        if x is not act: bpy.data.actions.remove(x)
    for o in sc.objects:
        if o is not A and o.animation_data: o.animation_data_clear()
    bpy.ops.export_scene.gltf(filepath=fn, export_format='GLB', export_animations=True)
    print('WROTE', fn, len(frames))
plan = [('stand_to_sit', stand_to_sit), ('sit_loop', sit_loop), ('sit_to_stand', sit_to_stand),
        ('get_into_bed', get_into_bed), ('sleep_loop', sleep_loop), ('get_out_of_bed', get_out_of_bed)]
bed = dict(edge_z=round(edge_z, 3), mid_z=round(mid_z, 3), center_x=round(pc.x, 3), head=a.head, bed_top=a.bed,
           seat_bottom=round(sb, 3), seat_top=a.seat, dz_seat=round(dz_seat, 3), seat_front_z=round(wc(p_sit).z + a.edge_gap, 3), dz_edge=round(dz_edge, 3), sleep_lowest=round(sleep_low, 3), sit_hips=[round(x, 3) for x in wc(p_sit)])
json.dump(bed, open(os.path.join(a.out, f'{a.prefix}_layout.json'), 'w'), indent=1); print('LAYOUT', bed)
for n, fr in plan: write(n, fr)
