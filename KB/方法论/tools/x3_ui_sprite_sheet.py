# -*- coding: utf-8 -*-
"""x3_ui_sprite_sheet.py -- 「X3 现有 UI 图里有没有能拿来用的」三步：扫 → 拼对照图 → 叠进截图做效果对比（2026-09-14/15 挖孔横幅案固化）

  python x3_ui_sprite_sheet.py scan  --regex "title|biaoti|ribbon|banner" [--min-w 300] [--min-ratio 2.5] [--max-h 260] [--dirs CommonNew Gacha ...]
      在 client/Assets/Res/UI/Spirits 下按文件名正则 + 尺寸/宽高比过滤，输出 "路径 宽x高" 列表（不给 --regex 就只按尺寸过滤）
  python x3_ui_sprite_sheet.py sheet --list cands.txt --out 候选一览.png [--width 520] [--bg 18,40,80]
      cands.txt 每行 "相对路径|备注"，拼成两列带编号的对照图（深蓝底，透明图读得清）
  python x3_ui_sprite_sheet.py mock  --shot 截图.png --box x0,y0,x1,y1 --target x0,y0,x1,y1 --out 对比.png --text 恭喜 --cands "原版|" "ActvDigKeys/xx.png|#8" ...
      把候选按 target（截图里要替换的元素 bbox）等宽叠进截图、盖掉原件、加 X3 口径标题字（米白粗+深棕描边），2×N 宫格输出
坑：Bash heredoc 里写 Python 别用 '\' 字面量（会被吃成转义），路径用 os.sep 或正斜杠；pillow 读 .png 前先 try（有些 meta 孤儿/损坏图）。
"""
import os, re, sys, argparse
from PIL import Image, ImageDraw, ImageFont
SPIRITS = 'C:/x3-project/client/Assets/Res/UI/Spirits'
FONT = 'C:/Windows/Fonts/msyh.ttc'; FONTB = 'C:/Windows/Fonts/msyhbd.ttc'

def scan(a):
    pat = re.compile(a.regex, re.I) if a.regex else None
    roots = [os.path.join(SPIRITS, d) for d in a.dirs] if a.dirs else [SPIRITS]
    out = []
    for r0 in roots:
        for root, _, fs in os.walk(r0):
            for f in fs:
                if not f.lower().endswith('.png') or (pat and not pat.search(f)): continue
                p = os.path.join(root, f)
                try: w, h = Image.open(p).size
                except Exception: continue
                if w >= a.min_w and h <= a.max_h and w / h >= a.min_ratio:
                    out.append((os.path.relpath(p, SPIRITS).replace(os.sep, '/'), w, h))
    for o in sorted(out): print(f'{o[0]}  {o[1]}x{o[2]}')
    print(len(out), file=sys.stderr)

def sheet(a):
    items = [l.strip() for l in open(a.list, encoding='utf-8') if l.strip()]
    W, pad, lh, cols = a.width, 10, 22, 2
    font = ImageFont.truetype(FONT, 15); cells = []
    for it in items:
        p, note = (it.split('|') + [''])[:2]
        try: im = Image.open(os.path.join(SPIRITS, p)).convert('RGBA')
        except Exception as e: print('skip', p, e, file=sys.stderr); continue
        im = im.resize((W, max(1, int(im.height * W / im.width))), Image.LANCZOS); cells.append((p, note, im))
    rows = [cells[i:i + cols] for i in range(0, len(cells), cols)]
    rowh = [max(c[2].height for c in r) for r in rows]
    bg = tuple(int(x) for x in a.bg.split(',')) + (255,)
    sh = Image.new('RGBA', (cols * (W + pad * 2) + pad, sum(h + lh + pad * 2 for h in rowh) + pad), bg); d = ImageDraw.Draw(sh)
    y = pad; n = 1
    for r, row in enumerate(rows):
        for c, (p, note, im) in enumerate(row):
            x = pad + c * (W + pad * 2)
            d.text((x + pad, y), f'{n}. {p}  {note}', fill=(255, 235, 180, 255), font=font); sh.alpha_composite(im, (x + pad, y + lh)); n += 1
        y += rowh[r] + lh + pad * 2
    sh.convert('RGB').save(a.out, quality=90); print(a.out, sh.size)

def mock(a):
    shot = Image.open(a.shot).convert('RGBA'); box = [int(v) for v in a.box.split(',')]; tg = [int(v) for v in a.target.split(',')]
    s = a.scale; base = shot.crop(box).resize(((box[2] - box[0]) * s, (box[3] - box[1]) * s), Image.LANCZOS)
    t2 = [(tg[0] - box[0]) * s, (tg[1] - box[1]) * s, (tg[2] - box[0]) * s, (tg[3] - box[1]) * s]
    cx, cy = (t2[0] + t2[2]) // 2, (t2[1] + t2[3]) // 2
    bgc = shot.getpixel((max(0, tg[0] - 20), (tg[1] + tg[3]) // 2))
    font = ImageFont.truetype(FONTB, a.font_size); lab = ImageFont.truetype(FONT, 20); panels = []
    for it in a.cands:
        name, p = (it.split('|') + [''])[:2]
        if not p and '/' in name: name, p = p, name  # 允许 "路径|备注" 或 "备注|路径"
        im = base.copy(); d = ImageDraw.Draw(im)
        if p:
            d.rectangle([t2[0] - 30, t2[1] - 14, t2[2] + 30, t2[3] + 14], fill=bgc)
            b = Image.open(os.path.join(SPIRITS, p)).convert('RGBA'); w = int((t2[2] - t2[0]) * 1.05)
            b = b.resize((w, max(1, int(b.height * w / b.width))), Image.LANCZOS); im.alpha_composite(b, (cx - b.width // 2, cy - b.height // 2)); d = ImageDraw.Draw(im)
            if a.text:
                tw = d.textlength(a.text, font=font); tx, ty = cx - tw / 2, cy - a.font_size * 0.63
                for ox in (-2, 0, 2):
                    for oy in (-2, 0, 2):
                        if ox or oy: d.text((tx + ox, ty + oy), a.text, font=font, fill=(69, 40, 19, 255))
                d.text((tx, ty), a.text, font=font, fill=(255, 245, 232, 255))
        d.rectangle([0, 0, im.width, 34], fill=(0, 0, 0, 180)); d.text((10, 6), name or p, font=lab, fill=(255, 235, 180, 255)); panels.append(im)
    W, H = panels[0].size; g = 8; cols = 2; rows = (len(panels) + 1) // 2
    sh = Image.new('RGBA', (W * cols + g * (cols + 1), H * rows + g * (rows + 1)), (12, 20, 40, 255))
    for i, pn in enumerate(panels): sh.alpha_composite(pn, (g + (i % cols) * (W + g), g + (i // cols) * (H + g)))
    sh.convert('RGB').save(a.out, quality=92); print(a.out, sh.size)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest='cmd', required=True)
    s = sp.add_parser('scan'); s.add_argument('--regex'); s.add_argument('--dirs', nargs='*'); s.add_argument('--min-w', type=int, default=300); s.add_argument('--min-ratio', type=float, default=2.5); s.add_argument('--max-h', type=int, default=260); s.set_defaults(f=scan)
    s = sp.add_parser('sheet'); s.add_argument('--list', required=True); s.add_argument('--out', required=True); s.add_argument('--width', type=int, default=520); s.add_argument('--bg', default='18,40,80'); s.set_defaults(f=sheet)
    s = sp.add_parser('mock'); s.add_argument('--shot', required=True); s.add_argument('--box', required=True); s.add_argument('--target', required=True); s.add_argument('--out', required=True); s.add_argument('--text', default=''); s.add_argument('--font-size', type=int, default=30); s.add_argument('--scale', type=int, default=2); s.add_argument('--cands', nargs='+', required=True); s.set_defaults(f=mock)
    a = ap.parse_args(); a.f(a)
