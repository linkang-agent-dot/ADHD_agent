"""交付件逐段量数（读 FBX，Unity 同链）→ json。角色坐标：x 右(侧向)、y 上、z 前；根 = 骨架原点；朝向取静止姿势。
每段：时长/帧数、首末帧骨盆相对根、骨盆总位移、侧向漂移、各轴单调性(反向回摆幅度)、逐帧速度跳变、首末帧骨盆→头朝向角、
首末帧脚（脚骨/脚尖骨高度 + 网格最低点）、与家具盒的逐帧最大穿模深度（盒顶面以下才算）。
blender -b --python final_measure.py -- <out.json> <layout.json> <prefix> <fbx_dir>"""
import bpy, sys, os, json, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
out, lay_p, pre, d = a[0], a[1], a[2], a[3]
lay = json.load(open(lay_p))
SEAT = dict(cx=lay['sit_hips'][0], cz=lay['seat_front_z'] - 0.3, w=0.6, d=0.6, h=lay['seat_top'])
BED = dict(cx=lay['center_x'], cz=lay['mid_z'], w=2.0, d=1.4, h=lay['bed_top'])
CLIPS = [('stand_to_sit', SEAT), ('sit_loop', SEAT), ('sit_to_stand', SEAT), ('get_into_bed', BED), ('sleep_loop', BED), ('get_out_of_bed', BED)]
res = {'_coord': 'x=角色右(侧向) y=上 z=角色前；根=骨架原点（Unity 里人物根节点）；朝向角 0°=角色前方、+90°=角色右方；单位 m（1.70 身高版，Unity 缩放 0.906 后同比乘 0.906）',
       '_boxes': {'seat': SEAT, 'bed': BED, 'note': 'cx/cz=盒中心（角色坐标），w 沿 x，d 沿 z，h=顶面高。座位盒前沿/床沿在末帧骨盆前方 edge_gap 处'},
       '_layout': lay}
def B(A, n): return next(b for b in A.pose.bones if b.name.split(':')[-1] == n)
for name, box in CLIPS:
    p = os.path.join(d, f'{pre}_{name}.fbx')
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=p); sc = bpy.context.scene
    A = next(o for o in sc.objects if o.type == 'ARMATURE'); M = A.matrix_world
    mesh = next(o for o in sc.objects if o.type == 'MESH')
    db = {b.name.split(':')[-1]: b for b in A.data.bones}
    l = M @ db['LeftUpLeg'].head_local; r = M @ db['RightUpLeg'].head_local
    U = Vector((0, 0, 1)); F = U.cross(r - l); F.z = 0; F.normalize(); R = F.cross(U).normalized(); O = M.translation.copy()
    def loc(v): q = v - O; return Vector((q.dot(R), q.dot(U), q.dot(F)))
    act = A.animation_data.action; f0, f1 = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
    hips, heads, feet, pen, low = [], [], [], [], []
    for fr in range(f0, f1 + 1):
        sc.frame_set(fr)
        hips.append(loc(M @ B(A, 'Hips').head)); heads.append(loc(M @ B(A, 'Head').head))
        feet.append([round(loc(M @ B(A, n).head).y, 3) for n in ('LeftFoot', 'RightFoot', 'LeftToeBase', 'RightToeBase')])
        dg = bpy.context.evaluated_depsgraph_get(); oe = mesh.evaluated_get(dg); me = oe.to_mesh()
        deep = 0.0; ymin = 9
        for v in me.vertices:
            q = loc(oe.matrix_world @ v.co); ymin = min(ymin, q.y)
            if abs(q.x - box['cx']) < box['w'] / 2 and abs(q.z - box['cz']) < box['d'] / 2 and q.y < box['h']:
                deep = max(deep, box['h'] - q.y)
        oe.to_mesh_clear(); pen.append(round(deep, 3)); low.append(round(ymin, 3))
    def hdir(i):
        v = heads[i] - hips[i]; return round(math.degrees(math.atan2(v.x, v.z)), 1), round(math.degrees(math.atan2(v.y, math.hypot(v.x, v.z))), 1)
    def backswing(ax):  # 主方向上的最大反向回摆
        vals = [h[ax] for h in hips]; sgn = 1 if vals[-1] >= vals[0] else -1; worst = 0; peak = vals[0]
        for v in vals:
            peak = max(peak, v) if sgn > 0 else min(peak, v); worst = max(worst, (peak - v) * sgn)
        return round(worst, 3)
    vel = [(hips[i + 1] - hips[i]).length * 24 for i in range(len(hips) - 1)]
    jump = max(abs(vel[i + 1] - vel[i]) for i in range(len(vel) - 1)) if len(vel) > 1 else 0
    xs = [h.x for h in hips]
    rec = dict(file=f'{pre}_{name}.fbx', frames=f1 - f0 + 1, fps=24, dur_s=round((f1 - f0 + 1) / 24, 3),
               hips_first=[round(x, 3) for x in hips[0]], hips_last=[round(x, 3) for x in hips[-1]],
               hips_delta=[round(x, 3) for x in (hips[-1] - hips[0])],
               hips_delta_horizontal=round(math.hypot(*(hips[-1] - hips[0]).xz), 3),
               lateral_drift_max=round(max(abs(x - xs[0]) for x in xs), 3),
               backswing_x_y_z=[backswing(0), backswing(1), backswing(2)],
               hips_max_speed_mps=round(max(vel), 3) if vel else 0, hips_max_speed_jump_mps=round(jump, 3),
               headdir_first_yaw_pitch=hdir(0), headdir_last_yaw_pitch=hdir(-1),
               feet_bone_y_first=feet[0], feet_bone_y_last=feet[-1], mesh_lowest_y_first=low[0], mesh_lowest_y_last=low[-1],
               mesh_lowest_y_min=min(low), box=('seat' if box is SEAT else 'bed'),
               box_pen_max=max(pen), box_pen_frames_over_3cm=[i for i, v in enumerate(pen) if v > 0.03],
               hips_track_every4=[[round(x, 3) for x in h] for h in hips[::4]])
    res[name] = rec; print('FM', name, json.dumps({k: v for k, v in rec.items() if k != 'hips_track_every4'}, ensure_ascii=False))
def conn(x, y):
    A_, B_ = res[x], res[y]
    dp = math.dist(A_['hips_last'], B_['hips_first'])
    dy = abs((A_['headdir_last_yaw_pitch'][0] - B_['headdir_first_yaw_pitch'][0] + 180) % 360 - 180)
    dpi = abs(A_['headdir_last_yaw_pitch'][1] - B_['headdir_first_yaw_pitch'][1])
    return dict(hips_pos_diff_m=round(dp, 4), headdir_yaw_diff_deg=round(dy, 1), headdir_pitch_diff_deg=round(dpi, 1))
res['_connections'] = {'stand_to_sit→sit_loop': conn('stand_to_sit', 'sit_loop'), 'sit_loop→sit_to_stand': conn('sit_loop', 'sit_to_stand'),
                       'get_into_bed→sleep_loop': conn('get_into_bed', 'sleep_loop'), 'sleep_loop(末)→sleep_loop(首)': conn('sleep_loop', 'sleep_loop'),
                       'sleep_loop→get_out_of_bed': conn('sleep_loop', 'get_out_of_bed')}
print('CONN', json.dumps(res['_connections'], ensure_ascii=False))
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
