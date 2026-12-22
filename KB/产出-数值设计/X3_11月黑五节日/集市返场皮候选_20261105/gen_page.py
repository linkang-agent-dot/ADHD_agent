# -*- coding: utf-8 -*-
# 生成 黑五集市返场皮候选 对比页（单文件，图片内嵌）。python gen_page.py
import base64, io, os, html
from PIL import Image
CARD = r'C:\x3-project\client\Assets\Res\UI\Spirits\Role\HeroCard'
OUT = os.path.dirname(os.path.abspath(__file__))
RICH = 813; PART = 12126; RICH9 = 1335


def img(code):
    im = Image.open(os.path.join(CARD, 'Role_C_%s.png' % code)).convert('RGBA')
    bg = Image.new('RGB', im.size, (245, 241, 234)); bg.paste(im, mask=im)
    b = io.BytesIO(); bg.resize((204, 279)).save(b, 'JPEG', quality=86)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


# (标记, 名字, 皮肤ID, 道具ID, 卡图, 品质/属性, 投放来源, 上次投放, 全服拥有人数, 大户中拥有, 主题, 价位, 备注)
P = [
    ('P1 艾琳娜（月下猎手 / 月神）', [
        ('首选', '夜行机车·艾琳娜', 104701, 5304701, '47_Skin01', '史诗 · 猎人攻击+50%',
         '武道挑战重返-艾琳娜 $39.99 礼包 19188（常驻）；返场商店 1335（竞拍徽记×1200）',
         '常驻在售；2026-08-21 首发，数仓最近一次获得在 11-04', 99, 66,
         '黑色皮夹克夜骑造型，和「黑五」、夜色都搭；本期英雄', '史诗档，照万圣先例定 9000', ''),
        ('备选', '鎏金纪年·凌霜', 104302, 5304302, '43_Skin02', '传说 · 斗士攻击+100%',
         '周年福箱池 1 核心大奖（W1-W2）', '2026-08~09（周年），数仓最近一次获得在 10-02', 61, 37,
         '黑金晚礼服配香槟，最贴黑五的奢华夜宴；不是本期英雄', '传说档，12000 合适',
         '它是周年至尊皮的进阶底皮；至尊的进阶材料只在周年排行榜发，返场不影响至尊的稀缺'),
    ]),
    ('P2 克里斯塔尔（包厢里的邀约 / 黑天鹅）', [
        ('首选', '魅影魔术师·琥珀', 100901, 5300901, '9_Skin01', '限定 · 猎人防御+150%',
         '马戏福箱核心大奖', '2026-07-31~08（马戏），数仓最近一次获得在 08-31', 42, 18,
         '紫色礼帽夜场秀，贴「包厢」的夜场主题；不是本期英雄', '传说/限定档，12000 合适',
         '克里斯塔尔没有合适的老皮，按玩家画像选'),
        ('备选', '赛博街头·克里斯塔尔', 100801, 530592, '8_Skin01', '无框 · 射手攻击+30%',
         '大转盘-克里斯塔尔一期（开服节奏）；返场商店 1335', '开服节奏常驻，数仓最近一次获得在 10-28', 19, 9,
         '霓虹街头风，主题一般；本期英雄', '低于史诗档，9000 也偏贵，价格要用户定',
         '同档的军装礼服 530593（全服 16 人，大户 11 人）风格更不搭'),
    ]),
    ('P3 爱莉希雅（秋林宁芙 / 丰收的庭院）', [
        ('首选', '执教之礼·爱莉希雅', 104003, 5304003, '40_Skin03', '史诗 · 斗士攻击+50%',
         '武道挑战重返-爱莉希雅 $39.99 礼包 19198（常驻）；返场商店 1335',
         '常驻在售；2026-08-28 首发，数仓最近一次获得在 11-05', 71, 45,
         '职场西装，和秋日丰收无关，胜在拥有率低；本期英雄', '史诗档，9000', ''),
        ('备选', '十字猎人·爱莉希雅', 104002, 5304002, '40_Skin02', '史诗 · 斗士攻击+50%',
         '武道挑战-爱莉希雅 $39.99 礼包 19161 + 老服返场 W1/W2/W4；返场商店 1335',
         '常驻在售；2026-08-06 首发，数仓最近一次获得在 11-05', 450, 172,
         '白银圣骑造型，主题一般；本期英雄', '史诗档，9000', '21% 的大户已经有了，会买的人少'),
    ]),
    ('P4 星璃（星夜女巫 / 月下梳妆）', [
        ('首选', '黑白女仆·星璃', 104402, 5304402, '44_Skin02', '史诗 · 射手攻击+50%',
         '武道挑战重返-星璃 $39.99 礼包 19203（常驻）；返场商店 1335',
         '常驻在售；2026-08-22 首发，数仓最近一次获得在 11-05', 54, 33,
         '黑白女仆装，和女巫主题关系不大；拥有率低；本期英雄', '史诗档，9000', ''),
        ('备选', '烈焰礼服·星璃', 104401, 5304401, '44_Skin01', '史诗 · 射手攻击+50%',
         '武道挑战-星璃 $39.99 礼包 19166 + 老服返场 W1/W2/W4；返场商店 1335',
         '常驻在售；2026-08-06 首发，数仓最近一次获得在 11-05', 431, 193,
         '红色晚礼服，贴黑五夜宴；本期英雄', '史诗档，9000', '24% 的大户已经有了'),
        ('画像备选', '永恒誓约·赛米拉', 101702, 5301702, '17_Skin02', '传说 · 射手攻击+100%',
         '26 情人节抽奖排名第 1~20 名；返场商店 1335（竞拍徽记×1500）',
         '2026-02（情人节），数仓最近一次获得在 10-31', 62, 27,
         '白色婚纱，和黑五、秋季都不搭；不是本期英雄', '传说档，12000 合适', '只在要保留 12000 传说档时考虑'),
    ]),
]
EXCL = [
    ('月下猎手 / 月神阿尔忒弥斯 / 月下私语·艾琳娜（104702~104704）', '本期福箱至尊线和私密皮，已在黑五投放'),
    ('星夜女巫 / 魔法女神赫卡忒 / 星夜私语·星璃（104403~104405）', '本期黑五新皮'),
    ('黑天鹅·克里斯塔尔 100803、秋林宁芙·爱莉希雅 104004', '本期皮肤阶梯礼包在卖'),
    ('狼魂之主·艾琳娜 10471、仙女教母·克里斯塔尔 10081', '晋升技能皮（带专属技能），$39.99 常驻礼包在卖，不属于外显档'),
    ('红宝石女帝·克里斯塔尔 100804', '觉醒皮肤礼包 19388（$39.99）还在投放节奏里，数仓 0 人拥有'),
    ('足球宝贝·爱莉希雅 104001', '万圣弹弹乐商店刚返场过（ShopItemCfg 1722011）'),
    ('海誓山盟·星璃 104490', '海誓系统专属奖励'),
    ('青金石祭司·克利欧佩特拉 102303、赤金凤羽·维丹蒂亚 105603', '觉醒排行榜后续期次的奖励，榜已先配好；返场会抢它的头奖'),
    ('糖杖小红帽·弗莱彻 103001', '圣诞主题，紧挨着圣诞节'),
]

cards = []
for title, cs in P:
    cells = []
    for tag, name, sid, iid, code, q, src, last, own, rich, theme, price, note in cs:
        pct = rich * 100.0 / RICH
        cls = 'pick' if tag == '首选' else ''
        nt = f'<dt>备注</dt><dd>{html.escape(note)}</dd>' if note else ''
        cells.append(
            f'<div class="c {cls}"><img src="{img(code)}" alt="{html.escape(name)}"><div class="b">'
            f'<span class="tag">{tag}</span><h3>{html.escape(name)}</h3><div class="id">皮肤 {sid} · 道具 {iid}</div>'
            f'<dl><dt>品质</dt><dd>{q}</dd><dt>投放过</dt><dd>{html.escape(src)}</dd><dt>上次投放</dt><dd>{last}</dd>'
            f'<dt>拥有率</dt><dd><b>{pct:.1f}%</b> 的大户已有（{rich}/{RICH}）· 全服 {own} 人</dd>'
            f'<dt>主题</dt><dd>{html.escape(theme)}</dd><dt>价位</dt><dd>{price}</dd>{nt}</dl></div></div>')
    cards.append(f'<section><h2>{title}</h2><div class="row">{"".join(cells)}</div></section>')
ex = ''.join(f'<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td></tr>' for a, b in EXCL)

CSS = '''
:root{--bg:#faf8f4;--fg:#222;--mut:#666;--card:#fff;--line:#e4ddd2;--acc:#a8741a;--pick:#fff7e6}
@media (prefers-color-scheme:dark){:root{--bg:#1b1a18;--fg:#eee;--mut:#aaa;--card:#26241f;--line:#3a362e;--acc:#e0b05a;--pick:#2f2a1e}}
body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif}
main{max-width:1180px;margin:0 auto;padding:24px 16px 60px}h1{font-size:22px;margin:0 0 6px}
.sum{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--acc);padding:12px 16px;margin:14px 0 22px}
.sum li{margin:3px 0}h2{font-size:17px;margin:26px 0 10px}
.row{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:14px}
.c{display:flex;gap:12px;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px}
.c.pick{background:var(--pick);border-color:var(--acc)}.c img{width:120px;height:164px;object-fit:cover;border-radius:6px;flex:none}
.tag{font-size:12px;color:var(--acc);font-weight:600}h3{margin:2px 0;font-size:16px}.id{color:var(--mut);font-size:12px}
dl{display:grid;grid-template-columns:56px 1fr;gap:2px 8px;margin:6px 0 0;font-size:12.5px}dt{color:var(--mut)}dd{margin:0}
table{border-collapse:collapse;width:100%;background:var(--card);font-size:13px}td,th{border:1px solid var(--line);padding:6px 8px;text-align:left}
.note{color:var(--mut);font-size:12.5px}@media(max-width:420px){.row{grid-template-columns:1fr}.c{flex-direction:column}.c img{width:100%;height:auto}}
'''
page = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>黑五集市返场皮候选</title><style>{CSS}</style></head><body><main>
<h1>黑五大富翁集市第 12 档 · 返场皮候选</h1>
<div class="note">2026-11-05 · 对应审查报告第 16 条：四期集市第 12 档（135812 / 135912 / 136012 / 136112）现在都是万圣 P1 的红绸剑姬·阿米娜 530202，价格 1202×12000，限购 1。本页只出方案，不改配置。</div>
<div class="sum"><b>结论</b><ul>
<li>四位英雄都没有传说档的老皮，本期英雄能选的只有史诗档（武道挑战皮）或更低档。<b>建议照万圣 P2~P4 的换法（7f085323529），选本期英雄的史诗皮，价格按万圣 10-19 的用户口径降到 9000</b>。12000 是当初给传说档阿米娜定的价。</li>
<li>推荐：P1 夜行机车·艾琳娜；P2 魅影魔术师·琥珀（克里斯塔尔没有合适的老皮，按画像选传说档，保持 12000）；P3 执教之礼·爱莉希雅；P4 黑白女仆·星璃。</li>
<li>首选都挑大户里拥有率低的，只有 2~8% 的大户已经有了。同英雄的十字猎人、烈焰礼服已有 21~24% 的大户拥有，会买的人少。</li>
<li>武道皮常驻有 $39.99 礼包在卖，集市用代币卖 9000 等于给了一条更便宜的路。万圣的露娜、阿迪娜也是这样，先例已经接受。</li>
</ul></div>
{"".join(cards)}
<h2>已排除</h2><table><tr><th>皮肤</th><th>原因</th></tr>{ex}</table>
<h2>口径</h2><div class="note">
<p><b>拥有率</b>：数仓 v1090.ods_user_asset，asset_id = Item_&lt;道具ID&gt;，change_type='1'（获得过就算拥有，外显是永久的），2026-11-05 跑数。<b>大户</b> = 万圣期间（2026-10-16~11-05）累计获得 1202 航海代币 ≥12000 的玩家，共 {RICH} 人，这批人才买得起这一档。同期获得过 1202 的玩家共 {PART:,} 人，获得 ≥9000 的有 {RICH9:,} 人。分母没有用英雄拥有人数，因为数仓里没有英雄本体的资产记录。</p>
<p><b>配置</b>：origin/dev_festival（2026-11-05）的 Item / HeroSkin / ActvExchange / Reward / Pack / ShopItemCfg 表。品质按 HeroSkin.PropNum 和卡框判断：50% 为史诗，100% 为传说，150% 为至尊或限定。</p>
<p><b>价格先例</b>：万圣 135412 / 135512 / 135612 换成本期英雄的史诗皮，价格从 12000 改为 9000（df 现值 9000）。</p>
<p><b>卡图</b>：client/Assets/Res/UI/Spirits/Role/HeroCard/Role_C_*.png（来自 HeroSkin.DK_HeroCard）。</p></div>
</main></body></html>'''
open(os.path.join(OUT, '黑五集市返场皮候选_20261105.html'), 'w', encoding='utf-8').write(page)
print('ok', len(page))
