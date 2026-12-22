# -*- coding: utf-8 -*-
"""X3 俱乐部互动遮罩体检：从某 ref 拉 LFS 遮罩，拼总览图 + 统计头(红)像素。
用法: python x3_heroclub_mask_grid.py [ref=origin/dev_festival] [out_dir=.]
颜色→部位(UIHeroClub.Interact.cs 导入期转R8): 红=头 PartHead=2 / 绿=身 PartBody=3 / 蓝=手 PartHand=1 / 黑=忽略。
判坏: 头被直线劈开、红色面积远小于默认皮 RoleF{hero}_0_mask(例 102003=1.0万 vs 默认4.6万)。"""
import subprocess, sys, os, io
from PIL import Image, ImageDraw
REPO = r"C:\x3-project"; P = "client/Assets/Res/UI/Spirits/Club/images/mask/"
ref = sys.argv[1] if len(sys.argv) > 1 else "origin/dev_festival"
out = sys.argv[2] if len(sys.argv) > 2 else "."
g = lambda *a, **k: subprocess.run(["git", "-C", REPO, *a], capture_output=True, **k).stdout
names = [l for l in g("ls-tree", "--name-only", ref, P).decode().split("\n") if l.endswith("_mask.png")]
ims = []
for n in names:
    ptr = g("show", f"{ref}:{n}")
    raw = subprocess.run(["git", "-C", REPO, "lfs", "smudge"], input=ptr, capture_output=True).stdout
    im = Image.open(io.BytesIO(raw)).convert("RGB"); base = os.path.basename(n)[:-9]
    red = sum(c for c, p in im.getcolors(1 << 20) if p == (255, 0, 0)); ims.append((base, im)); print(base, "head_px", red)
cols, w, h = 8, 200, 268
o = Image.new("RGB", (cols * w, ((len(ims) + cols - 1) // cols) * (h + 18)), "white"); d = ImageDraw.Draw(o)
for i, (b, im) in enumerate(ims):
    x, y = (i % cols) * w, (i // cols) * (h + 18); o.paste(im.resize((w, h)), (x, y + 18)); d.text((x + 3, y + 3), b, fill="black")
o.save(os.path.join(out, "mask_grid.png")); print("->", os.path.join(out, "mask_grid.png"))
