# -*- coding: utf-8 -*-
"""调研.md → 单文件自包含 HTML（图片全 base64 内嵌，自检无本地路径）。用法：python build_html.py"""
import base64, os, re, markdown, mimetypes
from PIL import Image
import io

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
md = open(os.path.join(ROOT, '调研.md'), encoding='utf-8').read()

def data_uri(rel, maxw=900):
    p = os.path.join(ROOT, rel.replace('/', os.sep))
    im = Image.open(p).convert('RGB')
    if im.width > maxw: im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=86)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()

body = markdown.markdown(md, extensions=['tables', 'fenced_code'])
# 本地图片链接 → 内嵌缩略图（点开看大图）
def link_to_img(m):
    text, href = m.group(2), m.group(1)
    if href.startswith(('img/', 'mock/')) and href.endswith('.png'):
        return f'<a class="thumb" href="#{re.sub(r"[^A-Za-z0-9]", "_", href)}">{text}</a>'
    if href.endswith('.html'):
        return text
    return m.group(0)
body = re.sub(r'<a href="([^"]+)">(.*?)</a>', link_to_img, body)

gallery = [
    ('mock/M1_格子等级四态对比.png', 'X3 示意 ① 格子等级四态'),
    ('mock/M2_全盘等级与踩格进度.png', 'X3 示意 ② 全盘等级 + 踩格进度 + 详情浮窗'),
    ('mock/M3_升级瞬间关键帧.png', 'X3 示意 ③ 升级瞬间关键帧'),
    ('mock/M4_进度显示方案对比.png', 'X3 示意 ④ 进度显示三选一'),
]
comp = sorted(os.listdir(os.path.join(ROOT, 'img')))
gallery += [('img/' + f, f[:-4]) for f in comp if f.endswith('.png')]
figs = []
for rel, cap in gallery:
    w = 1400 if rel.startswith('mock/') else 520
    figs.append(f'<figure id="{re.sub(r"[^A-Za-z0-9]", "_", rel)}"><img src="{data_uri(rel, w)}" alt="{cap}"><figcaption>{cap}</figcaption></figure>')

html = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>格子升级表现调研</title>
<style>
:root{{--bg:#0b1226;--card:#121b36;--fg:#e8eefc;--mut:#9fb0d6;--acc:#7fd3ff;--gold:#ffd36b;--line:#26345e}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.65 "Microsoft YaHei",system-ui,sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:24px 16px 60px}}
h1{{font-size:26px;color:var(--gold)}} h2{{border-left:5px solid var(--acc);padding-left:10px;margin-top:38px}} h3{{color:var(--acc)}}
table{{border-collapse:collapse;width:100%;margin:12px 0;display:block;overflow-x:auto}} th,td{{border:1px solid var(--line);padding:7px 9px;vertical-align:top}} th{{background:#1a2650}}
blockquote{{margin:10px 0;padding:8px 14px;background:var(--card);border-left:4px solid var(--gold);color:var(--mut)}}
code{{background:#1b2547;padding:1px 5px;border-radius:4px;font-size:13px}} a{{color:var(--acc)}}
a.thumb{{border-bottom:1px dashed var(--acc);text-decoration:none}}
.gal{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}}
figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px}}
figure img{{width:100%;border-radius:6px;display:block}} figcaption{{font-size:13px;color:var(--mut);margin-top:6px;word-break:break-all}}
figure[id^="mock_"]{{grid-column:1/-1}}
</style></head><body><main>
{body}
<h2>附图（X3 示意 + 竞品截帧 / 拆包）</h2><div class="gal">{''.join(figs)}</div>
</main></body></html>'''
out = os.path.join(ROOT, '格子升级表现调研_20261201.html')
open(out, 'w', encoding='utf-8').write(html)
# 自检：所有 <img> 为 data URI；无本机路径
srcs = re.findall(r'<img[^>]+src="([^"]{0,40})', html)
assert srcs and all(s.startswith('data:image/') for s in srcs), srcs
assert not re.search(r'src="(?!data:)', html)
print('ok', len(srcs), 'imgs', round(os.path.getsize(out) / 1e6, 2), 'MB')
