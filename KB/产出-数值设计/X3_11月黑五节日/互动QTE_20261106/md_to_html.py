"""把脚本 md 转成可转发的单文件 HTML（表格样式＋可选内嵌一张首帧图）。

用法：python md_to_html.py <in.md> <out.html> [<首帧.png>]
图片以 data:image/jpeg;base64 内嵌（缩到 540 宽），无外部依赖，单文件可转发。
"""
import base64
import io
import sys

import markdown
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
img = sys.argv[3] if len(sys.argv) > 3 else None
body = markdown.markdown(open(src, encoding="utf-8").read(), extensions=["tables"])
title = open(src, encoding="utf-8").readline().lstrip("# ").strip()
fig = ""
if img:
    im = Image.open(img).convert("RGB")
    im = im.resize((540, int(im.height * 540 / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=85)
    fig = ('<figure><img src="data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()
           + '"><figcaption>首帧＝现役原层3 视频第 0 帧（服装与画风以此为准）</figcaption></figure>')
html = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>body{{background:#15130f;color:#e9e4da;font-family:"Microsoft YaHei",sans-serif;margin:16px;max-width:1200px;line-height:1.6}}
h1{{font-size:22px;color:#f0d79a}} h2{{font-size:18px;color:#e8c98a;border-bottom:1px solid #444;padding-bottom:4px}}
table{{border-collapse:collapse;width:100%;font-size:14px}} th,td{{border:1px solid #555;padding:6px;vertical-align:top}}
th{{background:#2a251d}} blockquote{{border-left:3px solid #8a6;margin:8px 0;padding:4px 12px;background:#1d1b16}}
code{{background:#2a2a2a;padding:1px 4px}} figure{{margin:12px 0}} img{{max-width:100%;border:1px solid #444}}
.wrap{{display:flex;gap:20px;flex-wrap:wrap}} .wrap>div{{flex:1;min-width:300px}}</style></head><body>
<div class="wrap"><div>{body}</div><div style="flex:0 0 560px">{fig}</div></div></body></html>"""
open(dst, "w", encoding="utf-8").write(html)
print("ok", dst)
