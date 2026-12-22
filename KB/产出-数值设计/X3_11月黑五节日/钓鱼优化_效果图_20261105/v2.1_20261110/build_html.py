"""v2.1 单文件自包含 HTML：先列本轮 4 条反馈怎么改，再放 4 张改过的图；02 鱼竿购买 / 04 出鱼入篓 本轮没改，沿用 v2。
用法：python -X utf8 build_html.py → 钓鱼3749_界面效果图_v2.1_20261110.html
"""
import base64
import io
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
V2OUT = os.path.join(os.path.dirname(HERE), 'v2_20261109', 'out')
DST = os.path.join(HERE, '钓鱼3749_界面效果图_v2.1_20261110.html')

CHANGES = [
    ('① 道具数量', '底部鱼饵、海螺改成道具格 + 右下角数量（现役 ItemUnitView，同福箱 / 大富翁额外奖励那排），不再用「x29」文字。底框和图标都是道具表配的现役图（鱼饵紫框、海螺金框）。'),
    ('② ×5 / ×10', '改成大富翁「航海之路」现役的黄色倍数按钮（原「X2」），放在「开始钓鱼」右边；点一下切 X1 → X5 → X10，没买对应鱼竿的档位点了提示去买竿。最高档竿的「自动」也照大富翁放在开钓按钮左边；自动进行中倍数按钮置灰（每次固定 1 条）。'),
    ('③ 鱼饵下面那个道具', '是<b>海螺</b>（指定鱼道具）。点它打开选鱼窗，花 1 个海螺，下一竿第一条必出你选的那种鱼，用来补本轮目标鱼或今日目标里缺的那种。作用明确，所以保留，格子下面加了小字「选鱼」让玩家看得懂。'),
    ('④ 右上两块挡竿', '「今日目标」和「本轮目标鱼」合成一条、缩小，挪到顶栏下、倒计时右边（底边 y≈178，竿尖在 y≈195）。钓竿、钓线、浮漂完整露出。只剩幽蓝深渊一个渔场，原来的换渔场按钮（⇄）去掉。'),
]

PAGES = [
    ('v21_01_主界面待机', OUT, '主界面待机（本轮改）', '① ② ③ ④'),
    ('v21_03_自动钓鱼进行中', OUT, '自动钓鱼进行中（本轮改）', '② ④'),
    ('v21_05_收到物品_手动单条', OUT, '收到物品 · 手动单条（底部条跟着改）', '①'),
    ('v21_06_自动钓鱼汇总结果', OUT, '自动钓鱼停下后的汇总（底部条跟着改）', '①'),
    ('v2_02_鱼竿购买_组合礼包', V2OUT, '鱼竿购买（沿用 v2，本轮未改）', ''),
    ('v2_04_出鱼入篓_手动', V2OUT, '出鱼 → 入篓（沿用 v2，本轮未改）', ''),
]


def b64(path):
    im = Image.open(path).convert('RGB')
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=86, optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


changes = ''.join(f'<li><b>{t}</b>：{d}</li>' for t, d in CHANGES)
cards = []
for key, d, title, tag in PAGES:
    a = b64(os.path.join(d, key + '.png'))
    c = b64(os.path.join(d, key + '_无批注.png'))
    cards.append(f'''<section class="card">
  <header><h2>{title}</h2><span class="sec">{tag}</span></header>
  <div class="pair">
    <figure><img alt="{title}（带批注）" src="data:image/jpeg;base64,{a}"><figcaption>带批注</figcaption></figure>
    <figure><img alt="{title}（无批注）" src="data:image/jpeg;base64,{c}"><figcaption>无批注</figcaption></figure>
  </div>
</section>''')

html = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>钓鱼界面效果图 v2.1</title>
<style>
:root{{--bg:#f6f3ee;--fg:#2a2420;--muted:#6d6259;--card:#fff;--line:#e3dbd0;--accent:#b8321f}}
@media (prefers-color-scheme: dark){{:root:not([data-theme="light"]){{--bg:#1b1917;--fg:#ece6de;--muted:#a99f94;--card:#262320;--line:#3a3530;--accent:#e2735f}}}}
:root[data-theme="dark"]{{--bg:#1b1917;--fg:#ece6de;--muted:#a99f94;--card:#262320;--line:#3a3530;--accent:#e2735f}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",system-ui,sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:24px 16px 48px}}
h1{{font-size:24px;margin:0 0 6px}} .lead{{color:var(--muted);margin:0 0 16px}}
.box{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin-bottom:22px}}
.box ul{{margin:6px 0 0;padding-left:20px}} .box li{{margin:6px 0}} .box b{{color:var(--accent)}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin-bottom:22px}}
.card header{{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}} .card h2{{font-size:19px;margin:0}}
.sec{{color:var(--accent);font-weight:600}}
.pair{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin:12px 0 0}}
figure{{margin:0}} img{{width:100%;height:auto;border-radius:8px;border:1px solid var(--line);display:block}}
figcaption{{color:var(--muted);font-size:13px;text-align:center;margin-top:4px}}
</style></head><body><main>
<h1>钓鱼大师 3749 · 界面效果图 v2.1</h1>
<p class="lead">2026-11-10 · 按用户对 v2 的 4 条反馈改。只出图，代码等效果图确认后再跟。</p>
<div class="box"><b>本轮改了什么</b><ul>{changes}</ul></div>
<div class="box">素材都用现役：倍数 / 自动按钮 = 大富翁实机截图裁片；道具格 = 道具表配的现役底框与图标；目标横条 = 现役「今日目标」面板九宫格拉伸 + 市集鱼卡。现役没有截图的新组合用<b>黄框「拼装」</b>标出。数值都是占位。</div>
{''.join(cards)}
</main></body></html>'''
open(DST, 'w', encoding='utf-8').write(html)
print(DST, round(os.path.getsize(DST) / 1024), 'KB')
