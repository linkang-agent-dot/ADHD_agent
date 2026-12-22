# -*- coding: utf-8 -*-
r"""绿幕 UI 件一条龙：chroma_key 抠 → despill 去绿边 → verify_transparency → 收到落库规格（premultiplied 缩放居中）。
用法: python x3_green_piece_finalize.py <绿幕.png> <输出前缀> <W> <H> [pad_x pad_y]
产物: <前缀>_master.png（原分辨率透明，留档）+ <前缀>_<W>x<H>.png（落库规格）
依赖 x3-media skill 的 chroma_key.py / despill_alpha.py / verify_transparency.py / fit_title_plate.py。
"""
import os, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
S = os.path.expanduser(r"~\.claude\skills\x3-media\scripts")
src, pre, W, H = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
pad = sys.argv[5:7] or ["4", "2"]
tmp = pre + "_key.png"; master = pre + "_master.png"; out = f"{pre}_{W}x{H}.png"
run = lambda *c: subprocess.run([sys.executable, *c], check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
run(os.path.join(S, "chroma_key.py"), "--in", src, "--out", tmp)
r = run(os.path.join(S, "despill_alpha.py"), "--in", tmp, "--out", master); os.remove(tmp)
v = subprocess.run([sys.executable, os.path.join(S, "verify_transparency.py"), master], capture_output=True, text=True, encoding="utf-8", errors="replace")
run(os.path.join(S, "fit_title_plate.py"), master, out, W, H, *pad)
print(os.path.basename(out), "| verify:", (v.stdout.strip().splitlines() or ["?"])[-1])
