"""准备图生图输入：原皮现役件铺 #808080 灰底，放大到 gpt 友好尺寸。FA/FB 立绘锚点取 103001 俱乐部 idle 首帧。"""
import os, numpy as np, subprocess
from PIL import Image
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(chr(92), '/')
REF = B + '/_现役参考'
OUT = B + '/_work/inputs'
os.makedirs(OUT, exist_ok=True)
GRAY = (128, 128, 128, 255)
BASE = {'LS': ('43_Skin01', None), 'LN': ('45_Skin02', None), 'YM': ('42_Skin05', None),
        'FA': ('30_Lv1', 'club'), 'FB': ('30_Lv1', 'club')}

def on_gray(im, scale=1):
    im = im.convert('RGBA')
    if scale != 1:
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    bg = Image.new('RGBA', im.size, GRAY); bg.alpha_composite(im); return bg.convert('RGB')

def fletcher_anchor():
    """103001 俱乐部 idle 首帧 → RGBA → 按 Role_F_30 的人物高/脚底放进 1024x1536。"""
    tmp = OUT + '/_club103001_f0.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', REF + '/RoleF1030_103001_idle_sbs.mp4', '-frames:v', '1', tmp], check=True)
    f = np.array(Image.open(tmp).convert('RGB')); w = f.shape[1] // 2
    rgba = np.dstack([f[:, :w], f[:, w:, 0]])
    ys, xs = np.where(rgba[..., 3] > 16)
    crop = Image.fromarray(rgba).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    # Role_F_30 现役外框 y 88..1501（高 1413）；换装立绘用同人物高、同脚底、水平居中 512
    H = 1413; s = H / crop.height
    crop = crop.resize((round(crop.width * s), H), Image.LANCZOS)
    can = Image.new('RGBA', (1024, 1536), (0, 0, 0, 0))
    can.alpha_composite(crop, (512 - crop.width // 2, 1501 - H))
    can.save(OUT + '/FX_anchor_F_rgba.png')
    return can

for code, (suf, mode) in BASE.items():
    if mode == 'club':
        F = Image.open(OUT + '/FX_anchor_F_rgba.png') if os.path.exists(OUT + '/FX_anchor_F_rgba.png') else fletcher_anchor()
    else:
        F = Image.open(f'{REF}/Role_F_{suf}.png')
    on_gray(F).save(f'{OUT}/{code}_F_in.png')
    C = Image.open(f'{REF}/Role_C_{suf}.png'); on_gray(C, 3).save(f'{OUT}/{code}_C_in.png')
    H = Image.open(f'{REF}/Img_C_H_{suf}.png'); on_gray(H, 4).save(f'{OUT}/{code}_H_in.png')
    print(code, 'ok')
