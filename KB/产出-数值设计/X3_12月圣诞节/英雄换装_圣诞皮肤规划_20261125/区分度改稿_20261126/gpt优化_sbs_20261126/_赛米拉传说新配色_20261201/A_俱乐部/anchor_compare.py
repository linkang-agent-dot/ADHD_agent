"""「原皮 idle｜换装锚点候选」并排对照（自验姿势/剪裁/脸）。用法：python anchor_compare.py <code> <out.jpg> <cand...>"""
import sys
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
R = Path(__file__).parent; F = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)
code, out, cands = sys.argv[1], sys.argv[2], sys.argv[3:]
ims = [('orig idle f0', Image.open(R / 'references' / f'{code}_orig_idle_anchor.png'))] + [(Path(c).name, Image.open(c)) for c in cands]
W, H = 540, 720; o = Image.new('RGB', (W * len(ims), H + 34), 'white'); d = ImageDraw.Draw(o)
for i, (n, im) in enumerate(ims):
    o.paste(im.convert('RGB').resize((W, H)), (i * W, 34)); d.text((i * W + 4, 4), f'{code} {n} {im.size}', font=F, fill='black')
o.save(out, quality=90); print(out)
