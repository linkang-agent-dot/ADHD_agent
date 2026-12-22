# -*- coding: utf-8 -*-
"""SBS 成片逐帧验收：头部区半透明占比 / 首尾 MAD / 帧间差 / 碰边 / 人物高度与底边。
头部区 = 每帧人物 alpha>128 外框顶部 45% 高的整行带；占比 = 该带内 20<a<235 像素数 / a>20 像素数。
用法: python sbs_qa.py <sbs.mp4> [--json out.json]"""
import sys, json, cv2, numpy as np
src = sys.argv[1]
c = cv2.VideoCapture(src); fr = []
while True:
    ok, f = c.read()
    if not ok: break
    fr.append(f)
H, W2 = fr[0].shape[:2]; W = W2 // 2
semi, heights, tops, bots, edge, diffs = [], [], [], [], 0, []
prev = None
for i, f in enumerate(fr):
    a = f[:, W:, 1].astype(np.int16)
    ys, xs = np.where(a > 128)
    t, b = ys.min(), ys.max(); hb = t + int(0.45 * (b - t))
    band = a[t:hb + 1]
    s = ((band > 20) & (band < 235)).sum() / max(1, (band > 20).sum())
    semi.append(float(s)); heights.append(int(b - t)); tops.append(int(t)); bots.append(int(b))
    m = a > 20
    if m[:, :2].any() or m[:, -2:].any() or m[:2].any() or m[-2:].any(): edge += 1
    if prev is not None: diffs.append(float(np.abs(f.astype(np.int16) - prev).mean()))
    prev = f.astype(np.int16)
mad = float(np.abs(fr[0].astype(np.int16) - fr[-1].astype(np.int16)).mean())
d = np.array(diffs)
r = dict(file=src.replace('\\', '/').split('/')[-1], size=f"{W2}x{H}", frames=len(fr),
         head_semi_max=round(max(semi) * 100, 2), head_semi_med=round(float(np.median(semi)) * 100, 2),
         head_semi_max_frame=int(np.argmax(semi)),
         loop_mad=round(mad, 2), diff_max=round(float(d.max()), 2), diff_med=round(float(np.median(d)), 2),
         diff_max_frame=int(d.argmax()) + 1, edge_frames=edge,
         height_pct_min=round(min(heights) / H * 100, 1), height_pct_max=round(max(heights) / H * 100, 1),
         height_var_pct=round((max(heights) - min(heights)) / max(heights) * 100, 1),
         top_pct_med=round(float(np.median(tops)) / H * 100, 1), bottom_pct_med=round(float(np.median(bots)) / H * 100, 1))
print(json.dumps(r, ensure_ascii=False))
if '--json' in sys.argv: json.dump(r, open(sys.argv[sys.argv.index('--json') + 1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
