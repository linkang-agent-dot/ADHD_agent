# -*- coding: utf-8 -*-
"""3735 黑金商店：效果图 v5.2 ↔ 改后实机 并排对比页（单文件 HTML，图片 base64 内嵌）。
左 = 效果图（竖版图_v52），右 = 实机（D:\\X3Rec3735_20261105\\cmp\\rt_*.png，主仓 dev_festival 01f37379e9e + 修复分支叠加，本地服 3080 / 30978）。"""
import base64
import html
import io
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(os.path.dirname(HERE), '专属界面_效果图_20261104', '竖版图_v52')
RT = r'D:\X3Rec3735_20261105\cmp'
OUT = os.path.join(HERE, '3735黑金商店_效果图v52对比实机_20261105.html')
COMMIT = os.environ.get('SHOP_COMMIT', '')


def img(path, w=None, box=None, q=84):
    im = Image.open(path).convert('RGB')
    if im.size != (1080, 1920):
        im = im.resize((1080, 1920), Image.LANCZOS)
    if box:
        im = im.crop(box)
    if w and im.width > w:
        im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, 'JPEG', quality=q)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


M = lambda n: os.path.join(MOCK, n)
R = lambda n: os.path.join(RT, n + '.png')

PAIRS = [
    ('第 3 档「至尊」· 英雄期', M('02_英雄期_选至尊99.png'), R('rt_02_hero_tier3'), '同状态：英雄期选至尊 $99.99'),
    ('第 2 档「豪华」· 船只期', M('04_船只期_选豪华49.png'), R('rt_04_ship_tier2'), '同状态：船只期选豪华 $49.99'),
    ('第 1 档「精选」· 已购态', M('03_船只期_精选已购.png'), R('rt_03_hero_tier1_sold'),
     '效果图是船只期精选已购；本地只在英雄期买过精选（船只期未买），所以实机用英雄期精选已购态，样式同一套代码'),
    ('第 2 档「豪华」· 海妖期（第 1 期）', M('01_海妖期_选豪华49.png'), R('rt_hero_tier2'),
     '第 1 期 106150 要 14 级 + 拥有机甲，本地测试号 30978（10 级）被服务端拦，进不去；右边用英雄期豪华代替，三期同一套代码只换图和数值'),
    ('pl 波兰语 · 至尊', M('02_英雄期_选至尊99.png'), R('rt_pl_hero_tier3'), '看档位牌、招牌、物品名、剩余次数在长语种下是否单行放得下'),
    ('ru 俄语 · 至尊', M('02_英雄期_选至尊99.png'), R('rt_ru_hero_tier3'), '同上'),
]
REGIONS = [
    ('标题 + 倒计时', (0, 0, 1080, 210)),
    ('三格展示龛 + 聚光灯 + 档位牌', (0, 150, 1080, 700)),
    ('展台大宝箱', (200, 600, 880, 1100)),
    ('招牌「额外 +X%」', (150, 1120, 930, 1270)),
    ('奖励面板', (0, 1270, 1080, 1620)),
    ('剩余次数 + 购买按钮', (200, 1580, 880, 1920)),
]
ROWS = [
    ('商店场景底图', '黑金商店场景 s2 + 插入墙面', '同一张底图；展台后墙原是 50px 竖向拉成 270px（柜腿/立柱被拉长），已用 AI 只重画这一段为干净大理石后墙、羽化合回，其余像素与 GUID 不变', '已对齐', '用户 11-06「明显有拉伸、展台背后尽可能干净」⇒ 已改（效果图本身也带这段拉伸，实机比效果图更干净）'),
    ('三格展示龛 / 合盖宝箱', '精选 180 / 豪华 200 / 至尊 220 宽，落在龛内垫台', '同尺寸同落点；未选两格整格压暗', '已对齐', ''),
    ('聚光灯', '两层柔光锥 + 落点亮斑，只照选中格', '原光锥图 0.7 透明度跟选中格走', '基本对齐', '原图是单张光锥，无落点亮斑；要更像可让美术在光锥图底部补亮斑'),
    ('档位牌', '深底 + 金描边（选中 4px 亮金/未选 2px 暗金）+ 选中三角', '同色同线宽同三角', '已对齐', ''),
    ('展台大宝箱', '本期开盖大宝箱 330 宽，底边 y1000', '同（Pack.RoleImg）', '已对齐', ''),
    ('招牌', '黑底金框叠在柜台面板上', '不再自加框，「额外」与数字直接写进底图柜台雕花框、分列顶部花饰两侧', '已对齐', '用户 11-06「这里和框体没融合对」⇒ 改为融进雕花框；并修了露原始 key 的 BUG'),
    ('奖励面板', '标题「本档奖励」+ 5 格 + 格下物品名 + 描边', '标题「奖励预览」+ 6 格一行 + 物品名 + 描边', '已对齐（按用户定）', '用户 11-06：标题用现役「奖励预览」；保留第 6 格「商会赠礼」（Pack.GuildGift 真实内容）'),
    ('剩余购买次数', '按钮上方「剩余购买次数:1」', '同（现役 Text_Pack_Limit），中/波/俄都不压按钮', '已对齐', '第 3 轮曾压到按钮，第 4 轮已改为固定在按钮可见上沿上方'),
    ('已购态', '展台/龛内宝箱/奖励格去色灰，按钮「本期已购」', '展台/龛内宝箱/奖励格去色（现役 GraphicGreyModifier），剩余次数 0，按钮现役「已购买」态', '已对齐', '按钮文字沿用现役「已购买」'),
    ('购买按钮', '金色大按钮 + 积分签', '现役 UIBtnPurchase 克隆放大 1.45', '已对齐', '本地购买到账：BuyGiftAck errCode=0 giftCfgID=3735004 + EndowRewardNtf'),
    ('标题', '「黑五特惠 · 英雄」居中', '「黑五特惠 · 海妖/英雄/船只」居中（新增 Text_BFShop_Title_950~952，16 语按现役词条拼），长语种单行缩字', '已对齐', '用户 11-06：照效果图改；只在该风格读新词条，不动共用的活动名/礼包名'),
    ('倒计时', '深底胶囊「本期剩余 2D 13:40:05」', '居中，时钟图标 + 时间（现役样式）', '已对齐（按用户定）', '用户 11-06：用现役样式'),
    ('底部绿色价格页签', '无', '黑金风格下隐藏', '已对齐', ''),
    ('顶部资源栏 + 底部黑五活动页签', '—', '暂无', '待出图', '用户 11-06 新增：3735 作为黑五狂欢（组 168）的一个页签出现；先出效果图确认再实现'),
    ('登录/每日弹脸小弹窗', '—', '现在弹的是商店整页', '待出图', '用户 11-06 新增：单独小弹窗，点进去到商店；先出效果图确认再实现'),
    ('Fps / GM 角标', '无', 'Editor 调试件', '不影响', '正式包没有'),
]


def main():
    pairs = ''.join(f'''<section class="pair"><h3>{html.escape(t)}</h3><p class="note">{html.escape(n)}</p>
<div class="two"><figure><img src="{img(a, 540)}" alt="效果图"><figcaption>效果图 v5.2</figcaption></figure>
<figure><img src="{img(b, 540)}" alt="实机"><figcaption>改后实机</figcaption></figure></div></section>''' for t, a, b, n in PAIRS)
    a0, b0 = PAIRS[0][1], PAIRS[0][2]
    regions = ''.join(f'''<section class="pair"><h3>{html.escape(t)}</h3><div class="two"><figure><img src="{img(a0, 540, box)}"><figcaption>效果图</figcaption></figure>
<figure><img src="{img(b0, 540, box)}"><figcaption>实机</figcaption></figure></div></section>''' for t, box in REGIONS)
    tr = ''.join(f'<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td><td>{html.escape(c)}</td><td class="{"ok" if d.startswith("已") else "warn"}">{html.escape(d)}</td><td>{html.escape(e)}</td></tr>' for a, b, c, d, e in ROWS)
    hud = img(R('rt_00_hud'), 360)
    page = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>3735 黑金商店对比</title>
<style>
:root{{--bg:#14110d;--fg:#f1e6cf;--mut:#b7a888;--card:#1f1913;--line:#4a3a22;--gold:#e8c26a;--ok:#7fd18b;--warn:#f0b35a}}
@media (prefers-color-scheme: light){{:root:not([data-theme="dark"]){{--bg:#f6f1e7;--fg:#211b12;--mut:#6a5d45;--card:#fff;--line:#e2d6bd;--gold:#9a6b12;--ok:#2f7d3a;--warn:#a5600a}}}}
:root[data-theme="dark"]{{--bg:#14110d;--fg:#f1e6cf;--mut:#b7a888;--card:#1f1913;--line:#4a3a22;--gold:#e8c26a;--ok:#7fd18b;--warn:#f0b35a}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 -apple-system,"Microsoft YaHei",sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:20px 16px 60px}} h1{{font-size:22px;margin:0 0 6px}} h2{{color:var(--gold);font-size:18px;margin:26px 0 10px}} h3{{font-size:16px;margin:0 0 4px}}
.lead,.note{{color:var(--mut);margin:0 0 10px}} .pair{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px;margin:0 0 14px}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:10px}} figure{{margin:0}} figure img{{width:100%;border-radius:8px;display:block}} figcaption{{color:var(--mut);font-size:13px;text-align:center;padding-top:4px}}
table{{border-collapse:collapse;width:100%;font-size:14px;background:var(--card)}} th,td{{border-bottom:1px solid var(--line);padding:8px;text-align:left;vertical-align:top}}
td.ok{{color:var(--ok);white-space:nowrap}} td.warn{{color:var(--warn);white-space:nowrap}} .wrap{{overflow-x:auto}} .hud{{display:flex;gap:14px;align-items:flex-start}} .hud img{{width:220px;border-radius:8px}}
</style></head><body><main>
<h1>3735 黑五特惠 · 黑金商店：效果图 v5.2 ↔ 改后实机</h1>
<p class="lead">左边效果图、右边改后实机，同状态同区域。实机环境：共享主仓 dev_festival 01f37379e9e + 修复分支 fix/3735-shop-sign-tag-df-20261105{(' @' + COMMIT) if COMMIT else ''} 临时叠加，本地服 3080 / 玩家 30978。未对齐项在表里逐条写原因和补法。</p>
<h2>差异清单</h2><div class="wrap"><table><tr><th>区域</th><th>效果图</th><th>实机（改后）</th><th>结论</th><th>原因 / 补法</th></tr>{tr}</table></div>
<h2>整页对照</h2>{pairs}
<h2>分区域对照（英雄期 · 至尊）</h2>{regions}
<h2>HUD 入口（实机）</h2><section class="pair hud"><img src="{hud}" alt="HUD"><p class="note">主界面左侧活动区的特惠宝箱图标（Pack.Head 124×136），带倒计时；点开即上面的黑金商店。效果图未单独出 HUD 页。</p></section>
</main></body></html>'''
    open(OUT, 'w', encoding='utf-8').write(page)
    print(OUT, round(os.path.getsize(OUT) / 1e6, 2), 'MB')


if __name__ == '__main__':
    main()
