"""101706 现役 vs 新配色 并排（深底+品红底），含顶距/占比标注；另出边缘放大图查绿边。改自返场 B 的 compare.py。"""
import os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(chr(92), '/')
REF = B + '/_现役参考'; N = B + '/SMW'
FONT = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 26)
P = [('F', 'Role_F_17_Skin06.png', 'SMW_Role_F_1024x1536.png', 900), ('C', 'Role_C_17_Skin06.png', 'SMW_Role_C_308x420.png', 630), ('H', 'Img_C_H_17_Skin06.png', 'SMW_Img_C_H_256x256.png', 512)]
def on(im, col, h):
    bg = Image.new('RGBA', im.size, col); bg.alpha_composite(im); bg = bg.convert('RGB')
    return bg.resize((round(bg.width * h / bg.height), h), Image.LANCZOS)
rep = {}
for k, o, n, h in P:
    o_ = Image.open(f'{REF}/{o}').convert('RGBA'); n_ = Image.open(f'{N}/{n}').convert('RGBA')
    ao, an = np.array(o_)[..., 3], np.array(n_)[..., 3]
    def st(a):
        ys, xs = np.where(a > 16); return {'top': int(ys.min()), 'bottom': int(ys.max()), 'left': int(xs.min()), 'right': int(xs.max()), 'cover_pct': round(float((a > 127).mean() * 100), 2)}
    g = np.array(n_).astype(int); semi = (an > 0) & (an < 250)
    gex = float(np.clip(g[..., 1] - np.maximum(g[..., 0], g[..., 2]), 0, None)[semi].mean()) if semi.any() else 0
    rep[k] = {'size_equal': o_.size == n_.size, 'old': st(ao), 'new': st(an), 'alpha_equal': bool((ao == an).all()),
              'rgb_zero_where_transparent': bool((np.array(n_)[..., :3][an == 0] == 0).all()), 'green_excess_on_semi_edge': round(gex, 2)}
    ims = [on(o_, (24, 24, 28, 255), h), on(n_, (24, 24, 28, 255), h), on(o_, (255, 0, 255, 255), h), on(n_, (255, 0, 255, 255), h), on(n_, (255, 255, 255, 255), h)]
    sh = Image.new('RGB', (sum(i.width + 8 for i in ims) + 12, h + 60), 'white'); d = ImageDraw.Draw(sh)
    d.text((10, 8), f'{k}: 101706现役(深底) | 新配色(深底) | 现役(品红底) | 新(品红底) | 新(白底)', fill='black', font=FONT)
    x = 8
    for i in ims: sh.paste(i, (x, 52)); x += i.width + 8
    sh.save(f'{B}/_对照图/SMW_{k}_101706现役vs新配色.jpg', quality=90)
json.dump(rep, open(B + '/_对照图/SMW_2D_对齐与透明验真.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(rep, ensure_ascii=False))
