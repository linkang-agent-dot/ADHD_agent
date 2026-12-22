"""展示视频重染回片（绿幕）里，王冠顶上那颗小宝石模型没改蓝（仍偏红/粉）：逐帧在头顶窄带内把「非幕布、高饱和、色相不在蓝区」的像素改成蓝宝石色（亮度保留）。
python gemfix.py IN.mp4 OUT.mp4"""
import sys, subprocess, cv2, numpy as np
src, out = sys.argv[1:3]
c = cv2.VideoCapture(src); W, H, fps = int(c.get(3)), int(c.get(4)), c.get(5)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-an', '-c:v', 'libx264', '-crf', '8', '-pix_fmt', 'yuv444p', out], stdin=subprocess.PIPE)
tot = 0; n = 0
while True:
    ok, f = c.read()
    if not ok: break
    fi = f.astype(np.int32); ex = fi[..., 1] - np.maximum(fi[..., 0], fi[..., 2])
    fg = ex < 40
    fgc = cv2.morphologyEx(fg.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
    ys, xs = np.where(fgc)
    top, bot = ys.min(), ys.max(); h = bot - top
    band = np.zeros_like(fg); cx = int(np.median(xs[ys < top + max(6, int(0.03 * h))]))
    r = max(8, int(0.03 * h)); band[top:top + max(7, int(0.035 * h)), max(0, cx - r):cx + r] = True
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); hue = hsv[..., 0].astype(int) * 2; s = hsv[..., 1] / 255.0
    bad = (hue > 285) | (hue < 9) | ((hue > 70) & (hue < 170))   # 红/粉/品红，或被幕布染绿的宝石像素；肤色(10~30)不动
    m = band & (ex < 25) & (s > 0.38) & bad
    m = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    m &= band & (ex < 40) & (s > 0.25) & bad
    if m.any():
        v = hsv[..., 2][m].astype(np.float32) / 255
        f[m] = np.stack([np.clip(60 + 190 * v, 0, 255), np.clip(20 + 80 * v, 0, 255), np.clip(10 + 40 * v, 0, 255)], 1).astype(np.uint8)   # BGR 蓝宝石
    tot += int(m.sum()); n += 1
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print('frames', n, 'avg fixed px/frame', round(tot / n, 1))
