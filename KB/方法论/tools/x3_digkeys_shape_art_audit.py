# -*- coding: utf-8 -*-
r"""X3 挖孔（ActvDigKeys）—— 宝物美术 vs Shape 占地格子一致性体检（全量、定量、可 0/1 判）

## 为什么要这个
宝物图是 350x350 正方画布，客户端把它渲染成
**边长 = max(fRows, fCols) x cellSize 的正方形、居中于 footprint 外接框、preserveAspect**
（client/Assets/Scripts/UI/DigKeys/UIDigKeys.Board.cs:937）。
所以异形件（格数 != 行x列）要求 **Shape 的缺角方位 == 美术轮廓的空白方位**，
否则游戏里一眼看出「图压到了不属于它的格 / 占了格却没画」。
这类错 **缩略图和普通比例审计都抱不到**，只能叠格子或实机才看得见（已被用户实机打回两次）。

## 口径坐标（别写成「拉伸填满外接框」）
错：把图 resize 到 (C*cell, R*cell) —— 图被拉变形，临界件会判反。
对：图 resize 到 (S*cell, S*cell)，S = max(R, C)，再按偏移
off_r = (R-S)/2、off_c = (C-S)/2 去量每个 footprint 格的 alpha 覆盖率。
（因此同一张图在 4x2 框里上下各被裁 1 格 —— 850233 横4 与 850236 竖4 共用一张图就是这么来的。）

## 判据
- 溢出 spill：不在 Shape 里的格覆盖率 > --spill（默认 0.12）=> 图压到了邻格
- 空洞 hole：在 Shape 里的格覆盖率 < --hole（默认 0.02）=> 占了格却没画
两者皆 0 才算过。exit 0 = 全过，exit 1 = 有不匹配，exit 2 = 报错。

## 发现不匹配先想「改 Shape」而不是「重出美术」
改 Shape 只是一列字符串；重出要 prompt 调教 + 反复验收（铁船锚历史上被打回 2 次）。
三条全满就改 Shape：
  1. 外接框 RxC 不变（关卡摆放可行性不变）
  2. 格数不变（铲子需求/ROI 不变，参 dig_budget_1000.py 的 SIZE = len(Shape.split(';'))）
  3. 改后 spill = hole = 0
`--try <ID>` 就是拿来穷举候选 Shape 的。

## 用法
    # 全量体检（--art 指美术目录，文件名形如 850232_铁船锚.png）
    python x3_digkeys_shape_art_audit.py --art <美术目录>

    # 拿分支上的表比，不动工作区
    python x3_digkeys_shape_art_audit.py --ref origin/dev_festival --art <美术目录>

    # 可视化：不匹配件叠在格子上存图（红框 = 不属于它的格）
    python x3_digkeys_shape_art_audit.py --art <目录> --png C:/temp/shape_audit.png

    # 穷举候选 Shape
    python x3_digkeys_shape_art_audit.py --art <目录> --try 850232

ASCII 图：`#`=有画 `.`=微量 空白=无画；`O`=在 Shape 里 `X`=不在。
"""
import argparse
import glob
import io
import itertools
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REL_TSV = "tsv/ActvDigKeys__ActvDigKeysTreasure.tsv"
DEF_REPO = os.environ.get("X3_GDCONFIG") or os.path.join("C:/", "x3", "gdconfig")
HDR_ROW = 6          # 表头在第 6 行：ID/Shape/DK/TxtName/MinLevel/备注/CollectionGroup
ALPHA_TH = 16        # alpha > 此值算「有画」
N = 48               # 每格量样边长（像素）
STEP = 3             # 量样步长


def parse_cells(shape):
    out = set()
    for part in shape.split(";"):
        part = part.strip()
        if part:
            r, c = part.split(",")
            out.add((int(r), int(c)))
    return out


def fmt_cells(cells):
    return ";".join("%d,%d" % rc for rc in sorted(cells))


def load_tsv(args):
    """返回 {ID: (Shape, TxtName)}。--ref 时走 git show，绝不碰工作区。"""
    if args.ref:
        cp = subprocess.run(["git", "show", "%s:%s" % (args.ref, REL_TSV)],
                            cwd=args.repo, capture_output=True)
        if cp.returncode:
            raise SystemExit("[ERROR] git show 失败: %s"
                             % cp.stderr.decode("utf-8", "replace")[:300])
        text = cp.stdout.decode("utf-8")
    else:
        text = io.open(args.tsv, encoding="utf-8").read()
    rows = {}
    for line in text.splitlines()[HDR_ROW:]:
        f = line.split("\t")
        if len(f) > 2 and f[0].strip().isdigit():
            rows[f[0].strip()] = (f[1].strip(), f[3].strip() if len(f) > 3 else "")
    if not rows:
        raise SystemExit("[ERROR] 一行没读到，确认表头行号（现设 %d）；"
                         "注意 origin/dev 上这表只有 16 行（搬运原始态），全量在 dev_festival" % HDR_ROW)
    return rows


def index_art(art_dir):
    """只收 [序号_]8502xx_<名>.png。

    尾巴只允许一段且不含下划线，所以
    _备选 / _raw / _alt1 / _despill / _nobg / _cutout / _v1废… 这类
    中间产物自然落选（不用维护黑名单）。
    例：01_850201_沉船宝箱.png ✓；01_850201_沉船宝箱_备选.png ✗
    """
    found = {}
    for path in glob.glob(os.path.join(art_dir, "*.png")):
        m = re.match(r"^(?:\d+_)?(\d{6})_[^_]+\.png$", os.path.basename(path))
        if m:
            found[m.group(1)] = path
    return found


def occupancy(path, R, C):
    """真渲染模型：图铺成 SxS 格的正方形（S=max(R,C)）、居中于 RxC 外接框。"""
    from PIL import Image
    S = max(R, C)
    alpha = Image.open(path).convert("RGBA").getchannel("A")
    alpha = alpha.point(lambda v: 255 if v > ALPHA_TH else 0)
    px = alpha.resize((S * N, S * N)).load()
    off_r = (R - S) / 2.0
    off_c = (C - S) / 2.0
    occ = {}
    for r in range(R):
        for c in range(C):
            x0 = int((c - off_c) * N)
            y0 = int((r - off_r) * N)
            hit = tot = 0
            for yy in range(y0, y0 + N, STEP):
                if not (0 <= yy < S * N):
                    continue
                for xx in range(x0, x0 + N, STEP):
                    if not (0 <= xx < S * N):
                        continue
                    tot += 1
                    hit += 1 if px[xx, yy] else 0
            occ[(r, c)] = (hit / tot) if tot else 0.0
    return occ


def judge(occ, cells, spill_th, hole_th):
    spill = [(k, occ[k]) for k in sorted(occ) if k not in cells and occ[k] > spill_th]
    hole = [(k, occ.get(k, 0.0)) for k in sorted(cells) if occ.get(k, 0.0) < hole_th]
    return spill, hole


def ascii_map(occ, cells, R, C, spill_th, hole_th, indent="      "):
    lines = []
    for r in range(R):
        row = ""
        for c in range(C):
            v = occ[(r, c)]
            glyph = "#" if v > spill_th else ("." if v > hole_th else " ")
            row += "[%s%s%3.0f]" % (glyph, "O" if (r, c) in cells else "X", v * 100)
        lines.append(indent + row)
    return "\n".join(lines)


def draw_png(items, out_png, cell=110):
    """把不匹配件叠在格子上导出对照图：蓝格=Shape 占的格，红框=不属于它的格。"""
    from PIL import Image, ImageDraw
    panels = []
    for tid, name, shape, path in items:
        cells = parse_cells(shape)
        R = max(r for r, _ in cells) + 1
        C = max(c for _, c in cells) + 1
        S = max(R, C)
        img = Image.new("RGBA", (C * cell, R * cell), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        for r in range(R):
            for c in range(C):
                fill = (60, 110, 150, 255) if (r, c) in cells else (42, 42, 46, 255)
                d.rectangle([c * cell, r * cell, (c + 1) * cell - 1, (r + 1) * cell - 1],
                            fill=fill, outline=(20, 20, 22, 255), width=2)
        art = Image.open(path).convert("RGBA").resize((S * cell, S * cell), Image.LANCZOS)
        ox = int((C - S) * cell / 2)
        oy = int((R - S) * cell / 2)
        art = art.crop((max(0, -ox), max(0, -oy), S * cell, S * cell))
        img.alpha_composite(art, (max(ox, 0), max(oy, 0)))
        for r in range(R):
            for c in range(C):
                if (r, c) not in cells:
                    d.rectangle([c * cell + 3, r * cell + 3,
                                 (c + 1) * cell - 4, (r + 1) * cell - 4],
                                outline=(230, 60, 60, 255), width=4)
        panels.append(img)
    if not panels:
        return
    pad = 30
    W = sum(p.width for p in panels) + pad * (len(panels) + 1)
    H = max(p.height for p in panels) + pad * 2
    out = Image.new("RGBA", (W, H), (24, 24, 28, 255))
    x = pad
    for p in panels:
        out.alpha_composite(p, (x, pad))
        x += p.width + pad
    dirname = os.path.dirname(os.path.abspath(out_png))
    if dirname:
        os.makedirs(dirname, exist_ok=True)
    out.save(out_png)
    print("[PNG] %s  (%dx%d)" % (out_png, out.width, out.height))


def enumerate_shapes(path, R, C, ncells, spill_th, hole_th, limit=12):
    """穷举「外接框不变 + 格数不变」的全匹配候选（数值侧零影响的改法）。"""
    occ = occupancy(path, R, C)
    allc = [(r, c) for r in range(R) for c in range(C)]
    hits = []
    for combo in itertools.combinations(allc, ncells):
        cells = set(combo)
        if max(r for r, _ in cells) + 1 != R or max(c for _, c in cells) + 1 != C:
            continue
        if min(r for r, _ in cells) or min(c for _, c in cells):
            continue          # Shape 要归一化：最小行/列都从 0 起
        spill, hole = judge(occ, cells, spill_th, hole_th)
        if not spill and not hole:
            hits.append(cells)
        if len(hits) >= limit:
            break
    return occ, hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tsv", help="ActvDigKeysTreasure.tsv 路径（默认 <repo>/ 下那份）")
    ap.add_argument("--repo", default=DEF_REPO, help="配置仓路径（可用环境变量 X3_GDCONFIG）")
    ap.add_argument("--ref", help="从这个 git ref 读表（如 origin/dev_festival），不动工作区")
    ap.add_argument("--art", required=True, help="美术目录（含 8502xx_*.png）")
    ap.add_argument("--spill", type=float, default=0.12, help="溢出阈值，默认 0.12")
    ap.add_argument("--hole", type=float, default=0.02, help="空洞阈值，默认 0.02")
    ap.add_argument("--png", help="把不匹配件叠图存到这个路径")
    ap.add_argument("--only", help="只查这几个 ID（逗号分隔）")
    ap.add_argument("--try", dest="try_id", help="给这个 ID 穷举全匹配的候选 Shape")
    ap.add_argument("--verbose", action="store_true", help="每件都打 ASCII 图")
    args = ap.parse_args()

    if not args.tsv and not args.ref:
        args.tsv = os.path.join(args.repo, *REL_TSV.split("/"))

    rows = load_tsv(args)
    art = index_art(args.art)
    if not art:
        raise SystemExit("[ERROR] %s 里没找到 8502xx_*.png" % args.art)

    if args.try_id:
        tid = args.try_id
        if tid not in rows or tid not in art:
            raise SystemExit("[ERROR] %s 不在表里或没对应美术" % tid)
        shape, _ = rows[tid]
        cells = parse_cells(shape)
        R = max(r for r, _ in cells) + 1
        C = max(c for _, c in cells) + 1
        occ, hits = enumerate_shapes(art[tid], R, C, len(cells), args.spill, args.hole)
        print("== %s %s  外接框 %dx%d  格数 %d  现行 Shape=%s"
              % (tid, os.path.basename(art[tid]), R, C, len(cells), shape))
        print(ascii_map(occ, cells, R, C, args.spill, args.hole))
        print("   全匹配候选（外接框+格数不变，数值侧零影响）：")
        if not hits:
            print("     无 => 这件真得重出美术")
        for cs in hits:
            print("     %s%s" % (fmt_cells(cs), "   <- 当前" if cs == cells else ""))
        return 0

    only = set(x.strip() for x in args.only.split(",")) if args.only else None
    bad = []
    checked = 0
    for tid in sorted(rows):
        if only and tid not in only:
            continue
        if tid not in art:
            continue
        shape, txt = rows[tid]
        cells = parse_cells(shape)
        R = max(r for r, _ in cells) + 1
        C = max(c for _, c in cells) + 1
        occ = occupancy(art[tid], R, C)
        spill, hole = judge(occ, cells, args.spill, args.hole)
        checked += 1
        if spill or hole:
            bad.append((tid, txt, shape, art[tid]))
            print("\n[X] %s %s  Shape=%s  外接框 %dx%d/%d格%s"
                  % (tid, os.path.basename(art[tid]), shape, R, C, len(cells),
                     "（异形件）" if len(cells) != R * C else ""))
            if spill:
                print("   溢出空格（图压到不属于它的格）: %s"
                      % ", ".join("r%dc%d=%.0f%%" % (k[0], k[1], v * 100) for k, v in spill))
            if hole:
                print("   占格却空（占了格但没画）: %s"
                      % ", ".join("r%dc%d=%.0f%%" % (k[0], k[1], v * 100) for k, v in hole))
            print(ascii_map(occ, cells, R, C, args.spill, args.hole))
            print("   -> 先试改 Shape（更便宜）: python %s --art <目录> --try %s"
                  % (os.path.basename(__file__), tid))
        elif args.verbose:
            print("[OK] %s %s  Shape=%s" % (tid, os.path.basename(art[tid]), shape))

    print("\n" + "=" * 70)
    print("体检 %d 件（表 %d 行 交 美术 %d 张），不匹配 %d 件"
          % (checked, len(rows), len(art), len(bad)))
    if bad and args.png:
        draw_png(bad, args.png)
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception as exc:
        print("[ERROR] %s" % exc, file=sys.stderr)
        raise SystemExit(2)
