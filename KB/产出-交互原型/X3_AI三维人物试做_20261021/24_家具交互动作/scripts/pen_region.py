"""分部位穿床深度（盒顶以下）：头部（颈以上：发髻/帽檐，枕头区）/ 躯干（骨盆-0.15m ~ 颈）/ 腿与裙摆（骨盆往脚 0.15m 以外）。
躺姿 = 身体轴接近水平时按此分；站/坐姿帧（轴竖直）全部计入「躯干」。
blender -b --python pen_region.py -- <glb|fbx> cx,cz,w,d,h [step] [--json out]"""
import bpy, sys, json, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
p = a[0]; cx, cz, w, d, h = [float(x) for x in a[1].strip().split(',')]; step = int(a[2]) if len(a) > 2 and not a[2].startswith('--') else 2
bpy.ops.wm.read_factory_settings(use_empty=True)
(bpy.ops.import_scene.fbx(filepath=p) if p.lower().endswith('.fbx') else bpy.ops.import_scene.gltf(filepath=p)); sc = bpy.context.scene
A = next(o for o in sc.objects if o.type == 'ARMATURE'); M = A.matrix_world
mesh = next(o for o in sc.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers))
db = {b.name.split(':')[-1]: b for b in A.data.bones}
l = M @ db['LeftUpLeg'].head_local; r = M @ db['RightUpLeg'].head_local
U = Vector((0, 0, 1)); F = U.cross(r - l); F.z = 0; F.normalize(); R = F.cross(U).normalized(); O = M.translation
P = lambda n: M @ next(b for b in A.pose.bones if b.name.split(':')[-1] == n).head
act = A.animation_data.action; f0, f1 = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
mx = {'head': (0, None), 'torso': (0, None), 'legs': (0, None)}; last = None
frames = list(range(f0, f1 + 1, step)) + ([f1] if (f1 - f0) % step else [])
for fr in frames:
    sc.frame_set(fr); hp, nk = P('Hips'), P('Neck'); ax = nk - hp; L = ax.length; ax.normalize()
    lying = abs(ax.z) < 0.5
    dg = bpy.context.evaluated_depsgraph_get(); oe = mesh.evaluated_get(dg); me = oe.to_mesh()
    cur = {'head': 0, 'torso': 0, 'legs': 0}
    for v in me.vertices:
        wp = oe.matrix_world @ v.co; q = wp - O; x, y, z = q.dot(R), q.dot(U), q.dot(F)
        if abs(x - cx) < w / 2 and abs(z - cz) < d / 2 and y < h:
            s = (wp - hp).dot(ax); k = 'torso'
            if lying: k = 'head' if s > L else ('legs' if s < -0.15 else 'torso')
            cur[k] = max(cur[k], h - y)
    oe.to_mesh_clear()
    for k in cur:
        if cur[k] > mx[k][0]: mx[k] = (round(cur[k], 3), fr)
    last = {k: round(v, 3) for k, v in cur.items()}
res = {'max_by_region(depth,frame)': mx, 'last_frame': last}
print('PENR', p.replace('\\', '/').split('/')[-1], json.dumps(res))
