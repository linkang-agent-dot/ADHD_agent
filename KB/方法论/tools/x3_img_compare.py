#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""AI 出图验收用的对比图生成器（ref vs 候选，并排 + 局部放大）。

为什么要有它：AI 出图/EDIT 改图的验收判据是「新旧并排比，除了要改的那处找不出第二处差异」。
整图目检抓不到细节漂移（獠牙画没画、鞋跟粗细、手指崩没崩、道具有没有凭空多出），
必须拿同一个相对裁切框在 ref 和候选上各切一刀并排看。这活每个出图案子都要干很多次。

用法：
  # 1) 并排全身（ref 放第一个）
  python x3_img_compare.py --images ref.png cand_a.png cand_b.png --out cmp.png

  # 2) 并排 + 局部放大（box 用 0~1 相对坐标 left,top,right,bottom，可给多个）
  python x3_img_compare.py --images ref.png cand.png --out cmp.png \
      --box 0.33,0.03,0.67,0.16 --box 0.28,0.72,0.72,0.99 \
      --labels 脸 靴子

  # 3) 只要局部放大
  python x3_img_compare.py --images ref.png cand.png --out detail.png \
      --box 0.3,0.4,0.7,1.0 --no-full

说明：
- 所有图按等高缩放后并排，所以尺寸不同（如 941×1672 vs 1888×3344）也能直接比。
- 相对坐标裁切 ⇒ 同一个 box 在不同分辨率的图上切的是同一块内容，不用手算像素。
- 只读不改源文件。
"""
import argparse, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw


def _row(imgs, h, gap=14, bg=(18, 18, 18)):
    rs = [im.resize((max(1, int(im.width * h / im.height)), h), Image.LANCZOS) for im in imgs]
    w = sum(r.width for r in rs) + gap * (len(rs) - 1)
    c = Image.new("RGB", (w, h), bg)
    x = 0
    for r in rs:
        c.paste(r, (x, 0)); x += r.width + gap
    return c


def _crop_rel(im, box):
    W, H = im.size
    l, t, r, b = box
    return im.crop((int(l * W), int(t * H), int(r * W), int(b * H)))


def _label(img, text, bg=(18, 18, 18)):
    if not text:
        return img
    pad = 26
    c = Image.new("RGB", (img.width, img.height + pad), bg)
    c.paste(img, (0, pad))
    ImageDraw.Draw(c).text((6, 5), text, fill=(210, 210, 210))
    return c


def _frames_from_video(path, fps, workdir):
    """按 fps 抽帧，返回帧文件路径列表（需要 ffmpeg 在 PATH 上）。"""
    out = os.path.join(workdir, "f_%03d.png")
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "fps=%s" % fps, out],
                       capture_output=True)
    if r.returncode != 0:
        sys.exit("ffmpeg 抽帧失败: %s" % r.stderr.decode("utf-8", "replace")[:300])
    return [os.path.join(workdir, f) for f in sorted(os.listdir(workdir)) if f.endswith(".png")]


def main():
    ap = argparse.ArgumentParser(description="AI 出图/出片验收对比图（并排 + 局部放大 + 视频抽帧平铺）")
    ap.add_argument("--images", nargs="+", help="第一个当 ref，其余是候选")
    ap.add_argument("--from-video", help="改为从视频抽帧平铺（AI 出片逐帧目检用）")
    ap.add_argument("--fps", default="1.25", help="--from-video 的抽帧频率，默认 1.25（每 0.8s 一帧）")
    ap.add_argument("--cols", type=int, default=6, help="--from-video 平铺列数，默认 6")
    ap.add_argument("--out", required=True)
    ap.add_argument("--box", action="append", default=[],
                    help="局部放大框，相对坐标 l,t,r,b（0~1），可重复")
    ap.add_argument("--labels", nargs="*", default=[], help="每个 box 一个标注，可省")
    ap.add_argument("--full-height", type=int, default=900, help="全身并排行高，默认 900")
    ap.add_argument("--crop-height", type=int, default=340, help="局部放大行高，默认 340")
    ap.add_argument("--no-full", action="store_true", help="不出全身并排行")
    a = ap.parse_args()

    tmpdir = None
    if a.from_video:
        tmpdir = tempfile.mkdtemp(prefix="x3cmp_")
        a.images = _frames_from_video(a.from_video, a.fps, tmpdir)
        if not a.images:
            sys.exit("没抽到帧")
    if not a.images:
        sys.exit("要么给 --images，要么给 --from-video")

    ims = []
    for p in a.images:
        if not os.path.exists(p):
            sys.exit("找不到文件: %s" % p)
        ims.append(Image.open(p).convert("RGB"))

    if a.from_video:
        # 视频模式：忽略 --box，直接按 cols 平铺所有帧
        h, gap = a.crop_height, 8
        rs = [im.resize((max(1, int(im.width * h / im.height)), h), Image.LANCZOS) for im in ims]
        chunks = [rs[i:i + a.cols] for i in range(0, len(rs), a.cols)]
        W = max(sum(i.width for i in c) + gap * (len(c) - 1) for c in chunks)
        H = len(chunks) * h + gap * (len(chunks) - 1)
        out = Image.new("RGB", (W, H), (18, 18, 18))
        y = 0
        for c in chunks:
            x = 0
            for i in c:
                out.paste(i, (x, y)); x += i.width + gap
            y += h + gap
        out.save(a.out)
        print("OK %s  %dx%d  （%d 帧 / %d 列）" % (a.out, out.width, out.height, len(ims), a.cols))
        return

    rows = []
    if not a.no_full:
        rows.append(_label(_row(ims, a.full_height), "全身并排（第一张=ref）"))
    for i, raw in enumerate(a.box):
        try:
            box = tuple(float(x) for x in raw.split(","))
            assert len(box) == 4
        except Exception:
            sys.exit("--box 格式应为 l,t,r,b（0~1），收到: %s" % raw)
        lab = a.labels[i] if i < len(a.labels) else "局部 %d" % (i + 1)
        rows.append(_label(_row([_crop_rel(im, box) for im in ims], a.crop_height), lab))

    if not rows:
        sys.exit("什么都没画：给了 --no-full 又没给 --box")

    gap, W = 12, max(r.width for r in rows)
    H = sum(r.height for r in rows) + gap * (len(rows) - 1)
    out = Image.new("RGB", (W, H), (18, 18, 18))
    y = 0
    for r in rows:
        out.paste(r, (0, y)); y += r.height + gap
    out.save(a.out)
    print("OK %s  %dx%d  （%d 张图 / %d 行）" % (a.out, out.width, out.height, len(ims), len(rows)))


if __name__ == "__main__":
    main()
