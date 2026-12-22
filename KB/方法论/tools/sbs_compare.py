"""Side-by-side compare: actual screenshots (left) vs reference (right), scaled to same height.
Usage: python sbs_compare.py <actual_dir> <ref_dir> <out_dir> actual1=ref1 actual2=ref2 ...  (names without .png)
Used by leader for GUI acceptance (e.g. X3 fishing Unity vs web prototype, 11-13)."""
import sys, os
from PIL import Image
a_dir, r_dir, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
for pair in sys.argv[4:]:
    u, w = pair.split("=")
    a = Image.open(os.path.join(a_dir, u + ".png")).convert("RGB"); b = Image.open(os.path.join(r_dir, w + ".png")).convert("RGB")
    h = 900; a = a.resize((int(a.width*h/a.height), h)); b = b.resize((int(b.width*h/b.height), h))
    c = Image.new("RGB", (a.width+b.width+10, h), "white"); c.paste(a, (0, 0)); c.paste(b, (a.width+10, 0))
    c.save(os.path.join(out, f"sbs_{u}.png")); print(os.path.join(out, f"sbs_{u}.png"))
