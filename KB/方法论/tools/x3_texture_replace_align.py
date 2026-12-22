# -*- coding: utf-8 -*-
"""x3_texture_replace_align.py — 用美术新图替换现役贴图，按「落地点不变」对齐（零拉伸）

## 为什么需要它

美术重出一版资源时，**新旧图的宽高比往往不一样**（换了渲染机位/构图）。
直接缩放到画幅尺寸丢进去，游戏里的物件会**飘位 + 变大小**；
强行拉伸对齐宽高则**变形**（已被否决的做法，见 memory reference_x3_herocard_head_baseline）。

正确做法 = 认清哪个锚点不能动：
  - 世界地图上的建筑/主城 → **底边（落地点）+ 水平中心**不能动，高度顺其自然
  - 受 UI 框约束的 icon    → **旧内容外接框**是上限，宁可留白也不能撑爆

本工具把这两种对齐都固化下来，并自带验收产物（棋盘格新旧对比图）。

## 用法

    # 主贴图：底边+中心对齐，高度撑满可用画幅
    python x3_texture_replace_align.py --src D:\\003.1.png \\
        --ref C:\\x3-project\\client\\Assets\\...\\Homeland_X.png \\
        --out NEW_tex.png --mode ground --top-margin 8

    # icon：等比塞进旧内容外接框内，绝不超出
    python x3_texture_replace_align.py --src D:\\003.1.png \\
        --ref C:\\x3-project\\client\\Assets\\...\\icon_x.png \\
        --out NEW_icon.png --mode fitbox

    # 只量不写（先看新旧构图差多少）
    python x3_texture_replace_align.py --src a.png --ref b.png --measure-only

## 坑（都是实测踩出来的）

1. ☠ **别拿聊天里粘贴给你的图当源** —— Claude Code 传图会把 RGBA 合成到白底，
   alpha 恒为 255，据此会误判「源图没有透明通道」。必须要磁盘原文件路径。
   （2026-09-22 星辉蛋糕城实证，见 memory feedback_transparent_asset_diff_check）

2. ☠ **抠图工具出来的主体 alpha 常是 240~254 不是 255**（GRFal remove_background / removebg 都这样）。
   本工具默认把 `alpha >= --alpha-solid`(默认250) 归一到 255，**边缘羽化值保持不动**。
   不归一的话整块物件在引擎里微微半透明。

3. ⚠️ **换图不改 prefab**。物件比例变了以后，同目录的 `_Shadow` / `_ripple` 等配套贴图
   和 prefab 里的影子位置可能要跟着挪 —— 本工具不碰，交给真机确认。

4. ⚠️ `--mode ground` 下若新图更高瘦，宽度会比旧版窄几个百分点（等比的必然结果）。
   工具会打印出来，超过 `--warn-pct`(默认10%) 会显式告警 —— 那种情况该回去问美术要对齐机位的版本。
"""
import argparse
import io
import os
import sys

try:
    from PIL import Image, ImageDraw
except ImportError:
    sys.exit('need Pillow:  pip install Pillow')


def content_bbox(im, thr=8):
    """不透明内容的包围盒。thr 以下的 alpha 视为背景。"""
    return im.getchannel('A').point(lambda v: 255 if v > thr else 0).getbbox()


def load_rgba(path):
    im = Image.open(path).convert('RGBA')
    bb = content_bbox(im)
    if bb is None:
        sys.exit('%s 整张全透明，没有内容' % path)
    return im, bb


def describe(tag, im, bb):
    w, h = im.size
    cw, ch = bb[2] - bb[0], bb[3] - bb[1]
    print('%-10s 画幅%-12s 内容%dx%d 宽高比%.3f | 底边y=%d 中心x=%d'
          % (tag, '%dx%d' % (w, h), cw, ch, 1.0 * cw / ch, bb[3], (bb[0] + bb[2]) // 2))
    return cw, ch


def normalize_alpha(im, solid):
    """抠图残留的 253/254 主体归一到 255，边缘羽化不动。"""
    a = im.getchannel('A')
    hist = a.histogram()
    near = sum(hist[solid:255])
    im.putalpha(a.point(lambda v: 255 if v >= solid else v))
    return near


def checker(im, cell=None):
    w, h = im.size
    c = cell or max(8, w // 16)
    cb = Image.new('RGBA', (w, h), (255, 255, 255, 255))
    d = ImageDraw.Draw(cb)
    for y in range(0, h, c):
        for x in range(0, w, c):
            if ((x // c) + (y // c)) % 2:
                d.rectangle([x, y, x + c, y + c], fill=(203, 203, 210, 255))
    return Image.alpha_composite(cb, im).convert('RGB')


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--src', required=True, help='美术新图（磁盘原文件，不是聊天粘贴的）')
    ap.add_argument('--ref', required=True, help='现役贴图（决定画幅与锚点）')
    ap.add_argument('--out', help='输出路径；--measure-only 时可省')
    ap.add_argument('--mode', default='ground', choices=['ground', 'fitbox', 'center'],
                    help='ground=底边+中心对齐撑满高度（世界地图物件）；'
                         'fitbox=等比塞进旧内容外接框（受UI框约束的icon）；'
                         'center=画幅居中按 --fill 放大（icon 嫌小时用这个）')
    ap.add_argument('--top-margin', type=int, default=8,
                    help='ground 模式顶部留白，防贴边被 mipmap 吃掉')
    ap.add_argument('--fill', type=float, default=82.0,
                    help='center 模式：内容高度占画幅的百分比')
    ap.add_argument('--bias-y', type=int, default=4,
                    help='center 模式：垂直中心相对画幅中心下移多少像素'
                         '（icon 通常略偏下更稳，对齐旧版观感）')
    ap.add_argument('--alpha-solid', type=int, default=250,
                    help='>=该值的 alpha 归一到 255')
    ap.add_argument('--warn-pct', type=float, default=10.0,
                    help='内容宽度相对旧版缩水超过该百分比就告警')
    ap.add_argument('--verify', help='另存一张新旧棋盘格对比图，便于人工验收')
    ap.add_argument('--measure-only', action='store_true', help='只量不写')
    a = ap.parse_args()

    src, sbb = load_rgba(a.src)
    ref, rbb = load_rgba(a.ref)
    print('=== 量测 ===')
    scw, sch = describe('新图', src, sbb)
    rcw, rch = describe('现役', ref, rbb)
    ratio_delta = abs(1.0 * scw / sch - 1.0 * rcw / rch)
    print('宽高比差 %.3f %s' % (ratio_delta,
          '(构图一致，直接等比即可)' if ratio_delta < 0.01 else '(← 机位变了，只能按锚点对齐)'))

    if a.measure_only:
        return
    if not a.out:
        sys.exit('要写文件请给 --out')

    W, H = ref.size
    core = src.crop(sbb)
    near = normalize_alpha(core, a.alpha_solid)
    print('\n=== 生成 ===')
    print('alpha 归一: %d 个 [%d,255) 像素 -> 255' % (near, a.alpha_solid))

    bottom_y = rbb[3]
    center_x = (rbb[0] + rbb[2]) // 2

    if a.mode == 'fitbox':
        # 等比塞进旧内容外接框，绝不超出
        nh = rch
        nw = int(round(scw * nh / float(sch)))
        if nw > rcw:
            nw = rcw
            nh = int(round(sch * nw / float(scw)))
    elif a.mode == 'center':
        # 画幅居中放大：高度占画幅 --fill%，宽度超界时回退按宽算
        nh = int(round(H * a.fill / 100.0))
        nw = int(round(scw * nh / float(sch)))
        if nw > W - 4:
            nw = W - 4
            nh = int(round(sch * nw / float(scw)))
        center_x = W // 2
        bottom_y = H // 2 + a.bias_y + nh // 2
        if bottom_y > H - 2:
            bottom_y = H - 2
    else:
        # 底边+中心固定，高度撑满可用画幅
        nh = bottom_y - a.top_margin
        nw = int(round(scw * nh / float(sch)))
        half = nw / 2.0
        room = min(center_x - 2, W - 2 - center_x)
        if half > room:
            nw = int(room * 2)
            nh = int(round(sch * nw / float(scw)))

    im = core.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    canvas.paste(im, (int(round(center_x - nw / 2.0)), bottom_y - nh))

    nbb = content_bbox(canvas)
    dw = 100.0 * (nw - rcw) / rcw
    dh = 100.0 * (nh - rch) / rch
    print('内容 %dx%d (旧 %dx%d)  宽%+.1f%% 高%+.1f%%' % (nw, nh, rcw, rch, dw, dh))
    print('落位 bbox=%s  底边%d (旧%d)  中心x=%d (旧%d)'
          % (str(nbb), nbb[3], rbb[3], (nbb[0] + nbb[2]) // 2, center_x))
    if abs(dw) > a.warn_pct:
        print('⚠️  宽度相对旧版变化 %+.1f%% 超过阈值 —— 物件在场景里的占地会明显变化，'
              '建议回去要「对齐原机位」的版本' % dw)

    canvas.save(a.out)
    print('已写出 %s' % a.out)

    if a.verify:
        S = 520
        pane = []
        for lab, im2 in (('旧', ref), ('新', canvas)):
            pane.append(checker(im2).resize((S, S), Image.LANCZOS))
        out = Image.new('RGB', (S * 2 + 18, S + 12), (235, 235, 240))
        out.paste(pane[0], (6, 6))
        out.paste(pane[1], (S + 12, 6))
        out.save(a.verify)
        print('验收图（左旧右新）已写出 %s' % a.verify)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
