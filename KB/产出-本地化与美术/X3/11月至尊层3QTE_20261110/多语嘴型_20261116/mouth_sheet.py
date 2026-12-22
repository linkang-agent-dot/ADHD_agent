# 每句一张嘴部 0.1s 拼图：第 1 行原片，下面各语种；嘴的位置按「成片与原片差异」的质心自动找（找不到=没改上）。
import cv2, numpy as np, sys, os
WD, VID = sys.argv[1], r"C:\x3-project\client\Assets\Res\Video\HeroClubVideo"
S = {"xingli": ("RoleF1044_104404_interact_intimate_qte", [("01", 1.48, 1.55), ("02", 8.064, 1.0), ("03", 13.934, 0.84)]),
     "elina": ("RoleF1047_104703_interact_intimate_qte", [("01", 2.3, 1.65), ("02", 16.303, 1.45)])}
def grab(p, ts):
    c = cv2.VideoCapture(p); out = []
    for t in ts:
        c.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * 24))); ok, f = c.read(); out.append(f)
    return out
for ch, (stem, lines) in S.items():
    for n, t, dur in lines:
        ts = list(np.arange(t - 0.1, t + dur + 0.15, 0.1))
        base = grab(os.path.join(VID, stem + ".mp4"), ts)
        rows, cens = [], []
        langs = ["en", "ru", "de", "fr"]
        L = {l: grab(os.path.join(WD, f"{stem}_{l}.mp4"), ts) for l in langs}
        acc = np.zeros(base[0].shape[:2], np.float32)
        for l in langs:
            for a, b in zip(base, L[l]): acc += np.abs(a.astype(np.float32) - b).mean(2)
        acc = cv2.GaussianBlur(acc, (0, 0), 8); y, x = np.unravel_index(acc.argmax(), acc.shape)
        y0, x0 = max(0, y - 70), max(0, x - 90)
        crop = lambda f: cv2.resize(f[y0:y0 + 140, x0:x0 + 180], (126, 98))
        for name, F in [("cn", base)] + [(l, L[l]) for l in langs]:
            r = np.hstack([crop(f) for f in F]); cv2.putText(r, name, (2, 12), 0, 0.4, (0, 255, 255), 1); rows.append(r)
        img = np.vstack(rows)
        for k, tt in enumerate(ts): cv2.putText(img, f"{tt:.1f}", (k * 126 + 30, img.shape[0] - 4), 0, 0.35, (0, 255, 0), 1)
        out = os.path.join(WD, f"mouth_{ch}_{n}.jpg"); cv2.imencode(".jpg", img)[1].tofile(out)
        print(out, "peak diff", round(float(acc.max()), 1), "at", (int(x), int(y)))
