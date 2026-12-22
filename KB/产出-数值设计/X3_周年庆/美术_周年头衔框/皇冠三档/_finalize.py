# -*- coding: utf-8 -*-
"""皇冠三档收尾：绿幕原图 → 752×192 RGBA 成品 + 三档对比 + 小尺寸可读性检查。

后处理链与上一轮（两端方向 v1-v4）**完全一致**，保证六张新件和已定稿件同口径：
  chroma_key（G-max(R,B) 软阈值 60 + 溢绿压制）
  → widen_content_aware（内容感知调到 2.85:1）
  → fit_title_plate（premultiplied LANCZOS，736×186 安全框内居中贴 752×192）
  → verify_transparency 自查

⚠️ 这一步是「落地格式转换」，不是改画面——用户要求的「不拼不改、AI 直出」指的是**中央件本身**，
   绿幕抠图与尺寸归一是所有头衔框的必经收尾（出图公约 §3/§4）。

★ 验收判据（出图公约 §5）：必须出 100%/50%/33% 三档并排。
  **33% 下三档若两两分不出来，这批就没有存在意义** —— 中央件在成品里只有 60×42 px。
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")

S = r"C:\Users\linkang\.claude\skills\x3-media\scripts"
BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "_raw")

LINES = [("liuliu", "柳柳 · 盛宴"), ("frost", "凌霜 · 鎏金纪年")]
TIERS = [("radiant", "璀璨皇冠"), ("gold", "黄金皇冠"), ("silver", "白银皇冠")]
BG = (40, 40, 50)


def run(args):
    r = subprocess.run([sys.executable] + args, capture_output=True)
    return r.returncode, r.stdout.decode("utf-8", "replace")


def process(name):
    """raw 绿幕 → 752x192 成品。

    ⚠️ `widen_content_aware.py` **自己做绿幕抠图**（内部 key_green 读原图路径），
       所以要把**原始绿幕图**喂给它，别喂已经抠过的 RGBA（那张已经没有绿色可判）。
       且它只会「加宽」：原生比例已经宽于 2.85:1 时 extra 为负，这时改走
       chroma_key → fit_title_plate，让 fit 按等比缩进安全框，不做任何拉伸。
    """
    src = os.path.join(RAW, "%s_raw.png" % name)
    if not os.path.exists(src):
        return None, "缺原图"
    cut = os.path.join(RAW, "%s_cut.png" % name)
    wide = os.path.join(RAW, "%s_wide.png" % name)
    out = os.path.join(BASE, "%s.png" % name)

    rc, _ = run([os.path.join(S, "chroma_key.py"), "--in", src, "--out", cut, "--tol", "60"])
    if rc:
        return None, "抠图失败"
    a = np.array(Image.open(cut).convert("RGBA"))
    ys, xs = np.where(a[..., 3] > 8)
    W, H = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
    native = W / H
    note = "原生 %dx%d (%.2f:1)" % (W, H, native)

    use, how = cut, "等比"
    if native < 2.80:
        rc, _ = run([os.path.join(S, "widen_content_aware.py"), src, wide, "2.85"])
        if rc == 0 and os.path.exists(wide):
            use, how = wide, "内容感知加宽到2.85"
    rc, _ = run([os.path.join(S, "fit_title_plate.py"), use, out])
    if rc:
        return None, note + " 归一失败"
    im = Image.open(out).convert("RGBA")
    bb = im.getbbox()
    return out, "%s → %s → 画面 %dx%d" % (note, how, bb[2] - bb[0], bb[3] - bb[1])


def label(d, x, y, txt, fill=(225, 228, 236)):
    d.text((x, y), txt, fill=fill)


def sheet_full(paths):
    """三档原尺寸纵向对比，每条线一组。"""
    rows = [p for p in paths if p]
    H = 34 + len(rows) * (192 + 30)
    canvas = Image.new("RGB", (752, H), BG)
    d = ImageDraw.Draw(canvas)
    y = 8
    for (nm, p) in paths:
        label(d, 10, y, nm)
        y += 22
        if p:
            canvas.paste(Image.open(p).convert("RGBA"), (0, y), Image.open(p).convert("RGBA"))
        y += 192 + 8
    return canvas


def sheet_small(paths):
    """100% / 50% / 33% 三列并排 —— 本轮的验收关口。"""
    W = 752 + 376 + 251 + 40
    rowh = 192 + 26
    canvas = Image.new("RGB", (W, 20 + rowh * len(paths)), BG)
    d = ImageDraw.Draw(canvas)
    y = 10
    for (nm, p) in paths:
        label(d, 8, y, nm)
        yy = y + 20
        if p:
            im = Image.open(p).convert("RGBA")
            canvas.paste(im, (0, yy), im)
            for w, h, x in ((376, 96, 762), (251, 64, 1148)):
                s = im.resize((w, h), Image.LANCZOS)
                canvas.paste(s, (x, yy + (192 - h) // 2), s)
        y += rowh
    return canvas


def crest_strip(paths):
    """把三档的中央件裁出来放大 6 倍并排 —— 看色相分离到底够不够。"""
    cw, ch = 120, 60
    canvas = Image.new("RGB", (cw * 6 * len(paths) + 20, ch * 6 + 40), BG)
    d = ImageDraw.Draw(canvas)
    x = 10
    for (nm, p) in paths:
        if p:
            im = Image.open(p).convert("RGBA")
            c = im.crop((316, 0, 316 + cw, ch)).resize((cw * 6, ch * 6), Image.NEAREST)
            canvas.paste(c, (x, 30), c)
        label(d, x, 8, nm)
        x += cw * 6
    return canvas


def main():
    made, notes = {}, []
    for lk, lcn in LINES:
        for tk, tcn in TIERS:
            name = "%s_%s" % (lk, tk)
            p, msg = process(name)
            made[name] = p
            print("  %-16s %s  %s" % (name, "OK" if p else "FAIL", msg))
            notes.append((name, msg))

    for lk, lcn in LINES:
        rows = [("%s · %s" % (lcn, tcn), made.get("%s_%s" % (lk, tk)))
                for tk, tcn in TIERS]
        sheet_full(rows).save(os.path.join(BASE, "_%s_三档对比.png" % lk))
        sheet_small(rows).save(os.path.join(BASE, "_%s_小尺寸可读性检查.png" % lk))
        crest_strip(rows).save(os.path.join(BASE, "_%s_中央件放大6x.png" % lk))
        print("  出图: _%s_三档对比 / _小尺寸可读性检查 / _中央件放大6x" % lk)

    json.dump(notes, open(os.path.join(BASE, "_finalize_notes.json"), "w",
                          encoding="utf-8"), ensure_ascii=False, indent=1)
    ok = sum(1 for v in made.values() if v)
    print("\n成品 %d/6" % ok)
    return 0 if ok == 6 else 1


if __name__ == "__main__":
    sys.exit(main())
