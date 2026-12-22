"""读 analyze_motion.py 的 JSON，算「晃」与关节/接地/节奏指标。python metrics.py <data_dir>"""
import json, sys, os, glob, math
d = sys.argv[1]
H = 154.0

def L(js):
    return json.load(open(js))

def rng(v):
    return max(v) - min(v)

def sub(a, b): return [a[i] - b[i] for i in range(3)]
def norm(a): return math.sqrt(sum(x * x for x in a))
def ang(a, b):
    c = sum(a[i] * b[i] for i in range(3)) / (norm(a) * norm(b) + 1e-9)
    return math.degrees(math.acos(max(-1, min(1, c))))

def hf(v):
    """高频抖动：二阶差分的 RMS（cm/帧²）"""
    dd = [v[i + 1] - 2 * v[i] + v[i - 1] for i in range(1, len(v) - 1)]
    return math.sqrt(sum(x * x for x in dd) / max(1, len(dd)))

out = {}
for js in sorted(x for x in glob.glob(os.path.join(d, '*.json')) if not os.path.basename(x).startswith('_')):
    k = os.path.basename(js)[:-5]
    D = L(js); F = D['frames']; n = len(F)
    r = {'frames': n, 'sec': round(n / 24, 2)}
    for j in ('Hips', 'Head'):
        for ax, nm in ((0, 'LR'), (1, 'FB'), (2, 'UD')):
            v = [f[j][ax] for f in F]
            r[f'{j}_{nm}_cm'] = round(rng(v), 2)
            r[f'{j}_{nm}_hf'] = round(hf(v), 3)
    # head relative to hips (上半身摆)
    hv = [sub(f['Head'], f['Hips']) for f in F]
    r['HeadRelHips_LR_cm'] = round(rng([x[0] for x in hv]), 2)
    r['HeadRelHips_FB_cm'] = round(rng([x[1] for x in hv]), 2)
    # spine lean: angle of Hips->Neck from vertical, side & fwd component
    lean_s = []; lean_f = []
    for f in F:
        v = sub(f['Neck'], f['Hips'])
        lean_s.append(math.degrees(math.atan2(v[0], v[2]))); lean_f.append(math.degrees(math.atan2(v[1], v[2])))
    r['lean_side_deg'] = [round(min(lean_s), 1), round(max(lean_s), 1)]
    r['lean_fwd_deg'] = [round(min(lean_f), 1), round(max(lean_f), 1)]
    # head pitch: Neck->Head (or HeadTop) vs vertical, forward component
    top = 'HeadTop_End' if 'HeadTop_End' in F[0] else 'Head_t'
    hp = [math.degrees(math.atan2(sub(f[top], f['Head'])[1], sub(f[top], f['Head'])[2])) for f in F]
    r['head_fwd_tilt_deg'] = [round(min(hp), 1), round(max(hp), 1)]
    # feet
    for s in ('Left', 'Right'):
        fz = [min(f[s + 'Foot'][2], f[s + 'ToeBase'][2]) for f in F]
        r[s + 'Foot_minZ_range'] = [round(min(fz), 2), round(max(fz), 2)]
        # slide: horizontal movement of toe while it is low (within 2cm of its min)
        lowz = min(fz)
        pts = [(f[s + 'ToeBase'][0], f[s + 'ToeBase'][1]) for f, z in zip(F, fz) if z < lowz + 1.5]
        if len(pts) > 1:
            r[s + 'Toe_slide_cm_when_planted'] = round(max(math.dist(p, q) for p in pts for q in pts), 2)
        # same but hips-relative (what in-place render shows)
        rel = [(f[s + 'ToeBase'][0] - f['Hips'][0], f[s + 'ToeBase'][1] - f['Hips'][1]) for f, z in zip(F, fz) if z < lowz + 1.5]
        if len(rel) > 1:
            r[s + 'Toe_slide_inplace_cm'] = round(max(math.dist(p, q) for p in rel for q in rel), 2)
    if 'mesh_minz' in F[0]:
        mz = [f['mesh_minz'] for f in F]
        r['mesh_minz_range'] = [round(min(mz), 2), round(max(mz), 2)]
    # arms
    for s, sg in (('Left', -1), ('Right', 1)):
        up = [sub(f[s + 'ForeArm'], f[s + 'Arm']) for f in F]
        lo = [sub(f[s + 'Hand'], f[s + 'ForeArm']) for f in F]
        abd = [math.degrees(math.atan2(sg * u[0], -u[2])) for u in up]   # >0 = away from body
        r[s + '_upperarm_abduct_deg'] = [round(min(abd), 1), round(max(abd), 1)]
        el = [180 - ang([-x for x in u], l) for u, l in zip(up, lo)]  # 0 = straight
        r[s + '_elbow_bend_deg'] = [round(min(el), 1), round(max(el), 1)]
        hand_out = [sg * (f[s + 'Hand'][0] - f['Hips'][0]) for f in F]
        r[s + '_hand_lateral_from_hips_cm'] = [round(min(hand_out), 1), round(max(hand_out), 1)]
        hz = [f[s + 'Hand'][2] for f in F]
        r[s + '_hand_z_cm'] = [round(min(hz), 1), round(max(hz), 1)]
        hy = [f[s + 'Hand'][1] - f['Hips'][1] for f in F]
        r[s + '_hand_fwd_cm'] = [round(min(hy), 1), round(max(hy), 1)]
    # walk coordination: corr(left hand fwd, left foot fwd) (自然=负相关，顺拐=正相关)
    def corr(x, y):
        mx, my = sum(x) / len(x), sum(y) / len(y)
        sx = math.sqrt(sum((a - mx) ** 2 for a in x)); sy = math.sqrt(sum((b - my) ** 2 for b in y))
        return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy + 1e-9)
    lh = [f['LeftHand'][1] - f['Hips'][1] for f in F]; lf = [f['LeftFoot'][1] - f['Hips'][1] for f in F]
    rh = [f['RightHand'][1] - f['Hips'][1] for f in F]; rf = [f['RightFoot'][1] - f['Hips'][1] for f in F]
    r['corr_Lhand_Lfoot'] = round(corr(lh, lf), 2); r['corr_Rhand_Rfoot'] = round(corr(rh, rf), 2)
    r['hand_swing_fwd_range_cm'] = [round(rng(lh), 1), round(rng(rh), 1)]
    r['foot_stride_cm'] = round(rng(lf), 1)
    # loop seam: pose of last vs first (joint positions rel hips) and hips abs
    def pose(f): return [sub(f[j], f['Hips']) for j in ('Head', 'LeftHand', 'RightHand', 'LeftFoot', 'RightFoot')]
    seam = max(norm(sub(a, b)) for a, b in zip(pose(F[0]), pose(F[-1])))
    step = sorted(max(norm(sub(a, b)) for a, b in zip(pose(F[i]), pose(F[i + 1]))) for i in range(n - 1))
    r['loop_seam_cm'] = round(seam, 2); r['median_step_cm'] = round(step[len(step) // 2], 2); r['max_step_cm'] = round(step[-1], 2)
    r['hips_seam_cm'] = round(norm(sub(F[0]['Hips'], F[-1]['Hips'])), 2)
    # speed profile of right hand (rel hips) -> 等速感：速度变异系数
    sp = [norm(sub(sub(F[i + 1]['RightHand'], F[i + 1]['Hips']), sub(F[i]['RightHand'], F[i]['Hips']))) for i in range(n - 1)]
    m = sum(sp) / len(sp); r['Rhand_speed_cv'] = round(math.sqrt(sum((x - m) ** 2 for x in sp) / len(sp)) / (m + 1e-9), 2)
    out[k] = r
json.dump(out, open(os.path.join(d, '_metrics.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
keys = list(next(iter(out.values())).keys())
for kk in keys:
    print(f'{kk:32s}', ' | '.join(f'{c}:{out[c].get(kk)}' for c in out))
