"""机台纵向重排（不压缩人物）：顶块原样 → 管子及以下整块上移遮住半身像胸口 → 底部缺的行在最平坦的行里复制补齐。
再：孔横向刚性对齐按钮位（只拉伸孔间素管）+ 每个圈等比放大到按钮外露一圈。"""
import numpy as np
from PIL import Image


def shift_block(a, src_tube_top, dst_tube_top, src_cut_bottom, dst_total_h, plain_band):
    """a: HxWx4。返回新图：[0,dst_tube_top) 取原图同行；原图 [src_tube_top, src_cut_bottom) 贴到 dst_tube_top 起；
    剩余原图 [src_cut_bottom, H) 接在后面，缺的行数在 plain_band(原图坐标区间) 里挑细节最少的行逐行复制补齐。"""
    H, W = a.shape[:2]
    top = a[:dst_tube_top]
    mid = a[src_tube_top:src_cut_bottom]
    tail = a[src_cut_bottom:]
    need = dst_total_h - (len(top) + len(mid) + len(tail))
    if need > 0:
        lo, hi = plain_band
        L = a[..., :3].astype(np.float32).mean(-1)
        score = np.abs(np.diff(L[lo - 1:hi + 1, 60:-60], axis=0)).mean(1)[:hi - lo]   # 与上一行差异
        score += L[lo:hi, 60:-60].std(1) * 0.2
        order = np.argsort(score)[:need]                    # 最平坦的 need 行（相对 lo）
        rows = []
        dup = set((lo + order).tolist())
        for y in range(src_cut_bottom, H):
            rows.append(a[y])
            if y in dup:
                rows.append(a[y])
        tail = np.stack(rows)
    out = np.concatenate([top, mid, tail])[:dst_total_h]
    return out


def align_holes_x(a, src_x, dst_x, band, ring_r, span):
    y0, y1 = band
    xs = np.arange(span[0], span[1] + 1, dtype=np.float32)
    dp, sp = [span[0]], [span[0]]
    for s, d in zip(src_x, dst_x):
        dp += [d - ring_r, d + ring_r]; sp += [s - ring_r, s + ring_r]
    dp.append(span[1]); sp.append(span[1])
    sx = np.interp(xs, dp, sp)
    b = a[y0:y1].astype(np.float32)
    x0 = np.floor(sx).astype(int); f = (sx - x0)[None, :, None]
    a = a.copy()
    a[y0:y1, span[0]:span[1] + 1] = (b[:, x0] * (1 - f) + b[:, np.minimum(x0 + 1, a.shape[1] - 1)] * f).astype(np.uint8)
    return a


def scale_rings(a, centers_x, cy, dst_cy, r_src, k):
    """每个孔 patch(半径 r_src) 以圆心等比放大 k 倍，贴到 (cx, dst_cy)，外沿 3px 羽化。"""
    out = a.astype(np.float32).copy()
    R = int(r_src * k) + 2
    for cx in centers_x:
        yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
        sx, sy = cx + xx / k, cy + yy / k
        ix, iy = sx.astype(int), sy.astype(int); fx, fy = (sx - ix)[..., None], (sy - iy)[..., None]
        v = (a[iy, ix] * (1 - fx) * (1 - fy) + a[iy, ix + 1] * fx * (1 - fy)
             + a[iy + 1, ix] * (1 - fx) * fy + a[iy + 1, ix + 1] * fx * fy)
        rr = np.hypot(xx, yy)
        w = np.clip((r_src * k - rr) / 3, 0, 1)[..., None]
        ys, xs0 = dst_cy - R, cx - R
        reg = out[ys:ys + 2 * R + 1, xs0:xs0 + 2 * R + 1]
        out[ys:ys + 2 * R + 1, xs0:xs0 + 2 * R + 1] = reg * (1 - w) + v * w
    return np.clip(out, 0, 255).astype(np.uint8)
