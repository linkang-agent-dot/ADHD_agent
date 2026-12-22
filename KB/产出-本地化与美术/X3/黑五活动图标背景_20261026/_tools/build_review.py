# -*- coding: utf-8 -*-
"""生成自包含审阅页：万圣原件 vs 可复用现成件 vs 新候选，图片全部 base64 内嵌。"""
import base64, io, json, pathlib, html
from PIL import Image

ROOT = pathlib.Path(r"C:\ADHD_agent\KB\产出-本地化与美术\X3\黑五活动图标背景_20261026")
ORIG = ROOT / "_原件_万圣"
ANC = ROOT / "_现役锚_黑五感恩"
CAND = ROOT / "候选_规格对齐"
FINAL = ROOT / "_FINAL_候选"
PICKS = json.loads((ROOT / "_picks.json").read_text(encoding="utf-8"))


def b64(im):
    buf = io.BytesIO()
    if im.width * im.height > 40000:
        im.save(buf, "WEBP", quality=82, method=6)
        mime = "image/webp"
    else:
        im.save(buf, "PNG", optimize=True)
        mime = "image/png"
    return f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode()


def spec(p):
    im = Image.open(p)
    s = f"{im.width}×{im.height} {im.mode}"
    if im.mode == "RGBA":
        bb = im.getchannel("A").point(lambda v: 255 if v > 16 else 0).getbbox()
        s += f" · 内容框 {bb[2]-bb[0]}×{bb[3]-bb[1]} @({bb[0]},{bb[1]})"
    return s


def tile(p, label, scale=1.0, cls="", badge=""):
    im = Image.open(p).convert("RGBA")
    w = int(im.width * scale)
    bdg = f'<span class="badge {cls}">{html.escape(badge)}</span>' if badge else ""
    return (f'<figure class="tile {cls}"><div class="chk"><img src="{b64(im)}" width="{w}" alt="{html.escape(label)}"></div>'
            f'<figcaption>{bdg}<b>{html.escape(label)}</b><small>{html.escape(spec(p))}</small></figcaption></figure>')


def small_strip(paths):
    """图标小尺寸可读性：100% / 50% / 33%（深底）"""
    cells = []
    for p in paths:
        im = Image.open(p).convert("RGBA")
        row = []
        for s in (1, 0.5, 0.33):
            sm = im.convert("RGBa").resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS).convert("RGBA")
            row.append(f'<img src="{b64(sm)}" width="{sm.width}">')
        cells.append(f'<div class="sm"><div class="smrow">{"".join(row)}</div><small>{html.escape(p.stem)}</small></div>')
    return '<div class="smwrap">' + "".join(cells) + "</div>"


def section(t):
    out = [f'<section id="{t["key"]}"><h2>{html.escape(t["title"])}</h2>',
           f'<p class="use">替换 <code>{t["dk"]}</code> → 用在：{html.escape(t["use"])}</p>',
           f'<p class="note">{html.escape(t.get("note",""))}</p>', '<div class="grid">']
    sc = t.get("scale", 1.0)
    out.append(tile(ORIG / f'img_Activity_halloween_{t["key"]}.png', "万圣原件（现网）", sc, "orig", "原件"))
    for r in t.get("reuse", []):
        out.append(tile(ANC / r["file"], r["label"], sc, "reuse", "可复用现成件"))
    for c in t["cands"]:
        p = CAND / f"{c}.png"
        is_pick = c == t.get("pick")
        out.append(tile(p, c + ("（推荐）" if is_pick else ""), sc, "pick" if is_pick else "", "推荐" if is_pick else "新候选"))
    out.append("</div>")
    if t["kind"] == "icon":
        out.append("<h3>小尺寸可读性（100% / 50% / 33%，深底）</h3>")
        out.append(small_strip([ORIG / f'img_Activity_halloween_{t["key"]}.png'] + [CAND / f"{c}.png" for c in t["cands"]]))
    out.append("</section>")
    return "\n".join(out)


CSS = """
:root{--bg:#f6f4ef;--fg:#1d1b18;--mut:#6b655c;--card:#fff;--line:#e2ddd2;--acc:#a8770f;--pick:#1f8a4c;--reuse:#2463b5;--orig:#8a3b9e;
--chk1:#cfcfcf;--chk2:#e8e8e8}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#15140f;--fg:#ece7dc;--mut:#a39c8e;--card:#1f1d18;--line:#35322a;--acc:#e0b34a;--pick:#46c27c;--reuse:#6aa5f0;--orig:#c78ad8;--chk1:#3a3a3a;--chk2:#4a4a4a}}
:root[data-theme="dark"]{--bg:#15140f;--fg:#ece7dc;--mut:#a39c8e;--card:#1f1d18;--line:#35322a;--acc:#e0b34a;--pick:#46c27c;--reuse:#6aa5f0;--orig:#c78ad8;--chk1:#3a3a3a;--chk2:#4a4a4a}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.6 system-ui,-apple-system,"Microsoft YaHei",sans-serif}
main{max-width:1280px;margin:0 auto;padding:24px 16px 80px}
h1{font-size:24px;margin:0 0 4px}h2{font-size:18px;margin:0 0 4px;color:var(--acc)}h3{font-size:14px;margin:16px 0 6px;color:var(--mut)}
section{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;margin:18px 0;overflow:hidden}
.use{margin:0;color:var(--mut)}.note{margin:4px 0 12px}.note:empty{display:none}
code{font-size:12px;background:var(--bg);padding:1px 5px;border-radius:4px;word-break:break-all}
.grid{display:flex;flex-wrap:wrap;gap:12px}
.tile{margin:0;border:2px solid var(--line);border-radius:8px;padding:8px;max-width:100%}
.tile.pick{border-color:var(--pick)}.tile.reuse{border-color:var(--reuse)}.tile.orig{border-color:var(--orig)}
.chk{background:repeating-conic-gradient(var(--chk1) 0 25%,var(--chk2) 0 50%) 0 0/16px 16px;display:flex;justify-content:center;align-items:center;max-width:100%;overflow:hidden}
.chk img{display:block;max-width:100%;height:auto}
figcaption{display:flex;flex-direction:column;font-size:12px;margin-top:6px;max-width:300px}
figcaption small{color:var(--mut)}
.badge{align-self:flex-start;font-size:11px;padding:0 6px;border-radius:9px;color:#fff;background:var(--mut)}
.badge.pick{background:var(--pick)}.badge.reuse{background:var(--reuse)}.badge.orig{background:var(--orig)}
.smwrap{display:flex;flex-wrap:wrap;gap:10px;background:#1b1d26;padding:10px;border-radius:8px}
.sm{color:#bbb;font-size:11px}.smrow{display:flex;align-items:flex-end;gap:6px}
nav{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0}nav a{color:var(--acc);text-decoration:none;border:1px solid var(--line);border-radius:14px;padding:2px 10px;font-size:13px}
table{border-collapse:collapse;width:100%;font-size:13px;display:block;overflow-x:auto}td,th{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
.lede{color:var(--mut)}
"""


def main():
    secs = "\n".join(section(t) for t in PICKS["targets"])
    nav = "".join(f'<a href="#{t["key"]}">{html.escape(t["short"])}</a>' for t in PICKS["targets"])
    pre = PICKS["preorder_html"]
    doc = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>黑五活动图标背景审阅</title><style>{CSS}</style></head><body><main>
<h1>X3 黑五+感恩节 · 活动图标/背景新图审阅</h1>
<p class="lede">{html.escape(PICKS["lede"])}</p>
<nav>{nav}<a href="#preorder">预购立绘方案</a></nav>
{PICKS["summary_html"]}
{secs}
<section id="preorder"><h2>预购 106911 / Pack 19404 立绘方案</h2>{pre}</section>
</main></body></html>"""
    out = ROOT / "黑五活动图标背景_审阅页.html"
    out.write_text(doc, encoding="utf-8")
    print(out, len(doc) // 1024, "KB")


if __name__ == "__main__":
    main()
