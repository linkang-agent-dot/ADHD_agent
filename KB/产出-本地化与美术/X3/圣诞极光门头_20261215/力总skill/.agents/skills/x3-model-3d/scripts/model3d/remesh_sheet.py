# 重拓扑对比图：python remesh_sheet.py <输出 jpg> <标题> <行标签=检查目录> [<行标签=检查目录> ...]
# 每行一个版本：3/4 前 | 3/4 前线框 | 3/4 后 | 大地图俯 50°（缺的格留空）。检查目录由 remesh_check.py 产出。
import os
import sys

from PIL import Image, ImageDraw

out, title, rows = sys.argv[1], sys.argv[2], [a.split("=", 1) for a in sys.argv[3:]]
COLS = ["q34_front", "q34_wire", "q34_back", "map"]
S, LW, TH = 400, 230, 30
sheet = Image.new("RGB", (LW + S * len(COLS), TH + S * len(rows)), (22, 26, 32))
d = ImageDraw.Draw(sheet)
d.text((8, 8), title, fill=(235, 235, 235))
for c, name in enumerate(COLS):
    d.text((LW + c * S + 6, TH - 14), name, fill=(150, 160, 175))
for r, (lab, rdir) in enumerate(rows):
    y = TH + r * S
    for i, line in enumerate(lab.split("|")):
        d.text((8, y + 10 + i * 16), line, fill=(255, 220, 120))
    for c, name in enumerate(COLS):
        p = os.path.join(rdir, name + ".png")
        if os.path.exists(p):
            sheet.paste(Image.open(p).convert("RGB").resize((S, S)), (LW + c * S, y))
sheet.save(out, quality=88)
print("SHEET", out, sheet.size)
