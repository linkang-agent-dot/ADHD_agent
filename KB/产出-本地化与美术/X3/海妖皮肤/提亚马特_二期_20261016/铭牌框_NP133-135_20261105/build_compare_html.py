# -*- coding: utf-8 -*-
"""拼候选对比页（单文件 HTML，图片 base64 内嵌）。python build_compare_html.py"""
import base64, io, json, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
CANDS = [('A', '候选A_原图标直出', '原图标直出', '直接用现役小图标（道具图标=同一张图，和 127~132 做法一致），程序去尖角出大地图版。零 AI 重画，和收藏页小图标完全一致。'),
         ('B1', '候选B1_深海纹理', '深海纹理 ①', 'gpt 在原图标上 EDIT：框体/角饰/配色不动，只把纯色内面板换成深渊渐变 + 焦散光 + 黑金海龙鳞暗纹 + 小气泡（富度对齐 127~132 的星空面板）。'),
         ('B2', '候选B2_深海纹理', '深海纹理 ②', '同一次 EDIT 的另一张返图，纹理走向/明暗略不同（白银档更偏靛蓝，更接近原图标色）。')]
TIERS = [(133, '深渊·璀璨冠'), (134, '深渊·黄金冠'), (135, '深渊·白银冠')]


def b64(im):
    buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def img(path, scale=1):
    im = Image.open(path).convert('RGBA')
    if scale != 1:
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    return f'<img src="{b64(im)}" width="{im.width}" height="{im.height}" alt="">'


def ref_img(path, h):
    im = Image.open(path).convert('RGB'); im.thumbnail((10000, h))
    return f'<img src="{b64(im)}" style="max-width:100%;height:auto" alt="">'


rows = []
for tid, name in TIERS:
    cells = []
    for tag, d, title, _ in CANDS:
        m = json.load(open(os.path.join(HERE, d, 'nameplate_metrics.json'), encoding='utf-8'))[str(tid)]
        p = lambda v: os.path.join(HERE, d, f'NP_{tid}_{v}.png')
        cells.append(f'''<div class="cell"><div class="tag">{tag} · {title}</div>
<div class="checker">{img(p('self'))}{img(p('other'))}</div>
<div class="checker">{img(p('map'))}</div>
<div class="meta">self/other {m["self_size"][0]}×{m["self_size"][1]} · border {m["self_border"]}<br>map {m["map_size"][0]}×{m["map_size"][1]} · border {m["map_border"]}<br>expand {m["expand"]} · offset {m["offset"]}</div></div>''')
    rows.append(f'<section><h2>{tid} {name}</h2><div class="grid">{"".join(cells)}</div></section>')

mocks = []
for n, label in [('_模拟_聊天_self', '聊天气泡 · 自己发言（右侧，尖角朝头像）'), ('_模拟_聊天_other', '聊天气泡 · 别人发言（左侧，镜像）'), ('_模拟_大地图_map', '大地图主城名条（无尖角版，竖向按 0.6 收紧）')]:
    cs = ''.join(f'<div class="cell"><div class="tag">{tag} · {title}</div>{ref_img(os.path.join(HERE, d, n + ".png"), 560)}</div>' for tag, d, title, _ in CANDS)
    mocks.append(f'<h3>{label}</h3><div class="grid">{cs}</div>')

refs = ''.join(f'<div class="checker">{img(os.path.join(HERE, "_src", f"NP_{i}_self.png"))}</div>' for i in (132, 127, 128))
desc = ''.join(f'<li><b>{tag} {title}</b>：{t}</li>' for tag, _, title, t in CANDS)
html = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>深渊冠铭牌框候选</title><style>
:root{{--bg:#f6f7f9;--fg:#1d2330;--card:#fff;--line:#d9dde4;--mut:#5d6675}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#151922;--fg:#e6e9ef;--card:#1e2430;--line:#323a48;--mut:#9aa3b2}}}}
:root[data-theme="dark"]{{--bg:#151922;--fg:#e6e9ef;--card:#1e2430;--line:#323a48;--mut:#9aa3b2}}
body{{background:var(--bg);color:var(--fg);font:14px/1.6 -apple-system,"Microsoft YaHei",sans-serif;margin:0;padding:16px;max-width:1500px;margin:auto}}
h1{{font-size:22px}} h2{{font-size:18px;margin:28px 0 8px}} h3{{font-size:15px;margin:20px 0 6px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px}}
.cell{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px;overflow:hidden}}
.tag{{font-weight:600;margin-bottom:6px}} .meta{{color:var(--mut);font-size:12px;margin-top:6px}}
.checker{{display:flex;gap:8px;flex-wrap:wrap;align-items:flex-end;padding:8px;margin-top:6px;border-radius:6px;
background:conic-gradient(#bbb 25%,#eee 0 50%,#bbb 0 75%,#eee 0) 0 0/16px 16px}}
.checker img{{max-width:100%;height:auto}} ul{{padding-left:20px}} .note{{color:var(--mut)}}
</style></head><body>
<h1>深渊·冠 铭牌框候选（PlayerTitle 133 / 134 / 135）</h1>
<p>黑五海妖排行榜（3768）三档铭牌，dev 装扮页显示异常的根因是缺「铭牌框」这一套图（聊天气泡 self/other + 大地图 map 九宫格）。以下每档 3 个候选，请每档挑一个（可以混选）。</p>
<ul>{desc}</ul>
<p class="note">图片均为落库原尺寸（聊天版高 175、大地图版高 114），棋盘格=透明区。九宫格切边（border）、外扩（expand）、偏移（offset）按现役 127~132 同一把尺量出，模拟图按游戏内同口径拼。若选 B，建议收藏页小图标 DK_icon_global_sirentitle_* 一并换成对应 B 图，保持格子图标与气泡一致。</p>
<h2>参照：现役黑五铭牌 132 / 127 / 128（月神·璀璨/黄金/白银冠）</h2><div class="cell"><div style="display:flex;gap:10px;flex-wrap:wrap">{refs}</div></div>
{''.join(rows)}
<h2>挂上去的效果</h2>{''.join(mocks)}
</body></html>'''
out = os.path.join(HERE, '深渊冠铭牌框_候选对比_20261105.html')
open(out, 'w', encoding='utf-8').write(html)
print(out, round(os.path.getsize(out) / 1024), 'KB')
