# -*- coding: utf-8 -*-
"""黑五集卡册 预览.html（单文件，图片 base64 内嵌）。左=现役「大收藏家」卡面，右=黑五样卡 A/B。
卡面同时给「卡框内」效果：套现役卡框 DK_img_card_v2_frame（glassdome_transparent 280x256）。"""
import base64, os, html, io, glob
from PIL import Image
K = r'C:\ADHD_agent\KB\产出-本地化与美术\X3\黑五集卡册_20261019'
REF = os.path.join(K, '_参考原件')
S = os.path.join(K, '样卡')


def b64img(im):
    bio = io.BytesIO(); im.save(bio, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(bio.getvalue()).decode()


def framed(p):
    """卡面放进玻璃罩卡框里（只做预览示意，按卡框内腔居中）。"""
    fr = Image.open(os.path.join(REF, 'glassdome_transparent.png')).convert('RGBA')
    im = Image.open(p).convert('RGBA').resize((150, 150), Image.LANCZOS)
    c = Image.new('RGBA', fr.size, (0, 0, 0, 0))
    c.alpha_composite(im, ((fr.width - 150) // 2, 40))
    c.alpha_composite(fr)
    return c


def card(im_or_path, label, rec=False, w=None, chk=True):
    im = Image.open(im_or_path) if isinstance(im_or_path, str) else im_or_path
    st = f'width:{w}px' if w else ''
    cls = 'cell' + (' rec' if rec else '') + (' chk' if chk else '')
    return (f'<figure class="{cls}"><img src="{b64img(im)}" style="{st}" alt="{html.escape(label)}"><figcaption>{html.escape(label)}'
            + (' <b>推荐</b>' if rec else '') + '</figcaption></figure>')


GROUPS = [
 ('组1 丰收晚宴（感恩节）', [('bf_harvest_1', '南瓜派 3★'), ('bf_harvest_8', '金烤火鸡大餐盘 4★')], 'img_card_v2_harvest_1.png'),
 ('组2 黑五集市（购物）', [('bf_market_1', '缎带礼盒 3★'), ('bf_market_8', '金色购物车摆件 4★')], 'img_card_v2_antique_1.png'),
 ('组3 巡航宝藏（大富翁）', [('bf_voyage_2', '黄铜罗盘 3★'), ('bf_voyage_9', '黄金船首像 5★')], 'img_card_v2_theme_pirate_treasure.png'),
 ('组4 月下猎场（艾琳娜）', [('bf_moonhunt_2', '皮革箭袋 3★'), ('bf_moonhunt_9', '银月长弓 5★')], 'img_card_v2_angling_1.png'),
 ('组5 深海垂钓（钓鱼 / 海妖）', [('bf_angling_2', '彩羽鱼漂 3★'), ('bf_angling_9', '三叉戟 5★')], 'img_card_v2_angling_9.png'),
 ('组6 星夜秘术（星璃）', [('bf_arcane_1', '星砂沙漏 3★'), ('bf_arcane_9', '黄金老虎机摆件 5★')], 'img_card_v2_antique_5.png'),
]
REC, NOTE = {}, {}
try:
    exec(open(os.path.join(K, '_生成脚本', 'rec.py'), encoding='utf-8').read())
except FileNotFoundError:
    pass

rows = ['<h2>一、样卡（每组 2 张 × A/B 两版，256×256 透明）</h2>']
for title, items, ref in GROUPS:
    rows.append(f'<h3>{html.escape(title)}</h3><p class="note">{html.escape(NOTE.get(title[:3], ""))}</p><div class="row">')
    rows.append(card(os.path.join(REF, ref), '现役「大收藏家」卡面', w=160))
    for n, lab in items:
        for c in 'AB':
            p = os.path.join(S, f'{n}_{c}.png')
            if os.path.exists(p):
                rows.append(card(p, f'{lab} · {c}', REC.get(n) == c, 160))
    rows.append('</div>')

rows.append('<h2>二、放进现役卡框看（DK_img_card_v2_frame 玻璃罩，示意）</h2><div class="row">')
rows.append(card(framed(os.path.join(REF, 'img_card_v2_antique_1.png')), '现役 antique_1', w=180, chk=False))
for title, items, ref in GROUPS:
    for n, lab in items:
        p = os.path.join(S, f'{n}_A.png')
        if os.path.exists(p):
            rows.append(card(framed(p), lab, w=180, chk=False))
rows.append('</div>')

# 小尺寸可读性：96px
ims = [os.path.join(REF, 'img_card_v2_antique_1.png'), os.path.join(REF, 'img_card_v2_harvest_9.png')] + sorted(glob.glob(os.path.join(S, 'bf_*_A.png')))
sheet = Image.new('RGBA', (len(ims) * 104 + 8, 112), (40, 42, 52, 255))
for i, p in enumerate(ims):
    sheet.alpha_composite(Image.open(p).convert('RGBA').resize((96, 96), Image.LANCZOS), (8 + i * 104, 8))
rows.append('<h2>三、小尺寸可读性（96px，前两张是现役件）</h2><div class="row">' + card(sheet, '96px 并排', chk=False) + '</div>')

page = f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>黑五集卡册样卡</title><style>
:root{{--bg:#15171f;--fg:#eee;--mut:#aab;--acc:#ffb347;--card:#21242f;--line:#3a3d4a}}
body{{background:var(--bg);color:var(--fg);font-family:system-ui,"Microsoft YaHei",sans-serif;margin:0 auto;padding:16px;max-width:1200px}}
h1{{font-size:22px}}h2{{border-bottom:1px solid var(--line);padding-bottom:6px;margin-top:32px}}h3{{margin:18px 0 4px}}
.note{{color:var(--mut);margin:0 0 8px;font-size:13px}}.row{{display:flex;flex-wrap:wrap;gap:12px;align-items:flex-end}}
.cell{{margin:0;padding:8px;border:2px solid var(--line);border-radius:8px;background:var(--card);max-width:100%;overflow:auto}}
.cell img{{display:block;max-width:100%;height:auto}}.cell.rec{{border-color:var(--acc)}}
.chk img{{background:repeating-conic-gradient(#555 0 25%,#777 0 50%) 0 0/16px 16px}}
figcaption{{font-size:13px;margin-top:6px;color:var(--mut)}}figcaption b{{color:var(--acc)}}
</style></head><body><h1>X3 黑五节日集卡册 · 样卡（2026-10-19）</h1>
<p class="note">用来定画风：左 = 现役常驻册「大收藏家」卡面，右 = 黑五样卡。棋盘格 = 透明区。全部为候选，未进客户端、未注册 DK。说明见同目录 _目录说明.md。</p>
{''.join(rows)}</body></html>'''
open(os.path.join(K, '预览.html'), 'w', encoding='utf-8').write(page)
print(len(page))
