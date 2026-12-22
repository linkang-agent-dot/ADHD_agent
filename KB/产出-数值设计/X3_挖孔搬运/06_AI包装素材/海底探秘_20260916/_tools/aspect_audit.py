# -*- coding: utf-8 -*-
"""宝物图宽高比体检：圈出「会在棋盘上超框」的件。

为什么需要（三次验收漏洞的第三次）：
1. 第一轮只卡「长边方向」——极扁/极瘦有没有画成正常比例
2. 第二轮补「异形缺角方位」——铁船锚画成左右对称（shape_overlay.py）
3. **本工具补第三条：短边溢出** —— 长边方向对，但物件太胖，
   代码按 footprint 长边缩放后**短边横向溢出压到邻格**。
   用户实机发现 `850212 黄铜潜水盔`：bbox 249x350（比 0.71），格子要 1宽x2高（比 0.5），
   左右各溢出约 20%。

原理：客户端 `FitIconToFootprint` 把图按**包围盒长边**缩成正方形铺进格子
（正方形边长 = footprint 长边）。所以：
  图**比格子更"方"**（长宽比更接近 1）→ 长边贴合后**短边撑出格子** = 超框（必修）
  图**比格子更"扁/瘦"**（长宽比更极端）→ 长边贴合后**短边留白** = 显小（一般无害）

☠ 判据不是「图比 vs 格比」谁大谁小——那会把极扁件（如 1x4 铁链，图比 14.7 vs 格比 4.0）
误报成超框，实际它只是纵向留白。正确判据是**比较"方度"**：
  squareness = max(ratio,1/ratio)   # 越接近 1 越方
  图的 squareness < 格子的 squareness  ⇒ 图更方 ⇒ 短边撑出 ⇒ 超框
量化：`overflow = cell_squareness / img_squareness`，> 1.15 判超框。
例：潜水盔 图比0.71(方度1.41) vs 格子1x2(方度2.0) → 2.0/1.41 = 1.42 ⇒ 短边撑出 42%，实机验证吻合。

用法：
    python aspect_audit.py                 # 查交付目录
    python aspect_audit.py --dir <目录>
    python aspect_audit.py --strict         # 偏瘦也当问题列出
"""
import argparse
import glob
import io
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TSV = r"C:\X3\gdconfig-digocean\tsv\ActvDigKeys__ActvDigKeysTreasure.tsv"
DEFAULT_DIR = (r"C:\ADHD_agent\KB\产出-数值设计\X3_挖孔搬运\06_AI包装素材"
               r"\海底探秘_20260916\_FINAL_可落库_全量")

OVER = 1.15   # cell_squareness / img_squareness 超过此值 = 图比格子更方 = 短边撑出
UNDER = 0.60  # 低于此值 = 图比格子极端得多 = 短边大量留白（显小）


def squareness(ratio):
    """方度：越接近 1 越方（正方形=1.0，1x4 长条=4.0）"""
    return max(ratio, 1.0 / ratio)


def load_shapes():
    """宝物ID -> (行数, 列数, 格数)"""
    out = {}
    for line in io.open(TSV, encoding="utf-8"):
        c = line.rstrip("\r\n").split("\t")
        if not c or not c[0].startswith("8502") or len(c) < 2:
            continue
        try:
            cells = [tuple(map(int, x.split(","))) for x in c[1].split(";")]
        except Exception:
            continue
        R = max(r for r, _ in cells) + 1
        C = max(cc for _, cc in cells) + 1
        out[c[0]] = (R, C, len(cells))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=DEFAULT_DIR)
    ap.add_argument("--strict", action="store_true", help="偏瘦也列为问题")
    a = ap.parse_args()

    from PIL import Image
    shapes = load_shapes()
    rows, bad, thin = [], [], []

    for f in sorted(glob.glob(os.path.join(a.dir, "*.png"))):
        base = os.path.basename(f)
        if "备选" in base or base.startswith("_") or base.startswith("BG_"):
            continue
        m = re.search(r"(8502\d\d)", base)
        if not m or m.group(1) not in shapes:
            continue
        tid = m.group(1)
        R, C, n = shapes[tid]
        im = Image.open(f).convert("RGBA")
        bb = im.getbbox()
        if not bb:
            continue
        w, h = bb[2] - bb[0], bb[3] - bb[1]
        r_img = w / float(h)
        r_cell = C / float(R)
        # 图比格子更"方" ⇒ 长边贴合后短边撑出格子 ⇒ 超框
        dev = squareness(r_cell) / squareness(r_img)
        rows.append((tid, base, w, h, r_img, r_cell, dev, "%dx%d" % (R, C)))
        if dev > OVER:
            bad.append(rows[-1])
        elif dev < UNDER:
            thin.append(rows[-1])

    print("共检查 %d 件\n" % len(rows))
    print("%-8s %-9s %-11s %-7s %-7s %s" % ("ID", "格子(行x列)", "bbox", "图比", "格比", "偏差"))
    for tid, base, w, h, ri, rc, dev, shp in rows:
        flag = ""
        if dev > OVER:
            flag = "  <<< 会超框"
        elif dev < UNDER:
            flag = "  (偏瘦)"
        print("%-8s %-9s %4dx%-4d  %5.2f   %5.2f   x%.2f%s" % (tid, shp, w, h, ri, rc, dev, flag))

    print("\n" + "=" * 58)
    if bad:
        print("❌ 会横向超框（必修）%d 件：" % len(bad))
        for tid, base, w, h, ri, rc, dev, shp in bad:
            print("   %s  %s  图比%.2f vs 格比%.2f  短边撑出约 %.0f%%" % (tid, shp, ri, rc, (dev - 1) * 100))
    else:
        print("✅ 无超框件")
    if a.strict and thin:
        print("⚠️ 偏瘦（格内显小，通常可接受）%d 件：" % len(thin))
        for tid, base, w, h, ri, rc, dev, shp in thin:
            print("   %s  %s  图比%.2f vs 格比%.2f" % (tid, shp, ri, rc))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
