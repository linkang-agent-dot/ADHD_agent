from pathlib import Path
import cv2
import numpy as np

VIDEO = Path(r"C:\ADHD_agent\KB\产出-本地化与美术\X3\周年+万圣皮肤首帧图\至尊_柳柳_一周年盛宴礼服\普通皮肤入场_黑底慢水效重出_20260828\source_candidate\liuliu_blackbg_short_ribbon_mk_planted_palm_present_5s_v14.mp4")
TIMES = [0.0, 0.5, 0.7, 1.2, 1.8, 2.4, 2.9, 3.5, 4.1, 4.5, 5.0]

cap = cv2.VideoCapture(str(VIDEO))
foot_centers = []
pelvis_centers = []
for t in TIMES:
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000.0)
    ok, frame = cap.read()
    if not ok:
        raise RuntimeError(f"decode failed at {t:.1f}s")
    b, g, r = cv2.split(frame)
    # Cyan/blue water highlight candidates, limited to the open-hand side.
    mask = ((b > 80) & (b.astype(np.float32) > g * 1.10) &
            (b.astype(np.float32) > r * 1.30)).astype(np.uint8) * 255
    mask[:, 455:] = 0
    mask[:420, :] = 0
    mask[1120:, :] = 0
    count, labels, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    comps = []
    for i in range(1, count):
        x, y, w, h, area = map(int, stats[i])
        if area >= 12:
            comps.append((area, x, y, w, h))
    comps.sort(reverse=True)
    print(f"{t:.1f}s {comps[:8]}")
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    fg = gray > 12
    yy, xx = np.where(fg[1450:1800, 350:750])
    foot_centers.append((float((xx.min() + xx.max()) / 2 + 350),
                         float((yy.min() + yy.max()) / 2 + 1450)))
    yy, xx = np.where(fg[650:1050, 420:700])
    pelvis_centers.append((float((xx.min() + xx.max()) / 2 + 420),
                           float((yy.min() + yy.max()) / 2 + 650)))
cap.release()
print("foot_center_x_range_px", max(x for x, _ in foot_centers) - min(x for x, _ in foot_centers))
print("foot_center_y_range_px", max(y for _, y in foot_centers) - min(y for _, y in foot_centers))
print("pelvis_center_x_range_px", max(x for x, _ in pelvis_centers) - min(x for x, _ in pelvis_centers))
print("pelvis_center_y_range_px", max(y for _, y in pelvis_centers) - min(y for _, y in pelvis_centers))
