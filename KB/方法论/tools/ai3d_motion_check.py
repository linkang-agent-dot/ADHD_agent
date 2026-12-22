"""AI 3D 人物动作「晃不晃」验收补充指标（读验收脚本 analyze_motion.py 的逐帧 JSON）：头左右歪幅度、发髻顶扫动距离（cm / 占身高 %）、胸口左右扭、头平均偏向、左右上臂外张差、循环时长。python ai3d_motion_check.py <data目录> [前缀过滤...]"""
# 验收线（2026-10-21 X3 AI 3D 验收）：发髻顶摆动 <= 身高 5%（7.7 cm）；走路胸扭 < 8°、头偏 < 5°；左右臂外张差 < 10°；待机循环 >= 6 s
import json, sys, os, glob, math
d = sys.argv[1]; flt = sys.argv[2:]
H = 154.0

def sub(a, b): return [a[i] - b[i] for i in range(3)]
def unit(v):
    n = math.sqrt(sum(x * x for x in v)) or 1
    return [x / n for x in v]
def rng(v): return max(v) - min(v)

rows = {}
for js in sorted(glob.glob(os.path.join(d, '*.json'))):
    k = os.path.basename(js)[:-5]
    if k.startswith('_') or (flt and not any(k.startswith(f) for f in flt)): continue
    F = json.load(open(js))['frames']
    head_len = H - F[0]['Head'][2]                     # head joint -> top of bun, measured on frame 0
    tilt, bx, by, twist = [], [], [], []
    for f in F:
        u = unit(sub(f['Head_t'], f['Head']))
        tilt.append(math.degrees(math.atan2(u[0], u[2])))
        top = [f['Head'][i] + u[i] * head_len for i in range(3)]
        bx.append(top[0] - f['Hips'][0]); by.append(top[1] - f['Hips'][1])   # relative to hips: what the eye reads as "wobble"
        s = sub(f['RightArm'], f['LeftArm']); twist.append(math.degrees(math.atan2(s[1], s[0])))
    sweep = max(math.dist((bx[i], by[i]), (bx[j], by[j])) for i in range(len(F)) for j in range(i + 1, len(F))) if len(F) > 1 else 0
    abd = {}
    for s_, sg in (('Left', -1), ('Right', 1)):
        a_ = []
        for f in F:
            up = sub(f[s_ + 'ForeArm'], f[s_ + 'Arm'])
            a_.append(math.degrees(math.atan2(sg * up[0], -up[2])))
        abd[s_] = (min(a_), max(a_), sum(a_) / len(a_))
    def angv(a, b):
        na = math.sqrt(sum(x * x for x in a)); nb = math.sqrt(sum(x * x for x in b))
        return math.degrees(math.acos(max(-1, min(1, sum(a[i] * b[i] for i in range(3)) / (na * nb + 1e-9)))))
    wr = {s_: [angv(sub(f[s_ + 'Hand'], f[s_ + 'ForeArm']), sub(f[s_ + 'Hand_t'], f[s_ + 'Hand'])) for f in F] for s_ in ('Left', 'Right')}
    rows[k] = {
        'sec': round(len(F) / 24, 2),
        'head_tilt_range_deg': round(rng(tilt), 1),
        'head_tilt_mean_deg': round(sum(tilt) / len(tilt), 1),
        'bun_sweep_cm': round(sweep, 1),
        'bun_sweep_pct': round(sweep / H * 100, 1),
        'chest_twist_deg': round(rng(twist), 1),
        'L_abduct_deg': [round(abd['Left'][0], 1), round(abd['Left'][1], 1)],
        'R_abduct_deg': [round(abd['Right'][0], 1), round(abd['Right'][1], 1)],
        'LR_abduct_mean_diff_deg': round(abs(abd['Left'][2] - abd['Right'][2]), 1),
        'wrist_bend_L_deg': [round(min(wr['Left'])), round(max(wr['Left']))],
        'wrist_bend_R_deg': [round(min(wr['Right'])), round(max(wr['Right']))],
    }
json.dump(rows, open(os.path.join(d, '_motion_check.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
keys = list(next(iter(rows.values())).keys()) if rows else []
print('clip'.ljust(22) + ''.join(k[:18].rjust(20) for k in keys))
for c, r in rows.items():
    print(c.ljust(22) + ''.join(str(r[k]).rjust(20) for k in keys))
