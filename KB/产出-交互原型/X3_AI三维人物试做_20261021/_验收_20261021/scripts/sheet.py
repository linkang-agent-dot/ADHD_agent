"""逐帧 PNG -> 带帧号的联系表。python sheet.py <dir> <out.jpg> [cols] [maxn]"""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
d, out = sys.argv[1], sys.argv[2]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 8; maxn = int(sys.argv[4]) if len(sys.argv) > 4 else 99
fs = sorted(glob.glob(os.path.join(d, '*.png')))[:maxn]
ims = [Image.open(f).convert('RGBA') for f in fs]
bbs = [im.getbbox() for im in ims if im.getbbox()]
bb = (min(b[0] for b in bbs) - 6, min(b[1] for b in bbs) - 6, max(b[2] for b in bbs) + 6, max(b[3] for b in bbs) + 6)
w, h = bb[2] - bb[0], bb[3] - bb[1]
rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (w * cols, (h + 18) * rows), 'white'); dr = ImageDraw.Draw(S)
try: font = ImageFont.truetype('arial.ttf', 14)
except Exception: font = None
for i, (f, im) in enumerate(zip(fs, ims)):
    c = Image.new('RGBA', im.size, (196, 160, 120, 255)); c.alpha_composite(im); c = c.crop(bb).convert('RGB')
    x, y = (i % cols) * w, (i // cols) * (h + 18)
    S.paste(c, (x, y + 18)); dr.text((x + 3, y + 1), 'f' + os.path.basename(f).split('_')[-1][:-4].lstrip('0').rjust(1, '0'), fill='black', font=font)
    # ground line
    dr.line([(x, y + 18 + h - 6), (x + w, y + 18 + h - 6)], fill=(255, 0, 0), width=1)
S.save(out, quality=88); print(out, S.size)
