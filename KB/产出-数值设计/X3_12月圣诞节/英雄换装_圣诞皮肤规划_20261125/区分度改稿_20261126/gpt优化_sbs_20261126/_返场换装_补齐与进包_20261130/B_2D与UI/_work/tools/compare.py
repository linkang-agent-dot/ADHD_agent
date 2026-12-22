"""原皮 vs 换装并排对照图（深底 + 品红底，品红底能看出半透明边是否发灰）+ 透明差分验真。"""
import os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BS = chr(92)
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(BS, '/')
REF = B + '/_现役参考'
SUF = {'LS': '43_Skin01', 'LN': '45_Skin02', 'YM': '42_Skin05', 'FA': '30_Lv1', 'FB': '30_Lv1'}
NAME = {'LS': '凌霜 104301→圣夜松翠', 'LN': '露娜 104502→霜夜星穹', 'YM': '夜玫瑰 104205→圣夜绯绒',
        'FA': '弗莱彻 103001→霜夜雪莓', 'FB': '弗莱彻 103001→曜夜甜心'}
PRE = {'F': 'Role_F_', 'C': 'Role_C_', 'H': 'Img_C_H_'}
try:
    FONT = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 28)
except Exception:
    FONT = ImageFont.load_default()
os.makedirs(B + '/_对照图', exist_ok=True)

def on(im, col, h):
    bg = Image.new('RGBA', im.size, col); bg.alpha_composite(im)
    bg = bg.convert('RGB'); s = h / bg.height
    return bg.resize((round(bg.width * s), h), Image.LANCZOS)

report = {}
for code in SUF:
    cols = []
    for kind, h in (('F', 900), ('C', 520), ('H', 360)):
        if kind == 'F' and code in ('FA', 'FB'):
            o = Image.open(B + '/_work/inputs/FX_anchor_F_rgba.png').convert('RGBA'); oname = '103001俱乐部idle首帧(锚点)'
        else:
            o = Image.open(f'{REF}/{PRE[kind]}{SUF[code]}.png').convert('RGBA'); oname = f'{PRE[kind]}{SUF[code]}'
        n = Image.open(f'{B}/{code}/{code}_{PRE[kind]}{o.width}x{o.height}.png').convert('RGBA')
        ao, an = np.array(o)[..., 3], np.array(n)[..., 3]
        rgb0 = np.array(n)[..., :3][an == 0]
        report[f'{code}_{kind}'] = {'size_equal': o.size == n.size, 'alpha_equal': bool((ao == an).all()),
                                    'rgb_zero_where_transparent': bool((rgb0 == 0).all())}
        cols.append((kind, oname, [on(o, (24, 24, 28, 255), h), on(n, (24, 24, 28, 255), h),
                                   on(o, (255, 0, 255, 255), h), on(n, (255, 0, 255, 255), h)]))
    W = max(sum(i.width + 8 for i in c[2]) for c in cols) + 20
    Ht = sum(c[2][0].height + 50 for c in cols) + 60
    sh = Image.new('RGB', (W, Ht), 'white'); d = ImageDraw.Draw(sh)
    d.text((10, 10), f'{NAME[code]}   左→右：原皮(深底) | 换装(深底) | 原皮(品红底) | 换装(品红底)', fill='black', font=FONT)
    y = 60
    for kind, oname, ims in cols:
        d.text((10, y), f'{kind}: {oname}  →  {code} 新件', fill='black', font=FONT); y += 40
        x = 10
        for i in ims: sh.paste(i, (x, y)); x += i.width + 8
        y += ims[0].height + 10
    sh.save(f'{B}/_对照图/{code}_原皮vs换装_立绘卡头像.jpg', quality=90)
json.dump(report, open(B + '/_对照图/透明差分验真.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(report, ensure_ascii=False))
