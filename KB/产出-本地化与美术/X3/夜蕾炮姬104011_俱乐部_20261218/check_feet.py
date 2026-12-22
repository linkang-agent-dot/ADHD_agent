"""双脚平站验收（12-11 协调方要求 103407「双脚鞋底同高、不迈步」）。
对 payload 里的成片 SBS 逐帧：alpha>32 → 去细长道具（开运算 k=9，最大连通域）→ 取人物脚底附近（最低 160 行）、
以人物躯干中心 cx 左右分开，各取最低点 = 左/右鞋底 Y，以及各自鞋底处的水平中心 X。
判据：每帧 |左鞋底Y-右鞋底Y| <= 6px；全程左右鞋底 Y 各自漂移 <= 3px、鞋 X 漂移 <= 6px（不迈步）。
用法：python check_feet.py RoleF1034_103407_idle_sbs.mp4 ...（缺省=payload 下全部 103407）"""
import cv2, json, sys, numpy as np
from pathlib import Path
R = Path(__file__).parent; P = R / 'payload'


def feet(a, cx):
    m = (a > 32).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8); m = lab == 1 + int(np.argmax(st[1:, 4]))
    ys, xs = np.where(m); bot = ys.max(); band = (ys > bot - 160)
    out = []
    for side in (xs < cx, xs >= cx):
        sel = band & side
        if not sel.any(): out.append((None, None)); continue
        yb = int(ys[sel].max()); xx = xs[sel & (ys >= yb - 6)]; out.append((yb, float(xx.mean())))
    return out


def run(name):
    pp = Path(name) if Path(name).is_absolute() else P / name; c = cv2.VideoCapture(str(pp)); ok, f = c.read(); a0 = f[:, 810:, 2]
    import sys as _s; _s.path.insert(0, str(R)); from person_box import person_box
    cx = person_box(a0)['cx']; rows = []
    c.set(1, 0)
    while True:
        ok, f = c.read()
        if not ok: break
        (yl, xl), (yr, xr) = feet(f[:, 810:, 2], cx); rows.append((yl, xl, yr, xr))
    c.release(); A = np.array(rows, float)
    diff = np.abs(A[:, 0] - A[:, 2]); res = {'file': name, 'frames': len(rows), 'first_left_right_sole_y': [rows[0][0], rows[0][2]],
           'max_sole_y_diff': float(diff.max()), 'left_sole_y_range': [float(A[:, 0].min()), float(A[:, 0].max())],
           'right_sole_y_range': [float(A[:, 2].min()), float(A[:, 2].max())],
           'left_x_drift': float(A[:, 1].max() - A[:, 1].min()), 'right_x_drift': float(A[:, 3].max() - A[:, 3].min())}
    res['pass'] = {'soles_level<=6': bool(res['max_sole_y_diff'] <= 6), 'sole_y_drift<=3': bool(np.ptp(A[:, 0]) <= 3 and np.ptp(A[:, 2]) <= 3),
                   'no_step_x_drift<=6': bool(res['left_x_drift'] <= 6 and res['right_x_drift'] <= 6)}
    return res


if __name__ == '__main__':
    names = sys.argv[1:] or sorted(p.name for p in P.glob('RoleF1040_104011_*_sbs.mp4'))
    out = [run(n) for n in names]
    for r in out: print(r['file'], r['first_left_right_sole_y'], 'diff', r['max_sole_y_diff'], 'L', r['left_sole_y_range'], 'R', r['right_sole_y_range'], 'xdrift', round(r['left_x_drift'], 1), round(r['right_x_drift'], 1), all(r['pass'].values()))
    (R / 'feet_check.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
