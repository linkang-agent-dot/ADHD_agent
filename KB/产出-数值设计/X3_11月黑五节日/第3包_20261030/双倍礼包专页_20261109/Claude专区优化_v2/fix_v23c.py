"""v2.3c 返图后处理：
1) 底部「礼包专区」页签：AI 画成绿色礼盒 → 抹掉后贴客户端现役通用礼包图标 common_icon_pack.png（与领券页一致）；
2) S5 第 4 张卡（$9.99 已购买）AI 把格子画成了船只材料 → 用第 2 张卡（同为 $9.99，内容一致）的格子条替换。
输出 *_fixed.png，原图保留。"""
from pathlib import Path
import cv2, numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
C = ROOT / 'candidates_v23c'
PACK = Image.open(ROOT / '_assets/common_icon_pack.png').convert('RGBA')

def fix_tab(p):
    im = cv2.cvtColor(np.array(Image.open(p).convert('RGB')), cv2.COLOR_RGB2BGR)  # cv2.imread 读不了中文路径
    h, w = im.shape[:2]
    y0, y1, x0, x1 = int(h * 0.86), int(h * 0.975), int(w * 0.40), int(w * 0.85)
    roi = im[y0:y1, x0:x1].astype(int)
    b, g, r = roi[..., 0], roi[..., 1], roi[..., 2]
    green = (g > r + 25) & (g > b + 5) & (g > 60)
    ys, xs = np.nonzero(green)
    if len(xs) < 50:
        return None, '没找到绿盒'
    # 绿盒主体 + 上方的金/红蝴蝶结：bbox 向上多扩
    bx0, bx1 = np.percentile(xs, 2), np.percentile(xs, 98)
    by0, by1 = np.percentile(ys, 2), np.percentile(ys, 98)
    bw = bx1 - bx0
    X0, X1 = int(x0 + bx0 - bw * 0.12), int(x0 + bx1 + bw * 0.12)
    Y0, Y1 = int(y0 + by0 - bw * 0.45), int(y0 + by1 + bw * 0.06)
    mask = np.zeros((h, w), np.uint8); mask[Y0:Y1, X0:X1] = 255
    im = cv2.inpaint(im, mask, 9, cv2.INPAINT_TELEA)
    out = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert('RGBA')
    size = int((X1 - X0) * 1.05)
    ic = PACK.resize((size, size), Image.LANCZOS)
    out.alpha_composite(ic, ((X0 + X1) // 2 - size // 2, (Y0 + Y1) // 2 - size // 2))
    return out.convert('RGB'), (X0, Y0, X1, Y1)

def fix_s5_card4(img):
    a = np.array(img)
    # 1152×2048 返图实测：卡2 格子条 y 1046-1200、x 55-640；卡4 = 卡2 下移 580（两张卡同为 $9.99，内容一致）
    a[1626:1780, 55:640] = a[1046:1200, 55:640]
    return Image.fromarray(a)

for name in ['S1', 'S2', 'S3', 'S5', 'S6']:
    p = C / name / f'{name}.png'
    img, info = fix_tab(p)
    if img is None:
        print(name, info); continue
    if name == 'S5':
        img = fix_s5_card4(img)
    img.save(C / name / f'{name}_fixed.png')
    print(name, 'tab box', info)
