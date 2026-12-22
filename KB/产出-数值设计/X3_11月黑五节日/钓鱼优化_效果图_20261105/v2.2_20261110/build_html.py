"""v2.2 单文件自包含 HTML：先列本轮 4 条反馈怎么改，再 A/B 并排对比（无批注），最后放带批注版。
用法：python -X utf8 build_html.py → 钓鱼3749_界面效果图_v2.2_20261110.html
"""
import base64
import io
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
DST = os.path.join(HERE, '钓鱼3749_界面效果图_v2.2_20261110.html')

CHANGES = [
    ('① 倍数按钮', '缩小一号（高 54，开始钓鱼按钮高 82），作为辅助按钮贴在开钓按钮右边。'),
    ('② 鱼饵 / 选鱼', '照老活动现役做法（实机截图）：大富翁的骰子、福箱的钥匙，持有数都只在<b>顶栏资源位</b>；大富翁每次消耗写在主按钮第二行「图标 + 1」。'
     '所以鱼饵持有数就看顶栏（现役钓鱼顶栏本来就有「29 +」），每竿消耗写在开始钓鱼按钮第二行「鱼饵 1」，切 X5 / X10 变 5 / 10。'
     '海螺「选鱼」用大富翁右侧的特殊道具按钮样式（暗底圆 + 道具 + 右上红色数量角标），换成海螺图标，放在开钓按钮右上方。原来那排道具格去掉。'),
    ('③ 标题', '左上加「钓鱼大师」，照大富翁「航海之路」标题样式；倒计时挪到标题下面；不加描述文字。'),
    ('④ 目标 / 等级摆法 A~D（请挑）', '<b>A</b> 横条缩小放标题右边；<b>B</b> 竖版等级+目标都在竿尖右侧；'
     '<b>C【推荐】</b> 等级做成细条放倒计时右边，目标鱼 3 格竖排在右侧竿尖外；<b>D</b> 等级同 C，目标鱼 3 格贴在鱼篓右边。四版竿 / 线 / 浮漂都完整露出。'
     '<br>推荐 C 的理由：竿、线、浮漂周围完全空出来；左上「标题 / 倒计时 / 等级」一组信息集中；右侧目标列不和底部按钮、鱼篓抢位置。'
     'D 的「入篓旁边打勾」反馈最直接，但要等「出鱼入篓」动画做出来才有这个效果（现在收线后直接弹结果，自动钓鱼也跳过动画），底部也更挤；入篓动画落地后可以再换成 D。'),
]

PAIRS = [('主界面待机', 'v22_01'), ('自动钓鱼进行中', 'v22_03')]


def b64(name):
    im = Image.open(os.path.join(OUT, name + '.png')).convert('RGB')
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=86, optimize=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


def fig(name, cap):
    return f'<figure><img alt="{cap}" src="{b64(name)}"><figcaption>{cap}</figcaption></figure>'


changes = ''.join(f'<li><b>{t}</b>：{d}</li>' for t, d in CHANGES)
CAP = {'A': 'A 横条缩小放顶部', 'B': 'B 竖版放竿右侧', 'C': 'C【推荐】等级顶部细条 + 目标右侧竖排', 'D': 'D 等级顶部 + 目标贴鱼篓'}
cmp_cards = ''.join(f'''<section class="card"><header><h2>{t} · A~D 对比（无批注）</h2></header>
<div class="quad">{''.join(fig(f'{k}{v}_{t}_无批注', CAP[v]) for v in 'ABCD')}</div></section>''' for t, k in PAIRS)
note_cards = ''.join(f'''<section class="card"><header><h2>{t} · 带批注</h2></header>
<div class="quad">{''.join(fig(f'{k}{v}_{t}', CAP[v]) for v in 'ABCD')}</div></section>''' for t, k in PAIRS)

html = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>钓鱼界面效果图 v2.2</title>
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
.card h2{{font-size:19px;margin:0}}
.pair{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin:12px 0 0}}
.quad{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin:12px 0 0}}
figure{{margin:0}} img{{width:100%;height:auto;border-radius:8px;border:1px solid var(--line);display:block}}
figcaption{{color:var(--muted);font-size:13px;text-align:center;margin-top:4px}}
</style></head><body><main>
<h1>钓鱼大师 3749 · 界面效果图 v2.2</h1>
<p class="lead">2026-11-10 · 按用户对 v2.1 的 4 条反馈改；目标 / 等级摆法出 A~D 四版请挑（推荐 C）。只出图，代码等确认后再动。</p>
<div class="box"><b>本轮改了什么</b><ul>{changes}</ul></div>
<div class="box">素材：倍数 / 自动 / 选鱼按钮 = 大富翁实机截图裁片；鱼饵、海螺图标 = 道具表配的现役图；开钓按钮、目标面板、页签 = 钓鱼实机帧。黄框「拼装」= 现役没有截图的新组合。顶栏条左边的「钓鱼大师」是活动组名（同大富翁顶栏「周年巡航」），和新加的页面标题同名。结果页、鱼竿购买、出鱼入篓本轮没改，见 v2.1。</div>
{cmp_cards}{note_cards}
</main></body></html>'''
open(DST, 'w', encoding='utf-8').write(html)
print(DST, round(os.path.getsize(DST) / 1024), 'KB')
