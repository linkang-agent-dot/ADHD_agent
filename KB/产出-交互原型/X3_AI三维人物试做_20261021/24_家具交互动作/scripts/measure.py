"""测动作：首末帧骨盆相对根（角色坐标 x右 y上 z前，前向取静止姿势）、骨盆总位移、骨盆→头水平朝向、脚高。
blender -b --python measure.py -- <out.json> <file>..."""
import bpy, sys, json, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]
out = a[0]; res = {}
def B(A, n):
    for b in A.pose.bones:
        if b.name.split(':')[-1] == n: return b
for p in a[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    (bpy.ops.import_scene.fbx(filepath=p) if p.lower().endswith('.fbx') else bpy.ops.import_scene.gltf(filepath=p))
    sc = bpy.context.scene
    A = next(o for o in sc.objects if o.type == 'ARMATURE')
    act = A.animation_data.action
    f0, f1 = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
    M = A.matrix_world
    db = {b.name.split(':')[-1]: b for b in A.data.bones}
    l = M @ db['LeftUpLeg'].head_local; r = M @ db['RightUpLeg'].head_local
    U = Vector((0, 0, 1)); F = U.cross(r - l); F.z = 0; F.normalize(); R = F.cross(U).normalized()  # right
    root = M.translation.copy()
    def loc(v): d = v - root; return [round(d.dot(R), 4), round(d.dot(U), 4), round(d.dot(F), 4)]
    names = ['Hips', 'Head', 'LeftFoot', 'RightFoot', 'LeftToeBase', 'RightToeBase']
    tr = []
    for fr in range(f0, f1 + 1):
        sc.frame_set(fr)
        d_ = {n: loc(M @ B(A, n).head) for n in names}
        pl = M @ B(A,'LeftUpLeg').head; pr = M @ B(A,'RightUpLeg').head; f_ = U.cross(pr-pl); f_.z=0
        d_['yaw'] = round(math.degrees(math.atan2(f_.dot(R), f_.dot(F))),1)
        tr.append(d_)
    def head_dir(t):
        h = Vector(t['Head']) - Vector(t['Hips']); hor = math.hypot(h.x, h.z)
        return round(math.degrees(math.atan2(h.x, h.z)), 1), round(math.degrees(math.atan2(h.y, hor)), 1)
    hx = [t['Hips'] for t in tr]
    rng = [round(max(v[i] for v in hx) - min(v[i] for v in hx), 3) for i in range(3)]
    d = [round(hx[-1][i] - hx[0][i], 3) for i in range(3)]
    rest = loc(M @ db['Hips'].head_local)
    rec = dict(frames=f1 - f0 + 1, f0=f0, f1=f1, dur_s=round((f1 - f0) / 24, 3), arm_scale=round(A.scale.x, 4), rest_hips=rest,
               facing_world=[round(x, 3) for x in F],
               hips_first=hx[0], hips_last=hx[-1], hips_delta=d, hips_range=rng,
               headdir_first=head_dir(tr[0]), headdir_last=head_dir(tr[-1]),
               feet_first=[tr[0]['LeftFoot'][1], tr[0]['RightFoot'][1], tr[0]['LeftToeBase'][1], tr[0]['RightToeBase'][1]],
               feet_last=[tr[-1]['LeftFoot'][1], tr[-1]['RightFoot'][1], tr[-1]['LeftToeBase'][1], tr[-1]['RightToeBase'][1]],
               yaw_first=tr[0]['yaw'], yaw_last=tr[-1]['yaw'], yaw_track=[t['yaw'] for t in tr[::max(1,len(tr)//10)]], hips_track=[[round(x, 3) for x in v] for v in hx[::max(1, len(hx)//10)]])
    import os; res[os.path.basename(p)] = rec
    print('M', p.split('/')[-1], json.dumps(rec, ensure_ascii=False))
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
