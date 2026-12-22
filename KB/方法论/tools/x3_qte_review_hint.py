"""审片用：在等待段视频上叠 QTE 操作提示示意（光点 + 弯箭头 + 目标圈 + 手指示范 + 底部小字），让审片人一眼看出「这里在等玩家操作」。

用法：
  python x3_qte_review_hint.py <in.mp4> <out.mp4> --kind swipe --text "滑动解开外袍" --p0 560,420 --p1 650,560 [--ctrl 660,440]
  python x3_qte_review_hint.py <in.mp4> <out.mp4> --kind hold  --text "长按解开金扣" --p0 360,520
  python x3_qte_review_hint.py <in.mp4> <out.mp4> --kind tap   --text "轻点唇边"     --p0 360,250
坐标为视频像素。只做审片示意，不是游戏内资源（游戏内提示由 QTE 播放器按 json 绘制）。

为什么（2026-11-10）：用户看星璃审片说「有东西重复了」——等待循环播了两遍、同一个捏袍边姿势停 ~10 秒，
看着像片子卡了。审片规则：等待循环只播一遍，并叠这个提示示意。
"""
import argparse
import math
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

GOLD = (255, 214, 120)


def pt(s):
    x, y = s.split(",")
    return float(x), float(y)


def bez(p0, c, p1, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--kind", choices=["swipe", "hold", "tap"], required=True)
    ap.add_argument("--text", required=True)
    ap.add_argument("--p0", type=pt, required=True)
    ap.add_argument("--p1", type=pt)
    ap.add_argument("--ctrl", type=pt)
    ap.add_argument("--font", default=r"C:\Windows\Fonts\msyhbd.ttc")
    a = ap.parse_args()
    info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate",
                           "-of", "csv=p=0", a.src], capture_output=True, text=True).stdout.strip().split(",")
    W, H = int(info[0]), int(info[1])
    fps = info[2]
    p0 = a.p0
    p1 = a.p1 or p0
    c = a.ctrl or ((p0[0] + p1[0]) / 2 + (p1[1] - p0[1]) * 0.35, (p0[1] + p1[1]) / 2 - (p1[0] - p0[0]) * 0.35)
    font = ImageFont.truetype(a.font, int(W * 0.042))
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", fps, "-i", "-",
                            "-i", a.src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                            "-c:a", "copy", "-shortest", a.dst], stdin=subprocess.PIPE)
    num, den = fps.split("/")
    rate = float(num) / float(den)
    n = 0
    period = 1.6  # 手指示范周期（秒）
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        im = Image.frombuffer("RGB", (W, H), buf).convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        t = n / rate
        ph = (t % period) / period
        pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 1.2)
        r0 = W * 0.022
        # 起点光点（呼吸）
        rr = r0 * (1.6 + 0.6 * pulse)
        d.ellipse([p0[0] - rr, p0[1] - rr, p0[0] + rr, p0[1] + rr], fill=GOLD + (int(60 + 50 * pulse),))
        d.ellipse([p0[0] - r0, p0[1] - r0, p0[0] + r0, p0[1] + r0], fill=GOLD + (230,))
        if a.kind == "swipe":
            # 虚线弯箭头 + 目标空心圈
            pts = [bez(p0, c, p1, k / 40) for k in range(41)]
            for k in range(0, 40, 2):
                d.line([pts[k], pts[k + 1]], fill=(255, 255, 255, 200), width=max(3, W // 180))
            ex, ey = pts[-1]
            px, py = pts[-4]
            ang = math.atan2(ey - py, ex - px)
            L = W * 0.03
            for s in (+1, -1):
                d.line([(ex, ey), (ex - L * math.cos(ang + s * 0.5), ey - L * math.sin(ang + s * 0.5))],
                       fill=(255, 255, 255, 230), width=max(3, W // 160))
            R = W * 0.04
            d.ellipse([p1[0] - R, p1[1] - R, p1[0] + R, p1[1] + R], outline=GOLD + (230,), width=max(3, W // 200))
            # 手指示范：沿路径移动的白色触点 + 拖尾
            if ph < 0.75:
                u = ph / 0.75
                for k in range(6):
                    uu = max(0.0, u - k * 0.04)
                    x, y = bez(p0, c, p1, uu)
                    rk = W * 0.028 * (1 - k * 0.13)
                    d.ellipse([x - rk, y - rk, x + rk, y + rk], fill=(255, 255, 255, int(200 * (1 - k / 6))))
        elif a.kind == "hold":
            # 进度环示范
            R = W * 0.055
            prog = min(1.0, ph / 0.8)
            d.ellipse([p0[0] - R, p0[1] - R, p0[0] + R, p0[1] + R], outline=(255, 255, 255, 120), width=max(4, W // 150))
            d.arc([p0[0] - R, p0[1] - R, p0[0] + R, p0[1] + R], -90, -90 + 360 * prog, fill=GOLD + (240,), width=max(4, W // 150))
        else:
            # 点击涟漪
            R = W * (0.03 + 0.06 * ph)
            d.ellipse([p0[0] - R, p0[1] - R, p0[0] + R, p0[1] + R], outline=(255, 255, 255, int(230 * (1 - ph))), width=max(3, W // 180))
        # 底部小字胶囊
        tb = d.textbbox((0, 0), a.text, font=font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        cx, cy = W / 2, H * 0.885
        padx, pady = W * 0.05, W * 0.022
        d.rounded_rectangle([cx - tw / 2 - padx, cy - th / 2 - pady, cx + tw / 2 + padx, cy + th / 2 + pady],
                            radius=int(th / 2 + pady), fill=(0, 0, 0, 150), outline=GOLD + (160,), width=2)
        d.text((cx - tw / 2 - tb[0], cy - th / 2 - tb[1]), a.text, font=font, fill=(255, 240, 210, 255))
        out = Image.alpha_composite(im, ov).convert("RGB")
        enc.stdin.write(np.asarray(out).tobytes())
        n += 1
    enc.stdin.close()
    enc.wait()
    dec.wait()
    print(f"frames {n} -> {a.dst}")


if __name__ == "__main__":
    main()
