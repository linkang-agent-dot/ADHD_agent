import re, sys, base64, io, os, subprocess, html, collections
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grade import G

GAL = r'C:\ADHD_agent\KB\产出-本地化与美术\P2\主城皮肤图库\P2主城皮肤图库_资源结构全集.html'
OUT = sys.argv[1]
t = open(GAL, encoding='utf-8').read()
cards = re.findall(r'<img src="data:image/png;base64,([^"]+)"></div><div class="meta">\s*<b>([^<]+)</b>.*?<span class="sub">([^<]*)</span>', t, re.S)

def thumb(im, w=150):
    im = im.convert('RGBA'); im.thumbnail((w, w))
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

x3c = r'C:\x3-project\client'
files = subprocess.run(['git', '-C', x3c, 'ls-files', '*.png'], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.split('\n')
x3 = [('度假酒馆', 'icon_island_common_2'), ('鲸骨沙滩', 'icon_island_common_3'), ('雪舞奇缘', 'icon_island_christmas'), ('柔情海湾', 'icon_island_ValentinesDay'),
      ('风暴神殿', 'icon_island_kvk'), ('狂欢剧场', 'icon_island_AFD'), ('夏日甜筒小屋', 'icon_island_cd'), ('月心珍珠', 'icon_island_navigation'),
      ('深海花园', 'icon_island_mermaid'), ('金字塔之城', 'icon_island_Egypt'), ('梦幻旋转木马·P2搬', 'icon_island_Circus'),
      ('星辉蛋糕城', 'icon_island_anniversary_2nd_cake'), ('未来战舰·P2搬', 'icon_city_suit_tech2025_skin2'), ('蓄能高塔·P2搬', 'icon_city_suit_dragon2026_skin2')]
x3html = ''
for name, n in x3:
    f = [x for x in files if x.endswith('/' + n + '.png')][0]
    x3html += f'<figure><img src="{thumb(Image.open(os.path.join(x3c, f)), 120)}"><figcaption>{name}</figcaption></figure>'

TIER = {'A': ('直接搬', '只补岛座，模型不动'), 'B': ('局部改', '换件或改贴图色调'), 'C': ('不建议', '题材对不上，搬要重做')}
cnt = collections.Counter(G[i + 1][0] for i in range(len(cards)))
rows = collections.defaultdict(str)
for i, (b64, folder, sub) in enumerate(cards, 1):
    tier, why, fix = G[i]
    img = thumb(Image.open(io.BytesIO(base64.b64decode(b64))))
    rows[tier] += (f'<div class="card t{tier}"><img src="{img}"><div class="m"><b>{html.escape(sub)}</b>'
                   f'<code>{html.escape(folder)}</code><p>{html.escape(why)}</p>'
                   + (f'<p class="fix">改法：{html.escape(fix)}</p>' if fix else '') + '</div></div>')

sections = ''
for k in 'ABC':
    sections += f'<h2 class="t{k}h">{k} · {TIER[k][0]}（{cnt[k]} 款）<small>{TIER[k][1]}</small></h2><div class="grid">{rows[k]}</div>'

page = f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>P2主城皮肤 X3风格评估</title><style>
:root{{--bg:#f6f5f2;--fg:#1f2329;--mut:#646a73;--card:#fff;--line:#e4e2dc;--a:#2e8b57;--b:#c27c0e;--c:#c0392b}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#17181b;--fg:#e8e8e8;--mut:#9aa0a6;--card:#222428;--line:#33363b}}}}
:root[data-theme="dark"]{{--bg:#17181b;--fg:#e8e8e8;--mut:#9aa0a6;--card:#222428;--line:#33363b}}
body{{background:var(--bg);color:var(--fg);font:14px/1.6 "Microsoft YaHei",system-ui,sans-serif;margin:0;padding:24px 16px;max-width:1280px;margin:auto}}
h1{{font-size:22px;margin:0 0 4px}} h2{{font-size:18px;margin:28px 0 10px;padding-left:10px;border-left:5px solid}} h2 small{{font-weight:normal;color:var(--mut);font-size:13px;margin-left:8px}}
.tAh{{border-color:var(--a)}} .tBh{{border-color:var(--b)}} .tCh{{border-color:var(--c)}}
.lead{{color:var(--mut)}} .box{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px 18px;margin:14px 0}}
.x3{{display:flex;flex-wrap:wrap;gap:6px}} .x3 figure{{margin:0;width:120px;text-align:center;font-size:12px;color:var(--mut)}} .x3 img{{width:120px;height:120px;object-fit:contain;background:#3a3c44;border-radius:6px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:10px}}
.card{{display:flex;gap:10px;background:var(--card);border:1px solid var(--line);border-left:4px solid;border-radius:8px;padding:8px}}
.card.tA{{border-left-color:var(--a)}} .card.tB{{border-left-color:var(--b)}} .card.tC{{border-left-color:var(--c)}}
.card img{{width:110px;height:110px;object-fit:contain;background:#3a3c44;border-radius:6px;flex:none}}
.m b{{display:block}} .m code{{font-size:11px;color:var(--mut)}} .m p{{margin:4px 0 0;font-size:13px}} .fix{{color:var(--b)}}
table{{border-collapse:collapse;width:100%}} td,th{{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}}
</style></head><body>
<h1>P2 主城皮肤搬 X3：模型要不要改</h1>
<p class="lead">2026-10-23 · 59 款逐张对照 X3 现役主城皮肤判定 · 结论：A 直接搬 {cnt["A"]} 款 / B 局部改 {cnt["B"]} 款 / C 不建议 {cnt["C"]} 款</p>
<div class="box"><b>X3 风格标准（下排 14 款 X3 现役，后 3 款是从 P2 搬过来的）</b>
<div class="x3">{x3html}</div>
<table><tr><th>判据</th><th>X3 是什么样</th><th>P2 差在哪</th><th>怎么处理</th></tr>
<tr><td>岛座</td><td>每款都坐在一座岛/礁石上，周围有水</td><td>P2 全部只有建筑本身</td><td><b>所有款都要补</b>：照马戏团那次，加一张岛座卡片（AI 出图 + 一个面片），模型不用动</td></tr>
<tr><td>题材</td><td>航海、海岛、奇幻、西式节日</td><td>一批科幻机甲、中式建筑</td><td>对不上的归 C，不建议搬</td></tr>
<tr><td>材质色调</td><td>暖色、手绘质感、饱和</td><td>灰色金属硬表面最突兀；彩色玩具感的问题不大</td><td>B 档改贴图色调或换掉金属件</td></tr></table>
<p>已经搬进 X3 的两款套装（星际穿越、苍龙引雷）都在 C 档：灰色金属、没有岛座，所以跟其他岛摆在一起不搭。巨龙「有问题」主要就是这个原因。</p></div>
{sections}
</body></html>'''
open(OUT, 'w', encoding='utf-8').write(page)
print(OUT, round(len(page) / 1024), 'KB', dict(cnt))
