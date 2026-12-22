# -*- coding: utf-8 -*-
r"""两张活动背景收尾：按比例居中裁 → 缩到目标尺寸 → 横比验收。

## 规格（量现役克隆源所得）
| 件 | 目标 | 现役参考 |
|---|---|---|
| `anniv_exchange_bg` | 540×500 | `img_Activity_circus_exchange_bg` |
| `anniv_checkin_bg` | 1028×568 | `img_Activity_circus_checkin_bg` |

背景类**全不透明**、铺满画布，所以不抠绿幕，只做「按目标比例居中裁 → LANCZOS 缩」。
直接 resize 会横向压扁（生成图是 16:9，目标 540:500 近方），必须先裁比例。

## 验收
① 尺寸精确；② alpha 全 255；③ 明度落进现役带；
④ **中间带要够干净** —— 这两张上面都要压卡片/日期格，中央区对比度过高会吃掉前景。
   量「中央 60% 区域的亮度标准差」并与现役对照，明显更高就说明中间太花。
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "_raw")
D = r"C:\x3-project\client\Assets\Res\UI\Spirits\ActivityImg_Download"

JOBS = {
    "exchange_bg": ("img_Activity_anniv_exchange_bg", (540, 500), "img_Activity_circus_exchange_bg"),
    "checkin_bg":  ("img_Activity_anniv_checkin_bg", (1028, 568), "img_Activity_circus_checkin_bg"),
}


def fit(src, canvas):
    im = Image.open(src).convert("RGB")
    tw = int(round(im.height * canvas[0] / canvas[1]))
    if tw <= im.width:                                  # 居中裁到目标比例，避免压扁
        l = (im.width - tw) // 2
        im = im.crop((l, 0, l + tw, im.height))
    else:
        th = int(round(im.width * canvas[1] / canvas[0]))
        t = (im.height - th) // 2
        im = im.crop((0, t, im.width, t + th))
    return im.resize(canvas, Image.LANCZOS).convert("RGBA")


def stats(p):
    a = np.array(Image.open(p).convert("RGBA"))
    m = a[:, :, 3] > 128
    lum = a[:, :, :3][m].astype(float).max(axis=1)
    g = np.array(Image.open(p).convert("L"), dtype=float)
    h, w = g.shape
    mid = g[int(h * .2):int(h * .8), int(w * .2):int(w * .8)]   # 中央 60%
    return (lum.mean() if len(lum) else 0), float(mid.std())


def main():
    only = set(sys.argv[1:]) or None
    made = []
    print("=== 生成 ===")
    for name, (dk, canvas, ref) in JOBS.items():
        if only and name not in only:
            continue
        src = os.path.join(RAW, "%s_raw.png" % name)
        if not os.path.exists(src):
            print("  %-14s 🔴 缺原图" % name)
            continue
        im = fit(src, canvas)
        dst = os.path.join(BASE, dk + ".png")
        im.save(dst)
        a = np.array(im)
        assert im.size == canvas, "%s 尺寸 %s != %s" % (name, im.size, canvas)
        opaque = a[:, :, 3].min() == 255
        print("  %-14s %-40s %4dx%-4d 全不透明=%s %s"
              % (name, dk[:40], canvas[0], canvas[1], opaque, "✅" if opaque else "⚠️"))
        made.append((name, dk, dst, ref))

    print()
    print("=== 横比现役克隆源（明度 / 中央区花不花）===")
    for name, dk, dst, ref in made:
        rp = os.path.join(D, ref + ".png")
        nl, ns = stats(dst)
        if os.path.exists(rp):
            rl, rs = stats(rp)
            flag = "✅" if ns <= rs * 1.35 else "⚠️ 中央偏花，前景卡片可能吃不住"
            print("  %-14s 新件 明度%3.0f 中央σ%5.1f  ｜ 现役 明度%3.0f 中央σ%5.1f   %s"
                  % (name, nl, ns, rl, rs, flag))
        else:
            print("  %-14s 新件 明度%3.0f 中央σ%5.1f  ｜ 现役件缺" % (name, nl, ns))

    # 对照图：现役 vs 新件
    if made:
        cells = []
        for name, dk, dst, ref in made:
            rp = os.path.join(D, ref + ".png")
            if os.path.exists(rp):
                cells.append(("现役 " + ref.replace("img_Activity_", ""), rp))
            cells.append(("★新 " + dk.replace("img_Activity_", ""), dst))
        CW = 300
        ths = []
        for nm, p in cells:
            im = Image.open(p).convert("RGB")
            ths.append((nm, im.resize((CW, int(im.height * CW / im.width)), Image.LANCZOS)))
        mh = max(t.height for _, t in ths)
        cv = Image.new("RGB", (len(ths) * (CW + 10) + 10, mh + 30), (28, 28, 36))
        d = ImageDraw.Draw(cv)
        x = 10
        for nm, t in ths:
            d.text((x, 4), nm[:38], fill=(235, 235, 245))
            cv.paste(t, (x, 22))
            x += CW + 10
        out = os.path.join(BASE, "_横比.png")
        cv.save(out)
        print("\n  横比图: %s" % out)
    return 0 if made else 1


if __name__ == "__main__":
    sys.exit(main())
