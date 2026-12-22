"""蓝幕（seadance 改出来的不均匀天蓝底）本地色键 → 俱乐部规格 SBS。
alpha 由「蓝色优势」 d = B - max(R,G) 决定：d<=T0 全不透明，d>=T1 全透明，中间线性（保留丝带/光晕半透明）；
去蓝溢色：B 压到 max(R,G)+少量。颜色预乘后放左半，alpha 放右半。
python bluekey.py SRC OUT HALF_W H FPS [T0 T1]
"""
import sys, subprocess
import numpy as np, cv2

src, out, hw, H, fps = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
T0, T1 = (float(sys.argv[6]), float(sys.argv[7])) if len(sys.argv) > 7 else (40.0, 110.0)
cap = cv2.VideoCapture(src)
vw, vh = int(cap.get(3)), int(cap.get(4))
s = H / vh; nw = round(vw * s)
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{hw * 2}x{H}',
                       '-r', str(cap.get(5)), '-i', '-', '-vf', f'fps={fps},format=yuv420p', '-an', '-c:v', 'libx264',
                       '-profile:v', 'high', '-preset', 'slow', '-b:v', '2200k', '-maxrate', '3000k', '-bufsize', '4000k',
                       '-movflags', '+faststart', out], stdin=subprocess.PIPE)
n = 0
while True:
    ok, f = cap.read()
    if not ok: break
    f = cv2.resize(f, (nw, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    b, g, r = f[..., 0], f[..., 1], f[..., 2]
    d = b - np.maximum(r, g)
    a = 1 - np.clip((d - T0) / (T1 - T0), 0, 1)
    a = cv2.GaussianBlur(a, (0, 0), 0.8)
    # 小孤岛清掉（背景里的零星亮点）
    m = (a > 0.5).astype(np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    small = np.isin(lab, [i for i in range(1, k) if st[i, cv2.CC_STAT_AREA] < 60])
    a[small] = 0
    f[..., 0] = np.minimum(b, np.maximum(r, g) + 12)
    col = f * a[..., None]
    can = np.zeros((H, hw * 2, 3), np.float32)
    x0 = (hw - nw) // 2
    can[:, x0:x0 + nw] = col
    can[:, hw + x0:hw + x0 + nw] = (a * 255)[..., None]
    ff.stdin.write(np.clip(can, 0, 255).astype(np.uint8).tobytes()); n += 1
ff.stdin.close(); ff.wait(); print('frames', n)
