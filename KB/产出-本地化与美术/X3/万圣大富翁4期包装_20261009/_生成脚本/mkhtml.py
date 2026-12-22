# -*- coding: utf-8 -*-
import base64, os, html
K = r'C:\ADHD_agent\KB\产出-本地化与美术\X3\万圣大富翁4期包装_20261009'
REF = os.path.join(K, '_参考原件')


def b64(p):
    from PIL import Image
    import io
    im = Image.open(p)
    if im.mode == 'RGB':  # 实底背景图预览用 JPEG 压体积（原 PNG 不动）
        bio = io.BytesIO(); im.save(bio, 'JPEG', quality=88)
        return 'data:image/jpeg;base64,' + base64.b64encode(bio.getvalue()).decode()
    return 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode()


def card(p, label, rec=False, checker=False, w=None):
    st = f'width:{w}px' if w else ''
    cls = 'cell' + (' rec' if rec else '') + (' chk' if checker else '')
    return (f'<figure class="{cls}"><img src="{b64(p)}" style="{st}"><figcaption>{html.escape(label)}'
            + (' <b>推荐</b>' if rec else '') + '</figcaption></figure>')


rows = []
BG = [('P1 夜玫瑰「血月伪装」 10-16起', 'nightrose', 'samira', 'A', '红月+黑红玫瑰+假面+烛台，最贴「血月伪装」'),
      ('P2 哈妮「万圣魔女」', 'hani', 'liuliu', 'B', '坩埚/扫帚/魔药/南瓜；⚠️坩埚与书上有五芒星纹，若有区域宗教敏感需EDIT去掉'),
      ('P3 露娜「星月魔女」', 'luna', 'frost', 'A', '新月+星图+望远镜+水晶球，蓝紫银'),
      ('P4 阿迪娜「月蚀猎装」 含10-31', 'adina', 'pirate', 'A', '月蚀日冕+十字弩架+幽灵船+大量南瓜灯（万圣正日）')]
rows.append('<h2>一、棋盘背景 540×960（每期1张）</h2>')
for title, k, ref, rec, note in BG:
    rows.append(f'<h3>{html.escape(title)}</h3><p class="note">{html.escape(note)}</p><div class="row">')
    rows.append(card(os.path.join(REF, f'img_Activity_voyage_anniversary_bg_{ref}.png'), f'周年原件 bg_{ref}', w=270))
    for c in 'AB':
        rows.append(card(os.path.join(K, '背景', f'img_Activity_voyage_halloween_bg_{k}_候选{c}.png'), f'候选{c}', rec == c, w=270))
    rows.append('</div>')
ISL = [('start 起始', 'start', 'B'), ('lucky 幸运', 'lucky', 'B'), ('treasure 宝藏', 'treasure', 'A'),
       ('diamond 钻石', 'diamond', 'B'), ('mystery 神秘', 'mystery', 'A')]
rows.append('<h2>二、共用岛屿件 184×224 透明（棋盘格底=透明区）</h2>')
for title, k, rec in ISL:
    rows.append(f'<h3>{title}</h3><div class="row">')
    rows.append(card(os.path.join(REF, f'img_Activity_voyage_anniversary_island_{k}.png'), '周年原件', checker=True, w=184))
    for c in 'AB':
        rows.append(card(os.path.join(K, '岛屿件', f'img_Activity_voyage_halloween_island_{k}_候选{c}.png'), f'候选{c}', rec == c, True, 184))
    rows.append('</div>')
rows.append('<h2>三、大富翁入口图标 124×136 透明</h2><div class="row">')
rows.append(card(os.path.join(REF, 'img_Activity_icon_Monopoly_6.png'), 'Monopoly_6（周年用）', checker=True, w=124))
rows.append(card(os.path.join(REF, 'img_Activity_icon_Monopoly_circus.png'), 'Monopoly_circus（马戏）', checker=True, w=124))
for c in 'AB':
    rows.append(card(os.path.join(K, '入口图标', f'img_Activity_icon_Monopoly_halloween_候选{c}.png'), f'候选{c}', c == 'A', True, 124))
rows.append('</div>')

page = f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>万圣大富翁包装候选</title><style>
:root{{--bg:#16131c;--fg:#eee;--mut:#aaa;--acc:#ff9a2e}}
body{{background:var(--bg);color:var(--fg);font-family:system-ui,"Microsoft YaHei",sans-serif;margin:0;padding:16px;max-width:1200px;margin:auto}}
h1{{font-size:22px}}h2{{border-bottom:1px solid #444;padding-bottom:6px;margin-top:32px}}h3{{margin:18px 0 4px}}
.note{{color:var(--mut);margin:0 0 8px;font-size:13px}}.row{{display:flex;flex-wrap:wrap;gap:14px;align-items:flex-end}}
.cell{{margin:0;padding:8px;border:2px solid #333;border-radius:8px;background:#222}}
.cell img{{display:block;max-width:100%;height:auto}}.cell.rec{{border-color:var(--acc)}}
.chk img{{background:repeating-conic-gradient(#555 0 25%,#777 0 50%) 0 0/16px 16px}}
figcaption{{font-size:13px;margin-top:6px;color:var(--mut)}}figcaption b{{color:var(--acc)}}
</style></head><body><h1>X3 万圣大富翁 4 期包装 · 候选图（2026-10-09）</h1>
<p class="note">左=周年现役原件，右=万圣候选A/B；橙框=推荐。全部为候选，未进客户端、未注册DK。说明见同目录 _目录说明.md。</p>
{''.join(rows)}</body></html>'''
open(os.path.join(K, '预览.html'), 'w', encoding='utf-8').write(page)
print(len(page))
