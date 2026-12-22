# -*- coding: utf-8 -*-
"""从已定稿互动视频里挑帧做「互动未解锁首帧」候选（HeroSkin interact_*_locked_firstframe，1000x1600 不透明）。
为什么从视频抽而不重画：①与视频完全一致 ②内衣态静帧走生图会被内容闸拦，抽帧零风险 ③零生成成本。
每个时间点出两种构图：full＝全宽裁到 5:8（去掉底部），tight＝收紧到胸腰以上（更有吸引力的近景）。
可选轻度调色：暖色 + 暗角，让缩略图在 UI 里更跳。
用法: python pick_video_teaser_frames.py <视频> <输出目录> <前缀> <秒,秒,...> [--grade]
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageEnhance, ImageDraw, ImageFilter

FF = r"C:\Users\linkang\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe"
W, H = 1000, 1600


def grab(video, t):
    tmp = os.path.join(tempfile.gettempdir(), "_teaser_%s.png" % str(t).replace(".", "_"))
    subprocess.run([FF, "-y", "-loglevel", "error", "-ss", str(t), "-i", video, "-frames:v", "1", tmp], check=True)
    im = Image.open(tmp).convert("RGB")
    os.remove(tmp)
    return im


def crop_ratio(im, top_frac, width_frac):
    """按 5:8 裁：width_frac=保留宽度占比（居中），top_frac=裁框顶边相对高度位置。"""
    w, h = im.size
    cw = int(w * width_frac)
    ch = int(cw * H / W)
    x0 = (w - cw) // 2
    y0 = min(int(h * top_frac), h - ch)
    return im.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS)


def grade(im):
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.08)
    r, g, b = im.split()
    r = r.point(lambda v: min(255, int(v * 1.04)))
    b = b.point(lambda v: int(v * 0.97))
    im = Image.merge("RGB", (r, g, b))
    mask = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(mask)
    d.ellipse((-W * 0.25, -H * 0.15, W * 1.25, H * 1.15), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(160))
    dark = ImageEnhance.Brightness(im).enhance(0.62)
    return Image.composite(im, dark, mask)


def main():
    video, out, prefix, times = sys.argv[1], sys.argv[2], sys.argv[3], [float(x) for x in sys.argv[4].split(",")]
    do_grade = "--grade" in sys.argv
    os.makedirs(out, exist_ok=True)
    made = []
    for t in times:
        im = grab(video, t)
        for tag, (top, wf) in {"full": (0.0, 1.0), "tight": (0.03, 0.78)}.items():
            c = crop_ratio(im, top, wf)
            if do_grade:
                c = grade(c)
            p = os.path.join(out, "%s_%05.2fs_%s.png" % (prefix, t, tag))
            c.save(p)
            made.append(p)
    # 联系表
    th = [Image.open(p).resize((250, 400)) for p in made]
    cols = 4
    rows = (len(th) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 260, rows * 440), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for i, (p, t) in enumerate(zip(made, th)):
        x, y = (i % cols) * 260 + 5, (i // cols) * 440 + 5
        sheet.paste(t, (x, y))
        d.text((x + 4, y + 404), "%02d %s" % (i + 1, os.path.basename(p)[len(prefix) + 1:-4]), fill=(230, 230, 230))
    sp = os.path.join(out, "%s_候选联系表.jpg" % prefix)
    sheet.save(sp, quality=88)
    print(sp)
    for i, p in enumerate(made):
        print("%02d" % (i + 1), p)


if __name__ == "__main__":
    main()
