# -*- coding: utf-8 -*-
"""把对口型模型（GRFal video_avatar 吃 video_path+audio_path）重出的说话段，只把「嘴附近变了的区域」贴回原成片。

为什么（2026-11-16 星璃/艾琳娜多语嘴型）：
- video_avatar 给原视频段 + 新语种音频，身体动作逐帧保住（输出帧 j ≈ 原段帧 j），只改嘴；
- 但它会把输入**按时间重采样到 25fps**，并把帧数**向下取整到 16 的倍数**（41 帧回 32、50 帧回 48；与音频长短无关），
  整段替换会让时长/QTE 停点错位 ⇒ 送进去的段长取 25fps 下 16 的倍数（1.92s / 2.56s / 3.20s），贴回时按时间取帧；
- 整帧替换还带来全局轻微发软/偏色（非嘴区平均差 3~10）。
⇒ 按帧号对齐，只在「输出与原帧差异大的区域」（≈嘴/下巴）用软遮罩贴回，其余像素保持原片；段首尾 3 帧渐入渐出。

用法:
  python x3_lipsync_patch.py base.mp4 out.mp4 --patch "seg_start_sec|lipsync.mp4[|face_box[|on_sec|off_sec]]"（用 | 分隔，Windows 盘符带冒号）
    on/off = 只在这段原片时间里贴回（台词开始前 ~0.04s 到结束后 ~0.15s），窗外一律原片。
    ☠必须给：段首尾没声音的地方模型也会改嘴（星璃 QTE① 定格帧 1.4s 闭嘴微笑被改成张嘴露齿）。 [--patch ...]
    face_box = x0,y0,x1,y1（只在这个框里找差异，默认上半身脸部 220,150,520,420 适配 720x1280 俱乐部成片）
  --full：窗内整帧替换（Seedance 视频编辑输出用；2026-11-16 星璃/艾琳娜四语定稿走这个）。
  输出与 base 同分辨率/帧率/帧数，无音轨（游戏成片本来就静音，人声走 ogg）。打印每段贴了多少帧、遮罩面积。
"""
import argparse, subprocess, json, numpy as np, cv2

ap = argparse.ArgumentParser()
ap.add_argument("base"); ap.add_argument("out")
ap.add_argument("--patch", action="append", required=True)
ap.add_argument("--crf", type=int, default=16)
ap.add_argument("--thr", type=float, default=5.0, help="扣掉框内中位差后的阈值（灰度），低于视为没改")
ap.add_argument("--ramp", type=int, default=3)
ap.add_argument("--full", action="store_true", help="on/off 窗内整帧替换（只按 env 渐入渐出，不做差异遮罩）。Seedance 视频编辑输出用这个：画面整体与原片逐帧一致(非脸区差≈3~4)，差异遮罩反而会在嘴边留重影")
a = ap.parse_args()

def probe(p):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,r_frame_rate,nb_frames", "-of", "json", p], capture_output=True, text=True).stdout)["streams"][0]
    n, d = map(int, j["r_frame_rate"].split("/"))
    return j["width"], j["height"], n / d, j["r_frame_rate"]

class LazyFrames:
    """按帧号单调读取的流式解码（11-16：整段读进内存每条 ~265MB，三四段一起会被系统以内存不足杀掉）。"""
    def __init__(self, p, w, h):
        self.p, self.w, self.h, self.proc, self.k, self.cur = p, w, h, None, -1, None
        self.n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_frames", "-show_entries",
                                     "stream=nb_read_frames", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip())
    def __len__(self):
        return self.n
    def __getitem__(self, j):
        if self.proc is None:
            self.proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", self.p, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        assert j >= self.k, "LazyFrames 只能单调向后读"
        while self.k < j:
            buf = self.proc.stdout.read(self.w * self.h * 3)
            f = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3)
            self.cur = f if (self.w, self.h) == (W, H) else cv2.resize(f, (W, H))
            self.k += 1
        return self.cur

W, H, FPS, RATE = probe(a.base)
patches = {}
for spec in a.patch:
    parts = spec.split("|")
    t0, path = float(parts[0]), parts[1]
    box = tuple(map(int, parts[2].split(","))) if len(parts) > 2 else (220, 150, 520, 420)
    on = float(parts[3]) if len(parts) > 3 else -1.0
    off = float(parts[4]) if len(parts) > 4 else 1e9
    lw, lh, _, _ = probe(path)
    L = LazyFrames(path, lw, lh)
    _, _, lfps, _ = probe(path)
    patches[int(round(t0 * FPS))] = (L, box, path, lfps, on, off)

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.base, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", RATE, "-i", "-",
                        "-c:v", "libx264", "-crf", str(a.crf), "-preset", "slow", "-pix_fmt", "yuv420p", "-r", RATE, "-an", a.out], stdin=subprocess.PIPE)
idx, stats = 0, []
active = []  # (start, L, box, path, areas)
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    if idx in patches:
        L, box, path, lfps, on, off = patches[idx]
        active.append([idx, L, box, path, [], lfps, on, off])
    for st in active:
        s, L, (x0, y0, x1, y1), path, areas, lfps, on, off = st
        tnow = idx / FPS
        if tnow < on or tnow > off:
            continue
        j = int(round((idx - s) / FPS * lfps))  # 输出按时间重采样过，原片第 i 帧 ↔ 输出 round(i*lfps/FPS)
        if 0 <= j < len(L):
            g = L[j]
            if a.full:
                env = min(1.0, (idx - s + 1) / a.ramp, (len(L) - j) / a.ramp,
                          (tnow - on) * FPS / a.ramp + 1 / a.ramp if on >= 0 else 1.0, (off - tnow) * FPS / a.ramp + 1 / a.ramp)
                f = (f * (1 - env) + g * env).astype(np.uint8); areas.append(env * 100)
                continue
            d = np.abs(g.astype(np.int16) - f.astype(np.int16)).mean(2).astype(np.float32)
            m = np.zeros_like(d)
            sub = cv2.GaussianBlur(d[y0:y1, x0:x1], (0, 0), 6)
            m[y0:y1, x0:x1] = np.maximum(sub - np.median(sub), 0)  # 扣掉整帧发软/偏色的底差，只留嘴部局部变化
            m = np.clip((m - a.thr) / (a.thr * 1.5), 0, 1)
            m = cv2.dilate(m, np.ones((15, 15), np.uint8))
            m = cv2.GaussianBlur(m, (0, 0), 9)
            env = min(1.0, (idx - s + 1) / a.ramp, (len(L) - j) / a.ramp,
                      (tnow - on) * FPS / a.ramp + 1 / a.ramp if on >= 0 else 1.0, (off - tnow) * FPS / a.ramp + 1 / a.ramp)
            al = (m * env)[..., None]
            f = (f * (1 - al) + g * al).astype(np.uint8)
            areas.append(float((m > 0.5).mean() * 100))
    enc.stdin.write(f.tobytes())
    idx += 1
enc.stdin.close(); enc.wait(); dec.wait()
for s, L, box, path, areas, lfps, on, off in active:
    print(json.dumps({"start_frame": s, "start_sec": round(s / FPS, 3), "frames": len(areas), "lipsync": path,
                      "mask_area_pct_max": round(max(areas or [0]), 2), "mask_area_pct_mean": round(float(np.mean(areas or [0])), 2)}, ensure_ascii=False))
print(json.dumps({"out": a.out, "frames": idx, "fps": RATE}))
