"""把 ai3d_blender_render.py 渲出的逐帧 PNG 合成 GIF（木地板底色）+ 6 格联系条，用于看走路/坐/挥手有没有穿模。"""
# usage: python mkgif.py <frames_dir> <prefix> <out.gif> <strip.jpg> [fps]
import sys, glob, os
from PIL import Image
d, pre, gif, strip = sys.argv[1:5]; fps = int(sys.argv[5]) if len(sys.argv) > 5 else 12
fs = sorted(glob.glob(os.path.join(d, pre + '_*.png')))
ims = [Image.open(f).convert('RGBA') for f in fs]
bbs = [im.getbbox() for im in ims if im.getbbox()]
bb = (min(b[0] for b in bbs) - 16, min(b[1] for b in bbs) - 16, max(b[2] for b in bbs) + 16, max(b[3] for b in bbs) + 16)
fr = []
for im in ims:
    c = Image.new('RGBA', im.size, (196, 160, 120, 255)); c.alpha_composite(im); fr.append(c.crop(bb).convert('RGB'))
fr[0].save(gif, save_all=True, append_images=fr[1:], duration=int(1000 / fps), loop=0)
n = 6; step = max(1, len(fr) // n)
s = Image.new('RGB', (fr[0].width * n, fr[0].height), 'white')
for i in range(n):
    if i * step < len(fr): s.paste(fr[i * step], (i * fr[0].width, 0))
s.save(strip, quality=90); print(len(fr), bb, gif)
