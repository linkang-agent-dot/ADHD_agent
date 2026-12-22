from pathlib import Path
import cv2
import numpy as np

VIDEO = Path(r"C:\ADHD_agent\KB\产出-本地化与美术\X3\周年+万圣皮肤首帧图\至尊_柳柳_一周年盛宴礼服\普通皮肤入场_黑底慢水效重出_20260828\source_candidate\liuliu_blackbg_short_ribbon_mk_planted_palm_present_5s_v14.mp4")
OUT = Path(__file__).with_name("source_contact_exact_times.png")
TIMES = [0.0, 0.5, 0.7, 1.2, 1.8, 2.4, 2.9, 3.5, 4.1, 4.5, 5.0]
CELL = (270, 480)

cap = cv2.VideoCapture(str(VIDEO))
cells = []
for t in TIMES:
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000.0)
    ok, frame = cap.read()
    if not ok:
        raise RuntimeError(f"decode failed at {t:.1f}s")
    if t in (0.0, 1.8, 2.4, 2.9, 4.1, 5.0):
        frame_ok, frame_encoded = cv2.imencode(".png", frame)
        if not frame_ok:
            raise RuntimeError(f"frame encode failed at {t:.1f}s")
        frame_encoded.tofile(str(OUT.with_name(f"frame_{t:.1f}s.png")))
    cell = cv2.resize(frame, CELL, interpolation=cv2.INTER_AREA)
    cv2.rectangle(cell, (0, 0), (92, 30), (0, 0, 0), -1)
    cv2.putText(cell, f"{t:.1f}s", (8, 22), cv2.FONT_HERSHEY_SIMPLEX,
                0.62, (255, 255, 255), 2, cv2.LINE_AA)
    cells.append(cell)
cap.release()

blank = np.zeros_like(cells[0])
while len(cells) % 6:
    cells.append(blank.copy())
sheet = np.vstack([np.hstack(cells[i:i + 6]) for i in range(0, len(cells), 6)])
ok, encoded = cv2.imencode(".png", sheet)
if not ok:
    raise RuntimeError(f"encode failed: {OUT}")
encoded.tofile(str(OUT))
print(OUT)
