"""穿模量化：逐帧算蒙皮网格顶点进入盒子（角色坐标 cx,cz,w,d,h）的最大深度（距顶面）。
blender -b --python pen.py -- <glb> cx,cz,w,d,h [step]"""
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
p = a[0]; cx, cz, w, d, h = [float(x) for x in a[1].split(',')]; step = int(a[2]) if len(a) > 2 else 3
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=p); sc = bpy.context.scene
A = next(o for o in sc.objects if o.type == 'ARMATURE'); M = A.matrix_world
mesh = next(o for o in sc.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers))
db = {b.name.split(':')[-1]: b for b in A.data.bones}
l = M @ db['LeftUpLeg'].head_local; r = M @ db['RightUpLeg'].head_local
U = Vector((0, 0, 1)); F = U.cross(r - l); F.z = 0; F.normalize(); R = F.cross(U).normalized(); O = M.translation
act = A.animation_data.action; f0, f1 = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
res = []
for fr in list(range(f0, f1 + 1, step)) + [f1]:
    sc.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get(); oe = mesh.evaluated_get(dg); me = oe.to_mesh()
    deep = 0; n = 0; floor = 0
    for v in me.vertices:
        q = oe.matrix_world @ v.co - O; x, y, z = q.dot(R), q.dot(U), q.dot(F)
        floor = min(floor, y)
        if abs(x - cx) < w / 2 and abs(z - cz) < d / 2 and y < h:
            n += 1; deep = max(deep, h - y)
    oe.to_mesh_clear(); res.append((fr, n, round(deep, 3), round(floor, 3)))
print('PEN', p.split('/')[-1], 'max_depth', max(r_[2] for r_ in res), 'min_floor', min(r_[3] for r_ in res))
print('PENF', [(f, n, dd) for f, n, dd, _ in res if dd > 0.02])
