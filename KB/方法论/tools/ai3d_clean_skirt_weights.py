"""清 AI 绑骨模型里「裙子 / 披肩被手臂骨拽、手被裙子粘住」的权重：腰线以下带手臂权重的顶点按「离前臂-手骨段的距离」分家——近的算手（删掉髋/腿权重），远的算裙子（删掉手臂权重转给髋）；躯干顶点删掉 ForeArm/Hand 权重转给 Spine2。每款皮肤出模后跑一次。blender -b --python ai3d_clean_skirt_weights.py -- <in.glb> <out.glb>"""
# 2026-10-21 X3 AI 3D 试做：①验收 #1 挥手时裙片被手臂拽起撕开；②自然下垂首帧手贴裙摆，手和裙子的权重混在一起，
#   用户看到「手拎着裙子往里歪」。只按权重大小分家会把裙片整块分给手（v3a 踩过：裙片跟着手飞），所以按几何距离分。
import bpy, sys
from mathutils import Vector
from mathutils.geometry import intersect_point_line
a = sys.argv[sys.argv.index('--') + 1:]
src, dst = a[0], a[1]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
A = next(o for o in sc.objects if o.type == 'ARMATURE')
P = 'mixamorig:' if 'mixamorig:Hips' in A.data.bones else ''
B = A.data.bones
meshes = [o for o in sc.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)]
for o in list(sc.objects):
    if o.type == 'MESH' and o not in meshes and o.parent is None:
        bpy.data.objects.remove(o)   # Tripo stray bone-shape icosphere
mw = A.matrix_world
def hw(name): return mw @ B[P + name].head_local
def tw(name): return mw @ B[P + name].tail_local
waist = (hw('Spine') if P + 'Spine' in B else hw('Hips')).z
ARM = ('Shoulder', 'Arm', 'ForeArm', 'Hand')
LEGS = ('Hips', 'Spine', 'LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg')
def side_of(n): return 'Left' if 'Left' in n else ('Right' if 'Right' in n else None)
SEG = {}
for s in ('Left', 'Right'):
    h0, h1 = hw(s + 'Hand'), tw(s + 'Hand')
    SEG[s] = (hw(s + 'ForeArm'), h0, h0 + (h1 - h0) * 2.2)   # forearm head -> wrist -> fingertip estimate
def seg_dist(p, s):
    a_, b_, c_ = SEG[s]; best = 1e9
    for u, v in ((a_, b_), (b_, c_)):
        q, t = intersect_point_line(p, u, v); t = max(0, min(1, t)); q = u + (v - u) * t
        best = min(best, (p - q).length)
    return best

stats = {'skirt_fixed': 0, 'hand_fixed': 0, 'torso_fixed': 0}
for M in meshes:
    gi = {g.index: g.name for g in M.vertex_groups}
    gidx = {g.name: g for g in M.vertex_groups}
    def g(name): return gidx.get(P + name) or M.vertex_groups.new(name=P + name)
    def bare_w(v):
        w = {gi[e.group]: e.weight for e in v.groups if e.weight > 0}
        return {k[len(P):] if k.startswith(P) else k: x for k, x in w.items()}
    # limb radius per side = 75th percentile distance of clearly-forearm/hand verts to the segment, x1.5
    R = {}
    for s in ('Left', 'Right'):
        ds = sorted(seg_dist(M.matrix_world @ v.co, s) for v in M.data.vertices
                    if sum(x for k, x in bare_w(v).items() if k in (s + 'ForeArm', s + 'Hand')) > 0.95)
        R[s] = ds[int(len(ds) * 0.75)] * 1.5 if ds else 0.0
    for v in M.data.vertices:
        p = M.matrix_world @ v.co
        bare = bare_w(v)
        if not bare: continue
        armw = sum(x for k, x in bare.items() if k.endswith(ARM) and side_of(k))
        legw = sum(x for k, x in bare.items() if k in LEGS)
        if p.z < waist and armw > 0:
            s = max(('Left', 'Right'), key=lambda s_: sum(x for k, x in bare.items() if side_of(k) == s_ and k.endswith(ARM)))
            if seg_dist(p, s) < R[s]:
                if legw > 0:   # hand / forearm vertex also following hips or legs -> hand only
                    hb = max((k for k in bare if k.endswith(ARM) and side_of(k) == s), key=lambda k: bare[k])
                    for k in list(bare):
                        if k in LEGS: M.vertex_groups[P + k].remove([v.index])
                    g(hb).add([v.index], legw, 'ADD'); stats['hand_fixed'] += 1
            else:              # skirt vertex grabbed by the arm -> hips
                for k in list(bare):
                    if k.endswith(ARM) and side_of(k): M.vertex_groups[P + k].remove([v.index])
                g('Hips').add([v.index], armw, 'ADD'); stats['skirt_fixed'] += 1
        elif p.z >= waist:
            fh = sum(x for k, x in bare.items() if k.endswith(('ForeArm', 'Hand')))
            torso = sum(x for k, x in bare.items() if k.startswith(('Spine', 'Neck', 'Hips')))
            if fh > 0 and torso > fh:   # cape / bodice vertex grabbed by forearm or hand
                for k in list(bare):
                    if k.endswith(('ForeArm', 'Hand')): M.vertex_groups[P + k].remove([v.index])
                g('Spine2').add([v.index], fh, 'ADD'); stats['torso_fixed'] += 1
    bpy.context.view_layer.objects.active = M
    M.select_set(True)
    bpy.ops.object.vertex_group_normalize_all(lock_active=False)
print('CLEANED', stats, 'waist_z', round(waist, 4), 'limb_radius', {k: round(x, 4) for k, x in R.items()})
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_animations=True)
print('DONE', dst)
