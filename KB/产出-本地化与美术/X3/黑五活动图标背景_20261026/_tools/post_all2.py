# 第二轮（C/D）后处理 + 检查图。用法: python post_all2.py <target> [<target>...]
import sys, subprocess, pathlib
from PIL import Image
K = pathlib.Path(r"C:\ADHD_agent\KB\产出-本地化与美术\X3\黑五活动图标背景_20261026")
SP = pathlib.Path(__file__).parent
KIND = {"icon_6": "icon", "icon_1": "icon", "icon_4": "icon", "voyage_bp_icon": "icon", "icon_5": "icon",
        "bg_3": "bg", "bg_14": "bg", "bg_17": "bg", "bg_8": "bg", "bg1": "pre"}
for t in sys.argv[1:]:
    outs = []
    for f in sorted((K / "候选_raw" / t).glob("bf_*_[CD]_raw*.png")):
        if "_rmbg" in f.name:
            continue
        src = f
        if KIND[t] == "pre":
            rb = f.with_name(f.stem + "_rmbg.png")
            if rb.exists():
                src = rb
        name = f.stem.replace("_raw_alt1", "_alt1").replace("_raw", "")
        out = K / "候选_规格对齐" / f"{name}.png"
        r = subprocess.run([sys.executable, str(SP / "post.py"), str(src), KIND[t],
                            str(K / "_原件_万圣" / f"img_Activity_halloween_{t}.png"), str(out)], capture_output=True)
        print(r.stdout.decode("utf-8", "replace").strip().split("RGBA")[-1], r.stderr.decode("utf-8", "replace")[-200:])
        outs.append((f, out))
    # 检查图：上排原图（看有没有南瓜），下排对齐后
    if not outs:
        continue
    W = 520
    sheet = Image.new("RGB", (W * len(outs), W * 2 + 20), (35, 35, 45))
    for i, (raw, al) in enumerate(outs):
        im = Image.open(raw).convert("RGB"); im.thumbnail((W - 10, W - 10)); sheet.paste(im, (i * W, 0))
        a = Image.open(al).convert("RGBA"); a.thumbnail((W - 10, W - 10)); sheet.paste(a, (i * W, W + 20), a)
    sheet.save(SP / f"chk2_{t}.png")
    print("sheet", SP / f"chk2_{t}.png")
