"""候选审阅图：原皮输入 | v1 | v2 。python review.py CODE KIND out.jpg"""
import os, sys
from PIL import Image
BS = chr(92)
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(BS, '/')
code, kind, out = sys.argv[1:4]
h = int(sys.argv[4]) if len(sys.argv) > 4 else 760
ims = [Image.open(f'{B}/_work/inputs/{code}_{kind}_in.png').convert('RGB')]
for v in (1, 2):
    p = f'{B}/_work/raw/{code}_{kind}_v{v}.png'
    if os.path.exists(p): ims.append(Image.open(p).convert('RGB'))
for i in ims: i.thumbnail((2000, h))
sh = Image.new('RGB', (sum(i.width for i in ims) + 10 * len(ims), h), 'white'); x = 0
for i in ims: sh.paste(i, (x, 0)); x += i.width + 10
sh.save(out, quality=88)
print([Image.open(f'{B}/_work/raw/{code}_{kind}_v1.png').size])
