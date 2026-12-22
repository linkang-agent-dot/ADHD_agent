"""展示 SBS 合成：veed 去背 alpha 为主；挥剑拖尾/运动模糊剑身这类 veed 抠掉的半透明特效，用 101706 现役 SBS 同时刻的 alpha
（动作是逐帧沿用的）× 「灰底片里该像素确实不是灰底」补回来，颜色从灰底片反解。输出 1216x1080 / 30fps / 无音轨 / 左彩右 alpha。
python sbs_hybrid.py GRAY.mp4 VEED_SBS.mp4 ORIG_SBS.mp4 OUT.mp4"""
import sys, subprocess, numpy as np, cv2
gray_p, veed_p, orig_p, out = sys.argv[1:5]
HW, H = 608, 1080
cg, cv_, co = cv2.VideoCapture(gray_p), cv2.VideoCapture(veed_p), cv2.VideoCapture(orig_p)
fps = cg.get(5); n = int(cg.get(7)); ofps = co.get(5); on = int(co.get(7))
orig = []
while True:
    ok, f = co.read()
    if not ok: break
    orig.append(f[:, f.shape[1] // 2:, 0].copy())
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{HW * 2}x{H}', '-r', str(fps), '-i', '-',
                       '-vf', 'fps=30,format=yuv420p', '-an', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-b:v', '1500k',
                       '-maxrate', '3000k', '-bufsize', '4000k', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
added = []
for i in range(n):
    ok1, g = cg.read(); ok2, v = cv_.read()
    if not (ok1 and ok2): break
    g = cv2.resize(g, (HW, H), interpolation=cv2.INTER_AREA).astype(np.float32)
    w = v.shape[1] // 2
    vc = cv2.resize(v[:, :w], (HW, H), interpolation=cv2.INTER_AREA).astype(np.float32)
    va = cv2.resize(v[:, w:, 0], (HW, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    oa = orig[min(len(orig) - 1, int(round(i / fps * ofps)))].astype(np.float32) / 255
    oa = cv2.dilate(oa, np.ones((5, 5), np.uint8))            # 容 2px 时间/位置漂移
    bg = np.median(g[:60, :60].reshape(-1, 3), 0)
    diff = np.abs(g - bg).max(2)
    notgray = np.clip((diff - 14) / 28, 0, 1)
    extra = cv2.GaussianBlur(oa * notgray, (0, 0), 0.7)
    a = np.maximum(va, extra)
    use = (extra > va + 0.05)[..., None]
    rec = np.clip((g - (1 - a[..., None]) * bg) / np.maximum(a[..., None], 0.08), 0, 255)
    col = np.where(use, rec, vc); col[a < 0.02] = 0
    added.append(float(((extra > va + 0.05) & (a > 0.1)).mean()))
    ff.stdin.write(np.clip(np.hstack([col, np.repeat((a * 255)[..., None], 3, 2)]), 0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
print('frames', len(added), 'max added %', round(max(added) * 100, 2), 'frames with >0.2% added', sum(1 for x in added if x > 0.002))
