# 绿幕双件样张 → 左右拆件 → flood-fill 抠绿（只抠与外缘连通的绿，物件内绿糖/绿树不穿洞）→ 224 框居中贴 256（黑五卡面规格）
import sys, os, numpy as np, tempfile
from PIL import Image
sys.path.insert(0, r'C:/ADHD_agent/KB/产出-本地化与美术/X3/远航赛_任务框去角花_20261021/AI重出')
from chroma_cut import cut as flood_cut
def fit(im, box=224, size=256):
    s = box / max(im.size); im = im.resize((max(1, round(im.width*s)), max(1, round(im.height*s))), Image.LANCZOS)
    c = Image.new("RGBA", (size, size), (0, 0, 0, 0)); c.paste(im, ((size-im.width)//2, (size-im.height)//2), im); return c
td = tempfile.mkdtemp()
for src, tag in [("xmas_sample_raw.png", "a"), ("xmas_sample_raw_alt1.png", "b")]:
    im = Image.open(src).convert("RGB"); w = im.width
    for half, name in [((0, 0, w//2, im.height), "c1_1_gingerbread"), ((w//2, 0, w, im.height), "c5_9_diadem")]:
        p = os.path.join(td, f"{tag}_{name}.png"); im.crop(half).save(p)
        fit(flood_cut(p)).save(f"img_card_v2_xmas_{name}_{tag}.png")
print("ok")
