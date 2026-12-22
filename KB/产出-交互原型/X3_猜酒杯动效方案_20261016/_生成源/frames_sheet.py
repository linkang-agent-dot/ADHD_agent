import sys, os, glob
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]
crop = tuple(int(v) for v in sys.argv[3].split(',')) if len(sys.argv) > 3 else None   # x0,y0,x1,y1 on 1080x1920
step = int(sys.argv[4]) if len(sys.argv) > 4 else 1
cols = int(sys.argv[5]) if len(sys.argv) > 5 else 6
fs = sorted(glob.glob(os.path.join(d, 'f*.png')))[::step]
ims = []
for f in fs:
    im = Image.open(f).convert('RGB')
    if crop: im = im.crop(crop)
    w = 300; im = im.resize((w, round(im.height * w / im.width)))
    ImageDraw.Draw(im).text((4, 4), os.path.basename(f)[5:10] + 'ms', fill=(255, 255, 0))
    ims.append(im)
w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (w * cols, h * rows))
for i, im in enumerate(ims): S.paste(im, ((i % cols) * w, (i // cols) * h))
S.save(out); print(len(ims), S.size)
