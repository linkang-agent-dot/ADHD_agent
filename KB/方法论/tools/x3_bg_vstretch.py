# -*- coding: utf-8 -*-
r"""边框式背景「三刀切」纵向扩画布 —— 把 540×500 的边框图变成 540×960，装饰零形变。

## 解决什么问题
节日换皮时常出现「背景图尺寸和克隆源不一致」：例如周年 `anniv_schedule_bg` 出成了
**540×500**，而每日礼包模块（ActvType=29）的现役件是 **540×960**。
客户端会把它**纵向拉到近 2 倍** ⇒ 星芒、罗盘、帷幔全糊（用户实机一眼看出「压缩有问题」）。

## 为什么不重出、也不整体拉伸
这类图是**边框式**：四周装饰、中间一大片纯色平场（要压前景卡片，本来就该空）。
- 整体拉伸 ⇒ 上下装饰跟着变形，最难看
- 重出 ⇒ 已过审的构图/配色白扔，还要再来一轮验收
⇒ **三刀切**（3-slice，UI 九宫格的纵向版）：
  上装饰带、下装饰带 **保持原像素高度**，只把中间平坦带纵向拉开补足差值。
  两侧的竖丝带/立柱是**竖向元素**，纵向拉伸不失真 —— 这是这招成立的前提。

## 平坦带怎么找（不靠手填）
逐行取**中间 60% 宽**（避开两侧竖装饰）的亮度行内标准差，
低于 `percentile(25)*1.6` 记为"平"，取**最长连续平坦段**作为可拉伸中段。
中段太短（<画布高 20%）会拒绝，那种图不适合这招，应该重出。

## 用法
    python x3_bg_vstretch.py --in <src.png> --out <dst.png> --height 960
    python x3_bg_vstretch.py --in a.png --out b.png --height 960 --report cmp.png
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")


def find_flat(a, w):
    """返回 (top, bot)：可纵向拉伸的中段区间。"""
    mid = a[:, int(w * 0.2):int(w * 0.8), :3].max(axis=2)
    rowstd = mid.std(axis=1)
    thr = np.percentile(rowstd, 25) * 1.6
    flat = rowstd <= thr
    best = (0, 0)
    cur = None
    for y in range(len(flat)):
        if flat[y]:
            if cur is None:
                cur = y
        else:
            if cur is not None and y - cur > best[1] - best[0]:
                best = (cur, y)
            cur = None
    if cur is not None and len(flat) - cur > best[1] - best[0]:
        best = (cur, len(flat))
    return best, thr


def vstretch(src, target_h):
    im = Image.open(src)
    mode = "RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB"
    im = im.convert(mode)
    w, h = im.size
    a = np.array(im)
    if a.ndim == 2:
        a = a[:, :, None]
    (t, b), thr = find_flat(a, w)
    band = b - t
    assert band >= h * 0.20, "平坦中段只有 %dpx（%.0f%%），太短，这张图不适合三刀切，应重出" % (band, band / h * 100)
    assert target_h > h, "目标高 %d 不大于原高 %d，无需扩" % (target_h, h)

    top = im.crop((0, 0, w, t))
    mid = im.crop((0, t, w, b))
    bot = im.crop((0, b, w, h))
    new_mid_h = target_h - top.height - bot.height
    assert new_mid_h > 0, "上下装饰带合计 %dpx 已超目标高 %d" % (top.height + bot.height, target_h)
    mid = mid.resize((w, new_mid_h), Image.LANCZOS)

    out = Image.new(mode, (w, target_h))
    out.paste(top, (0, 0))
    out.paste(mid, (0, top.height))
    out.paste(bot, (0, top.height + mid.height))
    return out, dict(orig=(w, h), top=top.height, bot=bot.height,
                     mid_from=band, mid_to=new_mid_h, thr=thr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--out", dest="dst", required=True)
    ap.add_argument("--height", type=int, required=True)
    ap.add_argument("--report")
    a = ap.parse_args()

    out, m = vstretch(a.src, a.height)
    out.save(a.dst)
    print("  %s" % os.path.basename(a.src))
    print("     原 %dx%d → 新 %dx%d" % (m["orig"][0], m["orig"][1], out.width, out.height))
    print("     上装饰带 %dpx（原样）｜ 中段 %d→%dpx（拉 %.2f×）｜ 下装饰带 %dpx（原样）"
          % (m["top"], m["mid_from"], m["mid_to"], m["mid_to"] / m["mid_from"], m["bot"]))
    print("     ⇒ 装饰零形变，仅平场被拉开")

    if a.report:
        naive = Image.open(a.src).convert(out.mode).resize((out.width, out.height), Image.LANCZOS)
        CH = 520
        ths = []
        for nm, im in (("原件 %dx%d" % m["orig"], Image.open(a.src).convert(out.mode)),
                       ("❌整体拉伸(现状)", naive),
                       ("✅三刀切", out)):
            bw = int(im.width * CH / im.height)
            c = Image.new("RGB", (bw, CH), (60, 60, 72))
            r = im.resize((bw, CH), Image.LANCZOS)
            c.paste(r.convert("RGB"), (0, 0), r if r.mode == "RGBA" else None)
            ths.append((nm, c))
        cv = Image.new("RGB", (sum(t.width + 10 for _, t in ths) + 10, CH + 28), (28, 28, 36))
        d = ImageDraw.Draw(cv)
        x = 10
        for nm, t in ths:
            d.text((x, 4), nm, fill=(235, 235, 245))
            cv.paste(t, (x, 22))
            x += t.width + 10
        cv.save(a.report)
        print("     对照图: %s" % a.report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
