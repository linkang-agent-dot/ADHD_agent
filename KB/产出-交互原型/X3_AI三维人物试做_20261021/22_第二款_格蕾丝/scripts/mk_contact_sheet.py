"""把 render_strip.py 出的条带拼成一张联系表 jpg：第一行=原立绘 + T 字首帧 + 转台；之后每个动作一行（均匀取帧）。
python mk_contact_sheet.py <render_dir> <out.jpg> <立绘png> <首帧png> <行标签json>"""
import sys, os, json, re
from PIL import Image, ImageDraw, ImageFont
rd, out, ref, first, labels = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], json.loads(open(sys.argv[5], encoding='utf-8').read())
C = 260; LW = 220; PAD = 8
font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 22); small = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 16)
rows = []
def tile(p, bg=(236, 236, 240)):
    im = Image.open(p).convert('RGBA'); im.thumbnail((C, C)); t = Image.new('RGBA', (C, C), bg + (255,))
    t.alpha_composite(im, ((C - im.width) // 2, (C - im.height) // 2)); return t
row0 = [tile(ref, (255, 255, 255)), tile(first, (255, 255, 255))] + [tile(os.path.join(rd, f'turn_{i:02d}.png')) for i in range(4)]
rows.append(('模型 / 参考', '立绘·首帧·转台4向', row0))
for key, name, note in labels:
    fs = sorted(f for f in os.listdir(rd) if re.fullmatch(re.escape(key) + r'_\d\d\.png', f))
    rows.append((name, note, [tile(os.path.join(rd, f)) for f in fs]))
ncol = max(len(r[2]) for r in rows)
W = LW + ncol * (C + PAD) + PAD; H = 70 + len(rows) * (C + PAD) + PAD
sh = Image.new('RGB', (W, H), (250, 250, 250)); d = ImageDraw.Draw(sh)
d.text((PAD, 18), '格蕾丝（X3 英雄 1001）Q 版 3D · 家园动作联系表（v3 流程，Tripo P2 + kr 定稿动作重定向）', fill=(30, 30, 30), font=font)
for ri, (name, note, ts) in enumerate(rows):
    y = 70 + ri * (C + PAD)
    d.text((PAD, y + 10), name, fill=(20, 20, 20), font=font)
    yy = y + 46
    for line in note.split('\n'):
        d.text((PAD, yy), line, fill=(90, 90, 90), font=small); yy += 22
    for ci, t in enumerate(ts): sh.paste(t.convert('RGB'), (LW + ci * (C + PAD), y))
sh.save(out, quality=88); print('SHEET', out, sh.size)
