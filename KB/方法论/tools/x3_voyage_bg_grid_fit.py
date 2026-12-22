"""X3 大富翁(ActvVoyage)背景 × 棋盘格子 贴合度量与叠图。

为什么有这个工具：黑五大富翁背景 11-12 被用户指出「格子没对上背景」。背景是
540×960 拉伸铺满全屏的 BG(Root/BG, 无 PreserveAspect)，格子是 UIActvVoyage.prefab
里 Root/Animation/Middle/GridGroup/1..24 写死的坐标，岛屿图 Img_Island 184×224
以格子中心对齐。换背景时必须让背景里画的椭圆面盖住格子环，本工具量出两者的位置。

用法:
  python x3_voyage_bg_grid_fit.py measure <bg.png> [<bg.png> ...]
  python x3_voyage_bg_grid_fit.py overlay <bg.png> <island_dir> <prefix> <out.png>
     island_dir 里放 <prefix>_island_{start,lucky,treasure,diamond,mystery}.png
  python x3_voyage_bg_grid_fit.py islands <island.png> [...]

坐标换算（9:16 屏，Canvas 1080×1920，BG 拉伸到全屏 → 背景像素 = 画布 / 2）:
  bg_x = 270 + gx/2 ; bg_y = 480 - (60 + gy)/2   (GridGroup anchoredPosition y=60)
更高的屏(如 9:19.5)背景纵向被拉伸，格子在背景上纵向占比变小，所以按 9:16 能盖住
就都能盖住；横向不变。
坐标真源=prefab，换了 prefab 要重跑 parse（GRID 列表来自 origin/dev_festival 11-12）。
"""
import sys, os, json
from PIL import Image, ImageDraw, ImageFont
import numpy as np

GRID = [(-237, 347.7), (-117.4, 282.8), (-6.9, 216.9), (113, 282.3), (219.3, 355.6), (323.1, 274.6),
        (426.1, 193.9), (328.8, 110.5), (226.3, 32.8), (339, -34.5), (439.4, -109), (330.3, -187.2),
        (224.3, -256), (108.2, -321.8), (-10.3, -246.9), (-117, -324), (-228.6, -252.2), (-338.3, -182.9),
        (-438, -105.2), (-335, -32), (-228, 42), (-335, 110), (-439.4, 183), (-340.8, 266.4)]
GROUP_Y = 60
ISL_W, ISL_H = 184, 224  # Img_Island rect, canvas px, centered on cell


def to_bg(gx, gy):
    return 270 + gx / 2.0, 480 - (GROUP_Y + gy) / 2.0


def grid_boxes(scale_box=None):
    """每格岛屿图外接框(背景像素)。scale_box=(x0,y0,x1,y1) 岛屿图内主体框(图内像素)，None=整张184×224。"""
    out = []
    for gx, gy in GRID:
        cx, cy = to_bg(gx, gy)
        if scale_box is None:
            x0, y0, x1, y1 = 0, 0, ISL_W, ISL_H
        else:
            x0, y0, x1, y1 = scale_box
        out.append((cx + (x0 - ISL_W / 2) / 2, cy + (y0 - ISL_H / 2) / 2,
                    cx + (x1 - ISL_W / 2) / 2, cy + (y1 - ISL_H / 2) / 2))
    return out


def union(boxes):
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def island_bbox(path):
    a = np.array(Image.open(path).convert('RGBA'))[:, :, 3]
    ys, xs = np.where(a > 24)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def measure_oval(path):
    """从中心起洪泛找椭圆平面(颜色容差)，返回内面外接框；再沿中心十字向外找线(亮度峰)给出线外沿。"""
    im = np.array(Image.open(path).convert('RGB')).astype(int)
    h, w, _ = im.shape
    cy, cx = 480, 270
    ref = np.median(im[cy - 20:cy + 20, cx - 20:cx + 20].reshape(-1, 3), axis=0)
    diff = np.abs(im - ref).max(axis=2)
    mask = diff < 28
    # flood
    seen = np.zeros_like(mask)
    stack = [(cy, cx)]
    seen[cy, cx] = True
    while stack:
        y, x = stack.pop()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not seen[ny, nx] and mask[ny, nx]:
                seen[ny, nx] = True
                stack.append((ny, nx))
    ys, xs = np.where(seen)
    inner = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    # line outer edge along axes through inner-box centre
    lum = im.mean(axis=2)
    mx, my = (inner[0] + inner[2]) // 2, (inner[1] + inner[3]) // 2

    def scan(line, start, step):
        base = np.median(lum[my - 5:my + 5, mx - 5:mx + 5])
        i, last = start, None
        for k in range(40):
            j = start + step * k
            if j < 0 or j >= len(line): break
            if line[j] > base + 45: last = j
        return last
    row, col = lum[my, :], lum[:, mx]
    L = scan(row, inner[0], -1); R = scan(row, inner[2] - 1, 1)
    T = scan(col, inner[1], -1); B = scan(col, inner[3] - 1, 1)
    outer = (L, T, (R + 1) if R is not None else None, (B + 1) if B is not None else None)
    return dict(inner=inner, line_outer=outer, flat_std=float(lum[seen].std()))


def box_str(b):
    return 'x%d–%d y%d–%d  宽%d 高%d 中心(%.0f,%.0f)' % (b[0], b[2], b[1], b[3], b[2] - b[0], b[3] - b[1], (b[0] + b[2]) / 2, (b[1] + b[3]) / 2)


def overflow(boxes, oval_box):
    """按椭圆方程判每格外接框四角是否出椭圆(oval_box=椭圆内面外接框)。返回越界格号和最大越界像素(径向近似)。"""
    x0, y0, x1, y1 = oval_box
    a, b = (x1 - x0) / 2, (y1 - y0) / 2
    ox, oy = (x0 + x1) / 2, (y0 + y1) / 2
    bad = []
    for i, bx in enumerate(boxes, 1):
        worst = 0
        for px, py in ((bx[0], bx[1]), (bx[2], bx[1]), (bx[0], bx[3]), (bx[2], bx[3])):
            r = ((px - ox) / a) ** 2 + ((py - oy) / b) ** 2
            if r > 1:
                worst = max(worst, (r ** 0.5 - 1) * ((a + b) / 2))
        if worst > 0:
            bad.append((i, round(worst)))
    return bad


def overlay(bg, island_dir, prefix, out, oval=None, label=''):
    kinds = ['start'] + ['lucky', 'treasure', 'diamond', 'mystery'] * 6
    base = Image.open(bg).convert('RGBA')
    big = base.resize((1080, 1920), Image.LANCZOS)
    for i, (gx, gy) in enumerate(GRID):
        k = kinds[i % len(kinds)]
        p = os.path.join(island_dir, '%s_island_%s.png' % (prefix, k))
        if not os.path.exists(p): continue
        isl = Image.open(p).convert('RGBA')
        cx, cy = 540 + gx, 960 - GROUP_Y - gy
        big.alpha_composite(isl, (int(cx - ISL_W / 2), int(cy - ISL_H / 2)))
    d = ImageDraw.Draw(big)
    for i, (gx, gy) in enumerate(GRID, 1):
        cx, cy = 540 + gx, 960 - GROUP_Y - gy
        d.rectangle([cx - 92, cy - 112, cx + 92, cy + 112], outline=(0, 255, 255, 200), width=2)
        d.text((cx - 8, cy - 8), str(i), fill=(255, 255, 0, 255))
    if oval:
        d.ellipse([oval[0] * 2, oval[1] * 2, oval[2] * 2, oval[3] * 2], outline=(255, 0, 255, 255), width=4)
    u = union(grid_boxes())
    d.rectangle([u[0] * 2, u[1] * 2, u[2] * 2, u[3] * 2], outline=(0, 255, 0, 255), width=3)
    if label:
        d.rectangle([0, 0, 1080, 60], fill=(0, 0, 0, 200)); d.text((20, 20), label, fill=(255, 255, 255, 255))
    big.convert('RGB').save(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'measure':
        for p in sys.argv[2:]:
            print(os.path.basename(p), json.dumps(measure_oval(p)))
    elif cmd == 'islands':
        for p in sys.argv[2:]:
            print(os.path.basename(p), island_bbox(p))
    elif cmd == 'overlay':
        overlay(*sys.argv[2:6])
