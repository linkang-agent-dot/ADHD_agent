"""X3 大富翁背景「重画棋盘面」：在现有背景上按格子真实占位画一块暗平面 + 细金线，保证包住格子环。

为什么：11-12 用户反馈黑五 P1 背景「格子没对上背景」。格子环（24 格，岛屿 184×224）比 AI 出图的椭圆宽，
压出去的一圈落在亮、花的场景上。这里不重新生成整张图，而是用代码按格子像素占位精确画盘面，场景原样保留。

用法:
  python x3_voyage_bg_refit.py <bg.png> <island_dir> <prefix> <out_dir> <tag>
     会出 <tag>_A_椭圆出血.png / <tag>_B_方椭圆.png（540×960 RGB）+ 各自叠格子图 + 指标 json
指标判据（来自万圣 nightrose 对标）：盘面亮度 ≤35、纹理 ≤20、边线亮度 p95 ≤130、岛屿越界 0。
"""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_voyage_bg_grid_fit as G

SS = 4  # supersample


def island_union_mask(island_dir, prefix):
    """所有格子 × 全部 5 种岛屿件 alpha 并集（背景 540×960 像素）——保守：任一格可能放任一件。"""
    m = np.zeros((960 * SS, 540 * SS), bool)
    kinds = ['start', 'lucky', 'treasure', 'diamond', 'mystery']
    alphas = []
    for k in kinds:
        a = np.array(Image.open(os.path.join(island_dir, f'{prefix}_island_{k}.png')).convert('RGBA'))[:, :, 3] > 24
        alphas.append(a)
    A = np.logical_or.reduce(alphas)  # 224×184
    Aim = Image.fromarray((A * 255).astype(np.uint8)).resize((184 * SS // 2, 224 * SS // 2), Image.NEAREST)
    A2 = np.array(Aim) > 0
    h, w = A2.shape
    for gx, gy in G.GRID:
        cx, cy = G.to_bg(gx, gy)
        x0, y0 = int(round((cx - 46) * SS)), int(round((cy - 56) * SS))
        ys, xs = slice(max(y0, 0), min(y0 + h, m.shape[0])), slice(max(x0, 0), min(x0 + w, m.shape[1]))
        m[ys, xs] |= A2[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]
    return m


def shape_field(kind, cx, cy, a, b, n=2.0):
    yy, xx = np.mgrid[0:960 * SS, 0:540 * SS]
    X = (xx / SS - cx) / a
    Y = (yy / SS - cy) / b
    return np.abs(X) ** n + np.abs(Y) ** n  # <=1 inside


def fit_a(mask, cx, cy, b, n, margin):
    ys, xs = np.where(mask)
    X, Y = xs / SS - cx, ys / SS - cy
    lo, hi = 50.0, 2000.0
    for _ in range(40):
        a = (lo + hi) / 2
        ok = np.all((np.abs(X) / (a - margin)) ** n + (np.abs(Y) / (b - margin)) ** n <= 1)
        hi, lo = (a, lo) if ok else (hi, a)
    return hi


def render(bg_path, shape_kw, out_png, panel_rgb=None, line_rgb=(176, 140, 72)):
    base = np.array(Image.open(bg_path).convert('RGB')).astype(np.float32)
    big = np.array(Image.fromarray(base.astype(np.uint8)).resize((540 * SS, 960 * SS), Image.LANCZOS)).astype(np.float32)
    F = shape_field(**shape_kw)
    # 盘面颜色：取原椭圆中心的平面色
    if panel_rgb is None:
        panel_rgb = np.median(base[460:500, 250:290].reshape(-1, 3), axis=0)
    rng = np.random.default_rng(7)
    noise = rng.normal(0, 1, (960, 540)).astype(np.float32)
    noise = np.array(Image.fromarray(((noise * 40) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) - 128
    noise = np.array(Image.fromarray((noise + 128).astype(np.uint8)).resize((540 * SS, 960 * SS), Image.BICUBIC), np.float32) - 128
    r = np.sqrt(F)
    vign = 1.0 - 0.18 * np.clip(r, 0, 1) ** 3  # 中心略亮、边缘略暗
    panel = np.array(panel_rgb, np.float32)[None, None, :] * vign[..., None] + noise[..., None] * 0.22
    # 盘面外一圈向外暗化（30px 内从 0.35 渐回 1），压掉紧贴边线的亮场景
    px = 1.0 / SS
    a_eff = shape_kw['a']
    d = (r - 1.0) * a_eff  # 近似外距(px)
    inside = np.clip((1.0 - r) * a_eff / (1.2 * px * SS), 0, 1)  # 抗锯齿边
    inside = np.clip((-d) / 0.6 + 0.5, 0, 1)
    dark = np.where(d > 0, 0.35 + 0.65 * np.clip(d / 30.0, 0, 1) ** 0.8, 1.0)
    out = big * dark[..., None]
    out = out * (1 - inside[..., None]) + panel * inside[..., None]
    # 细金双线：主线在 d=+2.5（宽 2.2px），内细线在 d=-4（宽 0.9px）
    def band(center, width, alpha):
        t = np.clip(1 - np.abs(d - center) / (width / 2), 0, 1) * alpha
        return t[..., None]
    gold = np.array(line_rgb, np.float32)[None, None, :]
    for c, w_, al in ((2.5, 2.2, 1.0), (-4.0, 0.9, 0.7)):
        t = band(c, w_, al)
        out = out * (1 - t) + gold * t
    img = Image.fromarray(out.clip(0, 255).astype(np.uint8)).resize((540, 960), Image.LANCZOS)
    # 上下中点小四芒星
    dr = ImageDraw.Draw(img)
    cx, cy, b = shape_kw['cx'], shape_kw['cy'], shape_kw['b']
    for sy in (cy - b - 2.5, cy + b + 2.5):
        if 0 < sy < 960:
            s = 7
            dr.polygon([(cx, sy - s), (cx + 2, sy - 2), (cx + s, sy), (cx + 2, sy + 2), (cx, sy + s), (cx - 2, sy + 2), (cx - s, sy), (cx - 2, sy - 2)], fill=tuple(int(v) for v in line_rgb))
    img.save(out_png)
    return img


def metrics(img_path, shape_kw, mask):
    L = np.array(Image.open(img_path).convert('L'), np.float32)
    F = shape_field(**shape_kw)
    Fs = F[::SS, ::SS]
    inside = Fs <= 0.97
    import cv2
    mu = cv2.blur(L, (7, 7)); sd = np.sqrt(np.maximum(cv2.blur(L * L, (7, 7)) - mu * mu, 0))
    ring = (Fs > 0.98) & (Fs < 1.06)
    ys, xs = np.where(mask)
    out = float((F[ys, xs] > 1).mean() * 100)
    return dict(盘面亮度=round(float(L[inside].mean()), 1), 盘面纹理=round(float(sd[inside & (Fs < 0.9)].mean()), 1),
                边线亮度p95=round(float(np.percentile(L[ring], 95)), 1), 岛屿像素越界pct=round(out, 3))


if __name__ == '__main__':
    bg, idir, pre, od, tag = sys.argv[1:6]
    os.makedirs(od, exist_ok=True)
    mask = island_union_mask(idir, pre)
    # 新盘面还必须盖住原椭圆（含边线），否则旧银线会从新盘面下方露出来
    lo = G.measure_oval(bg)['line_outer']
    ox0, oy0, ox1, oy1 = [v + d for v, d in zip(lo, (-3, -3, 3, 3))]
    yy, xx = np.mgrid[0:960 * SS, 0:540 * SS]
    old = (((xx / SS - (ox0 + ox1) / 2) / ((ox1 - ox0) / 2)) ** 2 + ((yy / SS - (oy0 + oy1) / 2) / ((oy1 - oy0) / 2)) ** 2) <= 1
    cover = mask | old
    ys, xs = np.where(cover)
    top, bot = ys.min() / SS, ys.max() / SS
    # 可选：VOYAGE_TOP=185 把盘面上沿提高（旧椭圆偏低时，否则半宽会被撑得很大、两侧变直边，11-12 星璃）
    if os.environ.get("VOYAGE_TOP"): top = min(top, float(os.environ["VOYAGE_TOP"]))
    cy = (top + bot) / 2
    cx = 270.0
    res = {}
    for name, n in (('A_椭圆出血', 2.0), ('B_方椭圆', 3.6)):
        b = (bot - top) / 2 + 10
        a = fit_a(cover, cx, cy, b, n, margin=8)
        kw = dict(kind=name, cx=cx, cy=cy, a=a, b=b, n=n)
        p = os.path.join(od, f'{tag}_{name}.png')
        render(bg, kw, p)
        m = metrics(p, kw, mask)
        m.update(cx=cx, cy=round(cy, 1), a=round(a, 1), b=b, n=n, 盘面外接=f'x{cx - a:.0f}–{cx + a:.0f} y{cy - b:.0f}–{cy + b:.0f}')
        res[name] = m
        G.overlay(p, idir, pre, os.path.join(od, f'{tag}_{name}_叠格子.png'))
    json.dump(res, open(os.path.join(od, f'{tag}_指标.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))
