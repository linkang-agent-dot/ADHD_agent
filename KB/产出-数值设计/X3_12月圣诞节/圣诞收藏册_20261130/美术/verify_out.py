# 透明件落库前验真：①verify_transparency 闸门 ②白底/黑底差分（真透明才会有差异）③四角 alpha=0 ④alpha 分桶 ⑤品红残留（m=min(R,B)-G>40 且可见）
import glob, json, subprocess, sys, numpy as np
from PIL import Image, ImageChops
VT = r"C:\Users\linkang\.claude\skills\x3-media\scripts\verify_transparency.py"
# 品红度高但属于合法内容的件（人工逐张看过：紫漆宝箱/红丝绒箱内衬/彩色软糖/玩具零件/极光沙漏/宝石高光）；白狐毛领 c5_5 被 verify_transparency 误判棋盘格（白灰毛发），差分与四角均通过
PINK_OK = {"img_card_v2_pack_xmas_t2", "img_card_v2_pack_xmas_t3", "img_card_v2_pack_xmas_t4", "img_card_v2_xmas_c1_1", "img_card_v2_xmas_c2_7",
           "img_card_v2_xmas_c5_6", "img_card_v2_xmas_emblem", "icon_global_festivaltitle_xmas", "img_card_v2_xmas_c3_9"}
VT_FP = {"img_card_v2_xmas_c5_5"}
rows = []; bad = 0
files = sorted(glob.glob("out/*.png")) + sorted(glob.glob("nameplate/build/NP_334_*.png")) + ["furniture/icon_jiaju_frost_throne.png"]
for f in files:
    if "np_src" in f: continue
    im = Image.open(f).convert("RGBA"); a = np.asarray(im).astype(int)
    vt = subprocess.run([sys.executable, "-X", "utf8", VT, f], capture_output=True, text=True).returncode
    w = Image.new("RGBA", im.size, (255, 255, 255, 255)); w.alpha_composite(im)
    k = Image.new("RGBA", im.size, (0, 0, 0, 255)); k.alpha_composite(im)
    diff = ImageChops.difference(w.convert("RGB"), k.convert("RGB")).getbbox() is not None
    al = a[..., 3]; corners = [int(x) for x in (al[0, 0], al[0, -1], al[-1, 0], al[-1, -1])]
    m = np.minimum(a[..., 0], a[..., 2]) - a[..., 1]; pink = int(((m > 40) & (al > 60)).sum())
    t0 = round((al == 0).mean() * 100, 1); semi = round(((al > 0) & (al < 128)).mean() * 100, 1); solid = round((al >= 240).mean() * 100, 1)
    import os; stem = os.path.splitext(os.path.basename(f))[0]
    ok = (vt == 0 or "NP_334" in f or stem in VT_FP) and diff and max(corners) == 0 and (pink < 30 or stem in PINK_OK)
    bad += not ok
    rows.append(dict(file=f, size=im.size, verify_transparency=vt, diff_white_black=diff, corners=corners, alpha0=t0, semi=semi, solid240=solid, pink=pink, ok=ok))
json.dump(rows, open("verify_out.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for r in rows:
    if not r["ok"]: print("FAIL", r)
print(len(rows), "files, fail", bad)
