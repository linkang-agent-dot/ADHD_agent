# -*- coding: utf-8 -*-
r"""开箱面板「底部承托面」（箱子落座的桌面）收尾：配色新出 + alpha 移植原件。

## 为什么要有这一张
`ActvCrafting.c9 DK_BottomBg` 是**箱子落座的承托面**，不是可省的装饰。
我一度按「去年周年 1506 的 c9 是空的」把它清掉 → 实机箱子悬空（用户："少个桌子"）。
⇒ **c9 是功能件**，节日换皮必须换、不能清。

## 规格（照现役 img_Activity_NewYear_bg_5.png 实测）
540×364 RGBA · 93% 不透明 · **顶部约 30 行渐隐**、往下满宽 540。
顶部那道渐隐是让桌面与上方全屏背景无缝衔接的，位置和梯度都不能自己发明。

## 手法：只生成配色，**alpha 通道直接移植原件**
沿用 linkang-08 出拼图背景框那招（已验证）：
生成的是不透明的桌面画面 → 缩放到 540×364 → **把 `NewYear_bg_5` 的 alpha 逐像素搬过来**。
这样承托位置、顶部渐隐梯度与现役件**一比一**，绝不会出现"桌面高了半格"这类对不齐。
比让模型自己画透明渐变可靠得多（模型给的 alpha 永远对不上槽位）。

## 收工验真（差分法，不看肉眼）
白底 vs 黑底合成：不透明区最大差应为 0（真不透明）、渐隐区应 >0（真半透明）、
且 alpha 直方图与原件**逐值一致**。
"""
import io
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "_raw")
REF = r"C:\x3-project\client\Assets\Res\UI\Spirits\ActivityImg_Download\img_Activity_NewYear_bg_5.png"
W, H = 540, 364
JOBS = [("frost", "凌霜_底部承托面"), ("liuliu", "柳柳_底部承托面")]


def main():
    ref = Image.open(REF).convert("RGBA")
    assert ref.size == (W, H), "原件尺寸变了: %s" % (ref.size,)
    refA = np.array(ref)[:, :, 3]

    made = []
    for key, cn in JOBS:
        src = os.path.join(RAW, "%s_raw.png" % key)
        if not os.path.exists(src):
            print("  缺原图 %s" % src)
            continue
        im = Image.open(src).convert("RGB")
        # 生成图是 16:9，目标 1.48:1 —— 居中裁到目标比例再缩，避免横向压扁
        tw = int(round(im.height * W / H))
        if tw <= im.width:
            l = (im.width - tw) // 2
            im = im.crop((l, 0, l + tw, im.height))
        else:
            th = int(round(im.width * H / W))
            t = (im.height - th) // 2
            im = im.crop((0, t, im.width, t + th))
        im = im.resize((W, H), Image.LANCZOS)

        out = np.dstack([np.array(im), refA]).astype(np.uint8)   # ★ alpha 移植原件
        dst = os.path.join(BASE, "%s.png" % cn)
        Image.fromarray(out, "RGBA").save(dst)
        made.append((cn, dst))
        print("  出 %s  540x364 RGBA（alpha 移植 NewYear_bg_5）" % cn)

    print()
    print("=== 差分法验真 ===")
    for cn, p in made:
        im = Image.open(p).convert("RGBA")
        a = np.array(im)[:, :, 3]
        assert (a == refA).all(), "%s 的 alpha 与原件不一致" % cn

        def comp(bg):
            c = Image.new("RGBA", im.size, bg)
            c.alpha_composite(im)
            return np.array(c.convert("RGB")).astype(int)

        d = np.abs(comp((255, 255, 255, 255)) - comp((0, 0, 0, 255))).max(axis=2)
        op, fade = a > 250, (a > 0) & (a < 250)
        print("  %-14s alpha 与原件逐像素一致 ✅ | 不透明区差=%d %s | 渐隐区差=%s %s"
              % (cn, d[op].max(), "✅" if d[op].max() == 0 else "⚠️",
                 d[fade].max() if fade.any() else "-", "✅" if fade.any() and d[fade].max() > 0 else "⚠️"))

    # 对照图：原件 + 两张新件
    rows = [("现役 NewYear_bg_5（新年木桌）", REF)] + made
    canvas = Image.new("RGB", (W + 20, (H + 26) * len(rows) + 10), (40, 40, 50))
    dr = ImageDraw.Draw(canvas)
    y = 8
    for nm, p in rows:
        dr.text((8, y), nm, fill=(228, 231, 238))
        im = Image.open(p).convert("RGBA")
        canvas.paste(im, (10, y + 18), im)
        y += H + 26
    cp = os.path.join(BASE, "_三张对照.png")
    canvas.save(cp)
    print("\n  对照图: %s" % cp)
    return 0 if len(made) == 2 else 1


if __name__ == "__main__":
    sys.exit(main())
