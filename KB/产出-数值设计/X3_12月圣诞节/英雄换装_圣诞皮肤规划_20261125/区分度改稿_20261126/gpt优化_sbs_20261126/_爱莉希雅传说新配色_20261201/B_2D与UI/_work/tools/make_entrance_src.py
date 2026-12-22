"""104006 现役展示 SBS → 平涂绿幕源片（608x1080@30，无音轨），给 seadance25 视频编辑用。"""
import os, sys, cv2, numpy as np, subprocess
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(chr(92), '/')
src = B + '/_现役参考/elysia_skin06_entrance_sbs.mp4'; out = B + '/_work/video/ELB_entrance_src_green.mp4'
c = cv2.VideoCapture(src); ok, f = c.read()
print('corner left', f[5, 5], 'corner right', f[5, 613])
bgcol = f[5, 5].astype(np.float32)          # 左半的底色
G = np.array([68, 217, 4], np.float32)      # BGR 绿幕（同定稿主画幕布色）
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '608x1080', '-r', '30', '-i', '-', '-an', '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
n = 0
while ok:
    col = f[:, :608].astype(np.float32); a = f[:, 608:].astype(np.float32).mean(2, keepdims=True) / 255
    o = col - (1 - a) * bgcol + (1 - a) * G
    p.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes()); n += 1; ok, f = c.read()
p.stdin.close(); p.wait(); print('frames', n)
