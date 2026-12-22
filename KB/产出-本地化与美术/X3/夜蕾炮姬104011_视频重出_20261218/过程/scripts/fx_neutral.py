# -*- coding: utf-8 -*-
"""入场 SBS 后处理：半透明区（烟雾）里偏绿 / 偏品红的像素去饱和成灰，橙色炮口火光不动。重编码 High@L4.0。
为什么：品红幕上的灰烟解混后会偏绿或偏粉（12-18 候选 B 实测烟变绿）。用法: python fx_neutral.py <in_sbs> <out_sbs> [--crf 20]"""
import sys, subprocess, cv2, numpy as np
FF = r"C:\x3-project\client\Tools\VideoTools\ffmpeg\ffmpeg.exe"
src, dst = sys.argv[1], sys.argv[2]; crf = sys.argv[sys.argv.index("--crf") + 1] if "--crf" in sys.argv else "20"
c = cv2.VideoCapture(src); W2, H, fps = int(c.get(3)), int(c.get(4)), c.get(5); W = W2 // 2
p = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W2}x{H}", "-r", str(fps), "-i", "-",
                      "-an", "-c:v", "libx264", "-crf", crf, "-preset", "slower", "-profile:v", "high", "-level", "4.0", "-refs", "1",
                      "-pix_fmt", "yuv420p", "-movflags", "+faststart", dst], stdin=subprocess.PIPE)
while True:
    ok, f = c.read()
    if not ok: break
    al = f[:, W:, 1].astype(np.float32) / 255; col = f[:, :W].astype(np.float32) / np.maximum(al, 1e-3)[..., None]
    b, g, r = col[..., 0], col[..., 1], col[..., 2]
    bad = (al > 0.02) & (al < 0.95) & ((g > np.maximum(r, b) + 6) | (np.minimum(r, b) > g + 6))
    grey = col.mean(-1, keepdims=True).repeat(3, -1)
    col = np.where(bad[..., None], grey, col)
    f[:, :W] = np.clip(col * al[..., None], 0, 255).astype(np.uint8)
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
