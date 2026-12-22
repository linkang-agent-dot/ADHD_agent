"""把 rbox 输出拼成一行行：python sheet.py out.jpg title "rowname|note|dir/prefix" ..."""
import sys, glob
from PIL import Image, ImageDraw, ImageFont
out, title = sys.argv[1], sys.argv[2]; rows = [r.split('|') for r in sys.argv[3:]]
f = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 20); s = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 14)
ims = [[Image.open(p).convert('RGB') for p in sorted(glob.glob(r[2] + '_*.png'))] for r in rows]
C = ims[0][0].width; LW = 330; P = 6
W = LW + max(len(x) for x in ims) * (C + P); H = 50 + len(rows) * (C + P)
sh = Image.new('RGB', (W, H), (248, 248, 248)); d = ImageDraw.Draw(sh); d.text((P, 12), title, fill=(20, 20, 20), font=f)
for i, (r, row) in enumerate(zip(rows, ims)):
    y = 50 + i * (C + P); d.text((P, y + 6), r[0], fill=(0, 0, 0), font=f); yy = y + 36
    for line in r[1].split('/'): d.text((P, yy), line, fill=(80, 80, 80), font=s); yy += 18
    for j, im in enumerate(row): sh.paste(im, (LW + j * (C + P), y))
sh.save(out, quality=88); print('SHEET', out, sh.size)
