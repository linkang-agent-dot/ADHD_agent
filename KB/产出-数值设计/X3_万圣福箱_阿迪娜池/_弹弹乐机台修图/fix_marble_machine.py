"""弹弹乐机台换皮图修正：①发射孔对齐 prefab 按钮位 ②银圈贴紧按钮 ③背板加皮肤立绘淡影。
用法: python fix_marble_machine.py <src.png> <skin_alpha.png> <out.png> [--no-ghost | --silhouette]
孔位真源 = 游戏内 BgUi/Launchers/BtnLauncher1..5 在 Bk 图上的像素坐标（2026-10-08 实测，与周年版机台孔位一致）。
"""
import sys
import numpy as np
from PIL import Image, ImageFilter

TARGET = [206, 356, 516, 676, 827]          # prefab 按钮圆心 x（1024 宽图）
TUBE_Y = (216, 351)                          # 管子上下沿（含 3px 余量）
TUBE_X = (60, 960)                           # 管身左右（不含端盖）
RING_R = 48                                  # 孔+银圈半径：整块刚性平移


def detect_holes(L, y0=293, approx=(218, 361, 507, 657, 802)):
    out = []
    for cx in approx:
        sub = L[y0 - 45:y0 + 45, cx - 45:cx + 45] < 30
        ys, xs = np.nonzero(sub)
        out.append(cx - 45 + xs.mean())
    return out


def align_holes(img):
    a = np.asarray(img).astype(np.float32)
    L = a[..., :3].mean(-1)
    src = detect_holes(L)
    dst_pts, src_pts = [TUBE_X[0]], [TUBE_X[0]]
    for s, d in zip(src, TARGET):
        dst_pts += [d - RING_R, d + RING_R]
        src_pts += [s - RING_R, s + RING_R]
    dst_pts.append(TUBE_X[1]); src_pts.append(TUBE_X[1])
    xs = np.arange(TUBE_X[0], TUBE_X[1] + 1, dtype=np.float32)
    sx = np.interp(xs, dst_pts, src_pts)
    y0, y1 = TUBE_Y
    band = a[y0:y1]
    x0i = np.floor(sx).astype(int); f = (sx - x0i)[None, :, None]
    new = band[:, x0i] * (1 - f) + band[:, np.minimum(x0i + 1, a.shape[1] - 1)] * f
    a[y0:y1, TUBE_X[0]:TUBE_X[1] + 1] = new
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'), src


def add_silhouette(img, skin, box=(512, 400, 1030)):
    cx, top, bottom = box
    h = bottom - top
    m = skin.split()[-1]
    bb = m.getbbox(); m = m.crop(bb)
    w = int(m.width * h / m.height)
    m = m.resize((w, h), Image.LANCZOS)
    mask = np.asarray(m).astype(np.float32) / 255
    # 底部 18% 渐隐，像周年版压纹沉进木板
    fade = np.clip((h - np.arange(h)) / (h * 0.18), 0, 1)[:, None]
    mask *= fade
    edge = np.asarray(m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(1))).astype(np.float32) / 255 * fade
    glow = np.asarray(m.filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255 * fade
    a = np.asarray(img).astype(np.float32)
    x0 = cx - w // 2
    reg = a[top:top + h, x0:x0 + w, :3]
    fill = np.array([150, 28, 40], np.float32)
    rim = np.array([235, 90, 100], np.float32)
    reg = reg * (1 - 0.22 * glow[..., None]) + fill * (0.22 * glow[..., None])   # 外晕
    reg = reg * (1 - 0.30 * mask[..., None]) + fill * (0.30 * mask[..., None])   # 剪影填充
    reg = reg * (1 - 0.35 * edge[..., None]) + rim * (0.35 * edge[..., None])    # 描边
    a[top:top + h, x0:x0 + w, :3] = reg
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


BTN_Y = 290                                  # prefab 按钮圆心 y
BTN_R = 40                                   # 按钮半径（80px）
CLEAN_GAP = (574, 618)                       # 对齐后最宽的干净管身空档，补纹理用


def snug_rings(img, src_y=282, patch_r=53):
    """孔连银圈整块刚性下移到按钮 y=290（不拉伸，保银圈原厚度）：按钮 r40 外均匀露出 r40~48 银圈。
    孔真实圆心 y=282（内径32/银圈外径48），用银圈上下沿实测——别用孔内暗区重心，会被洞底阴影带偏到 296。
    下移后上方空出的月牙，用同行管身拉丝纹理按行插值补（管身纹理是横向拉丝，行插值看不出）。
    ☠ 别用径向重映射把银圈撑大贴按钮：银圈会被拉薄、孔上方拖出涂抹痕（v2 试过已否）。"""
    a = np.asarray(img).astype(np.float32); out = a.copy()
    for cx in TARGET:
        # ① 先把新旧两个圆覆盖的范围用行插值铺成素管
        y0, y1 = src_y - patch_r - 1, BTN_Y + patch_r + 2
        xl, xr = cx - patch_r - 3, cx + patch_r + 3
        for y in range(y0, y1):
            l, r = a[y, xl], a[y, xr]
            t = np.linspace(0, 1, xr - xl + 1)[:, None]
            base = l * (1 - t) + r * t
            # 叠回横向拉丝细节：固定取孔3/孔4之间最宽的干净空档（对齐后 x≈574~618），别取紧邻孔旁——会带进邻孔银圈边
            g = a[y, CLEAN_GAP[0]:CLEAN_GAP[1], :3]; det = g - g.mean(0)
            gw = CLEAN_GAP[1] - CLEAN_GAP[0]
            reps = int(np.ceil((xr - xl + 1) / gw))
            det = np.tile(det, (reps, 1))[: xr - xl + 1]
            base[:, :3] += det
            out[y, xl:xr + 1] = base
        # ② 原孔 patch 平移 dy 贴回（边缘 3px 羽化）
        yy, xx = np.mgrid[-patch_r - 1:patch_r + 2, -patch_r - 1:patch_r + 2]
        rr = np.hypot(yy, xx)
        w = np.clip((patch_r - rr) / 3, 0, 1)[..., None]
        src = a[src_y - patch_r - 1:src_y + patch_r + 2, cx - patch_r - 1:cx + patch_r + 2]
        ys, xs = BTN_Y - patch_r - 1, cx - patch_r - 1
        dst = out[ys:ys + src.shape[0], xs:xs + src.shape[1]]
        out[ys:ys + src.shape[0], xs:xs + src.shape[1]] = dst * (1 - w) + src * w
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')


def add_ghost(img, skin, box=(512, 380, 1050), opacity=0.30):
    """背板淡影：皮肤立绘本身的低透明度版（参照周年版船/蛋糕压纹），调成背板同色系、底部渐隐。"""
    cx, top, bottom = box
    h = bottom - top
    sk = skin.crop(skin.split()[-1].getbbox())
    w = int(sk.width * h / sk.height)
    sk = np.asarray(sk.resize((w, h), Image.LANCZOS)).astype(np.float32)
    lum = sk[..., :3] @ np.array([0.3, 0.59, 0.11], np.float32) / 255
    alpha = sk[..., 3] / 255 * np.clip((h - np.arange(h)) / (h * 0.22), 0, 1)[:, None]
    dark, light = np.array([60, 10, 16], np.float32), np.array([235, 120, 125], np.float32)
    tint = dark + (light - dark) * (lum[..., None] ** 0.8)
    a = np.asarray(img).astype(np.float32)
    x0 = cx - w // 2
    reg = a[top:top + h, x0:x0 + w, :3]
    k = (opacity * alpha)[..., None]
    a[top:top + h, x0:x0 + w, :3] = reg * (1 - k) + tint * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


if __name__ == '__main__':
    src, skin, out = sys.argv[1:4]
    img = Image.open(src).convert('RGBA')
    img, found = align_holes(img)
    print('holes before:', [round(v, 1) for v in found], '-> target', TARGET)
    img = snug_rings(img)
    if '--silhouette' in sys.argv:
        img = add_silhouette(img, Image.open(skin).convert('RGBA'))
    elif '--no-ghost' not in sys.argv:
        img = add_ghost(img, Image.open(skin).convert('RGBA'))
    img.save(out)
    print('saved', out, img.size)
