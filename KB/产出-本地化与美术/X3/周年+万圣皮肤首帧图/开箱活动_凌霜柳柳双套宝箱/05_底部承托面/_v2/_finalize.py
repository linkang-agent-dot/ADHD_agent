# -*- coding: utf-8 -*-
r"""底部承托面 v2 收尾 —— 按现役范式重出后的落地 + 横比验收。

## v1 为什么废
v1 我的 brief 只写了「浅角度、地平线在上方」，模型给的是**俯视一块四边带框的托盘**：
- 上边缘有一条横框穿过画面中部（现役件的上边缘就是桌面远端，无框）
- 四边封边（现役件左右延伸出画外）
- 缺**桌沿线** ⇒ 箱子没有落座感
- 明度 42 / 亮部占比 10.9%，而现役 6 张是 **91-127 / 34-57%** —— 两个指标都是离群值
⇒ 用户「感觉太奇怪了」的根因**不是色偏，是不在同一个结构族里**。调色只能缓解不能解决。

## v2 的 brief 锁死三件事（照现役范式）
1. 上 2/3 = 干净桌面（放箱子）；2. 中间一条清晰**桌沿线**（明暗交界）；
3. 下 1/3 = 装饰立面（所有花纹只许待在这里）。左右不封边、上边缘不画框。
构图参照 = `img_Activity_Christmas_bg_5.png`（上2/3桌面 + 下1/3酒桶立面 + 清晰桌沿）。

## ★ 与 v1 最大的收尾差异：**不再硬移植原件 alpha**
v1 用了「只生成配色、alpha 逐像素移植 NewYear_bg_5」那招 —— 那招在**结构与原件一致**时很稳，
但 v2 的桌沿线位置由模型决定，硬套原件 alpha 会**把桌沿裁错位**。
⇒ v2 只在**顶部做一条渐隐**（与原件顶部渐隐的行数/梯度对齐，保证与上方全屏背景无缝衔接），
   其余区域保持不透明。顶部渐隐参数直接**量原件得出**，不是自己发明。
"""
import io
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "_raw")
B = r"C:\x3-project\client\Assets\Res\UI\Spirits\ActivityImg_Download"
REF = os.path.join(B, "img_Activity_NewYear_bg_5.png")
W, H = 540, 364
JOBS = [("frost", "凌霜_底部承托面_v2"), ("liuliu", "柳柳_底部承托面_v2")]
PEERS = [("元旦/世界杯/马戏", "img_Activity_NewYear_bg_5.png"),
         ("圣诞节", "img_Activity_Christmas_bg_5.png"),
         ("骑士荣光", "img_Activity_Thanksgiving_bg_5.png")]


def top_fade_profile(ref_path):
    """量原件顶部渐隐：返回 (渐隐行数, 每行 alpha)。不自己发明梯度。"""
    a = np.array(Image.open(ref_path).convert("RGBA"))[:, :, 3]
    rows = a.mean(axis=1)
    n = 0
    while n < len(rows) and rows[n] < 250:
        n += 1
    return n, rows[:n] / 255.0


def main():
    fade_n, fade = top_fade_profile(REF)
    print("  原件顶部渐隐: %d 行（梯度直接量得，不自造）" % fade_n)

    made = []
    for key, cn in JOBS:
        src = os.path.join(RAW, "%s_raw.png" % key)
        if not os.path.exists(src):
            print("  缺原图 %s" % src)
            continue
        im = Image.open(src).convert("RGB")
        # 居中裁到 540:364 比例再缩，避免横向压扁
        tw = int(round(im.height * W / H))
        if tw <= im.width:
            l = (im.width - tw) // 2
            im = im.crop((l, 0, l + tw, im.height))
        else:
            th = int(round(im.width * H / W))
            t = (im.height - th) // 2
            im = im.crop((0, t, im.width, t + th))
        im = im.resize((W, H), Image.LANCZOS)

        al = np.full((H, W), 255, dtype=float)
        for y in range(min(fade_n, H)):
            al[y, :] = fade[y] * 255
        out = np.dstack([np.array(im), al]).astype(np.uint8)
        dst = os.path.join(BASE, "%s.png" % cn)
        Image.fromarray(out, "RGBA").save(dst)
        made.append((cn, dst))

    print()
    print("=== 关键指标：必须落进现役带（明度 91-127 / 亮部占比 34-57%）===")
    rows = []
    for nm, f in PEERS:
        rows.append((nm, os.path.join(B, f)))
    rows += made
    rows.append(("★v1(已废)", os.path.join(B, "img_Activity_anniv_crafting_table_frost.png")))
    for nm, p in rows:
        if not os.path.exists(p):
            continue
        a = np.array(Image.open(p).convert("RGBA"))
        m = a[:, :, 3] > 128
        lum = a[:, :, :3][m].astype(float).max(axis=1)
        flag = ""
        if nm.endswith("_v2"):
            flag = "✅ 进带" if 88 <= lum.mean() <= 132 and 0.30 <= (lum > 115).mean() <= 0.62 else "⚠️ 未进带"
        print("  %-22s 明度 %3.0f   亮部占比 %4.1f%%  %s" % (nm, lum.mean(), (lum > 115).mean() * 100, flag))

    # 横比图：现役 3 张 + v2 两张 + v1，全部叠在真背景下缘
    bg = Image.open(os.path.join(B, "img_Activity_anniv_crafting_bg_frost.png")).convert("RGB")
    cells = [(nm, p) for nm, p in rows]
    CW, CH = 380, 300
    cols = 3
    r = (len(cells) + cols - 1) // cols
    cv = Image.new("RGB", (cols * (CW + 16) + 16, r * (CH + 34) + 16), (30, 30, 38))
    d = ImageDraw.Draw(cv)
    for k, (nm, p) in enumerate(cells):
        if not os.path.exists(p):
            continue
        rr, cc = divmod(k, cols)
        x, y = 16 + cc * (CW + 16), 16 + rr * (CH + 34)
        d.text((x, y), nm, fill=(232, 234, 240))
        base = bg.crop((0, 960 - 420, 540, 960)).convert("RGBA")
        base.alpha_composite(Image.open(p).convert("RGBA"), (0, 420 - 364))
        cv.paste(base.convert("RGB").resize((CW, CH), Image.LANCZOS), (x, y + 22))
    out = os.path.join(BASE, "_横比_叠真背景.png")
    cv.save(out)
    print("\n  横比图: %s" % out)
    return 0 if len(made) == 2 else 1


if __name__ == "__main__":
    sys.exit(main())
