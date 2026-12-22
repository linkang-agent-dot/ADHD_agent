# -*- coding: utf-8 -*-
"""生成 预览.html（单文件，图片全部 base64 内嵌；左=万圣现役件，右=黑五候选）。"""
import base64, os, html, io
from PIL import Image
K = r'C:\ADHD_agent\KB\产出-本地化与美术\X3\黑五大富翁包装_20261019'
REF = os.path.join(K, '_参考原件')


def b64(p):
    im = Image.open(p)
    if im.mode == 'RGB':  # 实底背景图预览用 JPEG 压体积（原 PNG 不动）
        bio = io.BytesIO(); im.save(bio, 'JPEG', quality=88)
        return 'data:image/jpeg;base64,' + base64.b64encode(bio.getvalue()).decode()
    return 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode()


def card(p, label, rec=False, checker=False, w=None):
    st = f'width:{w}px' if w else ''
    cls = 'cell' + (' rec' if rec else '') + (' chk' if checker else '')
    return (f'<figure class="{cls}"><img src="{b64(p)}" style="{st}" alt="{html.escape(label)}"><figcaption>{html.escape(label)}'
            + (' <b>推荐</b>' if rec else '') + '</figcaption></figure>')


REC = {}  # 由主 agent 目检后填写：key -> 'A'/'B'
NOTE = {}
try:
    exec(open(os.path.join(K, '_生成脚本', 'rec.py'), encoding='utf-8').read())
except FileNotFoundError:
    pass

rows = ['<h2>一、棋盘背景 540×960 不透明</h2>']
for title, k, ref in [('P1 艾琳娜「月神阿尔忒弥斯」· 月下银叶林 / 圣泉', 'elina', 'nightrose'),
                      ('P2 克里斯塔尔「黑天鹅」· 歌剧院 / 月夜黑天鹅（10-20 补）', 'crystal', 'nightrose'),
                      ('P3 爱莉希雅「秋林宁芙」· 红枫林拱门 / 丰收（10-20 补）', 'elysia', 'nightrose'),
                      ('P4 星璃「魔法女神赫卡忒」· 星夜塔楼 / 秘法书房', 'celeste', 'nightrose')]:
    if not os.path.exists(os.path.join(K, '背景', f'img_Activity_voyage_blackfriday_bg_{k}_候选A.png')):
        continue
    rows.append(f'<h3>{html.escape(title)}</h3><p class="note">{html.escape(NOTE.get("bg_" + k, ""))}</p><div class="row">')
    rows.append(card(os.path.join(REF, f'img_Activity_voyage_halloween_bg_{ref}.png'), f'万圣现役 bg_{ref}（版式参照）', w=270))
    for c in 'AB':
        rows.append(card(os.path.join(K, '背景', f'img_Activity_voyage_blackfriday_bg_{k}_候选{c}.png'), f'候选{c}', REC.get('bg_' + k) == c, w=270))
    pb = os.path.join(K, '背景', f'img_Activity_voyage_blackfriday_bg_{k}_候选B_提亮.png')
    if os.path.exists(pb):
        rows.append(card(pb, '候选B 提亮（本地调色）', REC.get('bg_' + k) == 'B提亮', w=270))
    rows.append('</div>')
rows.append('<h2>二、岛屿件 184×224 透明（4 期共用；棋盘格 = 透明区）</h2>')
for title, k in [('start 起点', 'start'), ('lucky 幸运', 'lucky'), ('treasure 宝藏', 'treasure'), ('diamond 钻石', 'diamond'), ('mystery 神秘', 'mystery')]:
    rows.append(f'<h3>{title}</h3><p class="note">{html.escape(NOTE.get("island_" + k, ""))}</p><div class="row">')
    rows.append(card(os.path.join(REF, f'img_Activity_voyage_halloween_island_{k}.png'), '万圣现役', checker=True, w=184))
    for c in 'AB':
        rows.append(card(os.path.join(K, '岛屿件', f'img_Activity_voyage_blackfriday_island_{k}_候选{c}.png'), f'候选{c}', REC.get('island_' + k) == c, True, 184))
    for c in 'AB':
        p2 = os.path.join(K, '岛屿件', f'img_Activity_voyage_blackfriday_island_{k}_v2_候选{c}.png')
        if os.path.exists(p2):
            rows.append(card(p2, f'v2 候选{c}', REC.get('island_' + k) == 'v2' + c, True, 184))
    rows.append('</div>')
rows.append(f'<h2>三、大富翁入口图标 124×136 透明</h2><p class="note">{html.escape(NOTE.get("icon", ""))}</p><div class="row">')
rows.append(card(os.path.join(REF, 'img_Activity_icon_Monopoly_halloween.png'), '万圣现役', checker=True, w=124))
for c in 'AB':
    rows.append(card(os.path.join(K, '入口图标', f'img_Activity_icon_Monopoly_blackfriday_候选{c}.png'), f'候选{c}', REC.get('icon') == c, True, 124))
rows.append('</div>')
sm = os.path.join(K, '_小尺寸可读性检查.png')
if os.path.exists(sm):
    rows.append('<h2>四、小尺寸可读性（入口图标 100% / 50% / 33%）</h2><div class="row">' + card(sm, '左=万圣现役，中=候选A，右=候选B') + '</div>')

page = f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>黑五大富翁包装候选</title><style>
:root{{--bg:#14161f;--fg:#eee;--mut:#aab;--acc:#ffb347;--card:#20232e;--line:#3a3d4a}}
@media (prefers-color-scheme: light){{:root:not([data-theme="dark"]){{--bg:#14161f}}}}
body{{background:var(--bg);color:var(--fg);font-family:system-ui,"Microsoft YaHei",sans-serif;margin:0 auto;padding:16px;max-width:1200px}}
h1{{font-size:22px}}h2{{border-bottom:1px solid var(--line);padding-bottom:6px;margin-top:32px}}h3{{margin:18px 0 4px}}
.note{{color:var(--mut);margin:0 0 8px;font-size:13px}}.row{{display:flex;flex-wrap:wrap;gap:14px;align-items:flex-end}}
.cell{{margin:0;padding:8px;border:2px solid var(--line);border-radius:8px;background:var(--card);max-width:100%}}
.cell img{{display:block;max-width:100%;height:auto}}.cell.rec{{border-color:var(--acc)}}
.chk img{{background:repeating-conic-gradient(#555 0 25%,#777 0 50%) 0 0/16px 16px}}
figcaption{{font-size:13px;margin-top:6px;color:var(--mut)}}figcaption b{{color:var(--acc)}}
</style></head><body><h1>X3 黑五大富翁包装 · 候选图（2026-10-19）</h1>
<p class="note">左 = 万圣现役件（当前配置里的占位件），右 = 黑五候选 A/B；橙框 = 推荐。全部是候选：没进客户端、没注册 DK、没改配置。说明见同目录 _目录说明.md。</p>
{''.join(rows)}</body></html>'''
open(os.path.join(K, '预览.html'), 'w', encoding='utf-8').write(page)
print(len(page))
