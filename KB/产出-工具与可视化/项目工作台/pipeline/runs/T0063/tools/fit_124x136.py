"""透明候选 → 124x136：先把主体 bbox 居中裁成槽位比例 124/136（不拉伸），再等比缩进 112x123 居中（四边留约 6px）。"""
import sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
W, H = 124, 136
R = W / H
im = Image.open(src).convert('RGBA')
bb = im.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
im = im.crop(bb)
w, h = im.size
if w / h > R:  # 太宽：左右各裁一点
    nw = round(h * R); x = (w - nw) // 2; im = im.crop((x, 0, x + nw, h)); cut = 1 - nw / w
else:          # 太高：保留顶部，裁底部
    nh = round(w / R); im = im.crop((0, 0, w, nh)); cut = 1 - nh / h  # 半身像底边本就截断，只裁底部
s = min(112 / im.width, 123 / im.height)  # 四边约 6px，满足 verify_transparency 外圈 5% 透明
im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
out.alpha_composite(im, ((W - im.width) // 2, (H - im.height) // 2))
out.save(dst)
print(dst, im.size, 'cut %.1f%%' % (cut * 100))
