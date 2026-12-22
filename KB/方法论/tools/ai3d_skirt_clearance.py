"""量「手/前臂和蓬裙」的关系：(a) 几何穿插——逐帧把手、前臂顶点按髋部为轴转成 (高度, 方位角, 半径)，和同高同方位的裙摆外壳半径比，手比裙壳更靠里=插进裙子；(b) 残留权重——裙摆顶点上还挂着多少 Arm/ForeArm/Hand 权重。单位按身高 1.54 m 换算成 cm。blender -b --python ai3d_skirt_clearance.py -- <anim.glb> [--json out.json] [--height 1.54]"""
# 2026-10-21 X3 AI 3D 试做：用户反馈 v3 走路「手黏住裙子」，用来区分是手插进蓬裙(要外展手臂)还是裙子被手骨带着动(要清权重)。
import bpy, sys, math, json, argparse
from mathutils import Vector
from mathutils.kdtree import KDTree
argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('--json', default=''); ap.add_argument('--height', type=float, default=1.54)
a = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a.src)
sc = bpy.context.scene
A = next(o for o in sc.objects if o.type == 'ARMATURE')
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers) and o.parent is None: bpy.data.objects.remove(o)
P = 'mixamorig:' if 'mixamorig:Hips' in A.data.bones else ''
M = [o for o in sc.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)]
act = A.animation_data.action if A.animation_data else None
f0, f1 = (int(act.frame_range[0]), int(act.frame_range[1])) if act else (1, 1)
ARMK = ('Arm', 'ForeArm', 'Hand')
def bare(o, v, gi):
    w = {}
    for e in v.groups:
        if e.weight > 0: n = gi[e.group]; w[n[len(P):] if n.startswith(P) else n] = e.weight
    return w
# rest pose classification
B = A.data.bones; mw = A.matrix_world
waist = (mw @ B[P + 'Spine'].head_local).z
hipz = (mw @ B[P + 'Hips'].head_local).z
knee = ((mw @ B[P + 'LeftLeg'].head_local).z + (mw @ B[P + 'RightLeg'].head_local).z) / 2
zs = [(o.matrix_world @ v.co).z for o in M for v in o.data.vertices]
H = max(zs) - min(zs); CM = a.height / H * 100   # model units -> cm at 1.54 m
cls = {}   # (obj, idx) -> 'hand'/'skirt'
resid = {'skirt_verts': 0, 'skirt_with_arm_w': 0, 'max_arm_w': 0.0, 'sum_arm_w': 0.0}
for o in M:
    gi = {g.index: g.name for g in o.vertex_groups}
    for v in o.data.vertices:
        w = bare(o, v, gi); p = o.matrix_world @ v.co
        fh = sum(x for k, x in w.items() if k.endswith(('ForeArm', 'Hand')) and ('Left' in k or 'Right' in k))
        if fh > 0.5: cls[(o.name, v.index)] = 'L' if any('Left' in k for k in w if k.endswith(('ForeArm', 'Hand'))) and sum(x for k, x in w.items() if 'Left' in k) >= sum(x for k, x in w.items() if 'Right' in k) else 'R'
        elif knee + 0.15 * (waist - knee) < p.z < waist:
            cls[(o.name, v.index)] = 'S'
            aw = sum(x for k, x in w.items() if k.endswith(ARMK) and ('Left' in k or 'Right' in k))
            resid['skirt_verts'] += 1
            if aw > 0.001: resid['skirt_with_arm_w'] += 1; resid['sum_arm_w'] += aw; resid['max_arm_w'] = max(resid['max_arm_w'], aw)
NB_Z, NB_A = 0.02 * H, 24
res = {'frames': [], 'resid': resid, 'cm_per_unit': CM}
dg = bpy.context.evaluated_depsgraph_get()
for f in range(f0, f1 + 1):
    sc.frame_set(f); dg.update()
    hp = A.matrix_world @ A.pose.bones[P + 'Hips'].head
    pts = {'S': [], 'L': [], 'R': []}
    for o in M:
        e = o.evaluated_get(dg); me = e.to_mesh()
        for v in me.vertices:
            c = cls.get((o.name, v.index))
            if c: pts[c].append(e.matrix_world @ v.co)
        e.to_mesh_clear()
    # skirt shell radius per (z-bin, angle-bin) around current hip axis
    shell = {}
    for p in pts['S']:
        d = p - hp; r = math.hypot(d.x, d.y); k = (int(p.z // NB_Z), int((math.atan2(d.y, d.x) + math.pi) / (2 * math.pi) * NB_A) % NB_A)
        if r > shell.get(k, 0): shell[k] = r
    fr = {'f': f}
    kd = KDTree(len(pts['S']))
    for i, p in enumerate(pts['S']): kd.insert(p, i)
    kd.balance()
    for s in ('L', 'R'):
        pen, inside, clear = 0.0, 0, 1e9
        for p in pts[s]:
            d = p - hp; r = math.hypot(d.x, d.y); k = (int(p.z // NB_Z), int((math.atan2(d.y, d.x) + math.pi) / (2 * math.pi) * NB_A) % NB_A)
            if k not in shell: continue
            g = shell[k] - r   # >0 = hand vertex inside the skirt shell
            if g > 0: inside += 1; pen = max(pen, g)
            clear = min(clear, -g)
        d3 = min((kd.find(p)[2] for p in pts[s]), default=1e9)   # true 3D nearest hand/forearm vertex -> skirt vertex
        fr[s] = {'pen_cm': round(pen * CM, 2), 'inside': inside, 'n': len(pts[s]), 'clear_cm': round(clear * CM, 2) if clear < 1e8 else None, 'd3_cm': round(d3 * CM, 2)}
    res['frames'].append(fr)
for s in ('L', 'R'):
    pf = [x[s]['pen_cm'] for x in res['frames']]
    d3 = [x[s]['d3_cm'] for x in res['frames']]
    res[s] = {'max_pen_cm': max(pf), 'frames_pen>0.5cm': sum(1 for x in pf if x > 0.5), 'min_d3_cm': min(d3), 'median_d3_cm': sorted(d3)[len(d3) // 2],
              'frames_d3<2cm': sum(1 for x in d3 if x < 2), 'frames': len(pf)}
print('RESULT', json.dumps({k: res[k] for k in ('resid', 'L', 'R', 'cm_per_unit')}, ensure_ascii=False))
if a.json: json.dump(res, open(a.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
