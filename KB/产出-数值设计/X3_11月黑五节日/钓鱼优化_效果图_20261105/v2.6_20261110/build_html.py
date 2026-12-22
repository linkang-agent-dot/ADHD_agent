"""v2.6 单文件自包含 HTML：排行榜入口照 X3 现役格式（附参照裁片）+ 竖向收集目标。
用法：python -X utf8 build_html.py → 钓鱼3749_界面效果图_v2.6_20261110.html
"""
import base64
import io
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
DST = os.path.join(HERE, '钓鱼3749_界面效果图_v2.6_20261110.html')


def b64(path, fmt='JPEG'):
    im = Image.open(path)
    buf = io.BytesIO()
    if fmt == 'JPEG':
        im.convert('RGB').save(buf, 'JPEG', quality=86, optimize=True)
        return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()
    im.save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def fig(name, cap):
    return f'<figure><img alt="{cap}" src="{b64(os.path.join(OUT, name + ".png"))}"><figcaption>{cap}</figcaption></figure>'


# 11-10 自动钓鱼改「跳过动画」（只改开关文字、不再连续钓），原「自动钓鱼进行中」画面作废不放
pages = [('主界面待机', 'v26_01_主界面待机')]
cards = ''.join(f'''<section class="card"><h2>{t}</h2>
<div class="grid">{fig(k + '_无批注', '无批注')}{fig(k, '带批注')}</div></section>''' for t, k in pages)

html = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>钓鱼界面效果图 v2.6 定稿</title>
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
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;margin:12px 0 0}}
figure{{margin:0}} img{{width:100%;height:auto;border-radius:8px;border:1px solid var(--line);display:block}}
.board img{{background:repeating-conic-gradient(#bbb 0 25%,#eee 0 50%) 0 0/20px 20px}}
figcaption{{color:var(--muted);font-size:13px;text-align:center;margin-top:4px}}
</style></head><body><main>
<h1>钓鱼大师 3749 · 界面效果图 v2.6 定稿</h1>
<p class="lead">2026-11-10 · 用户对 v2.5：「排行榜能不能按X3之前得格式来，奖励只用展示第一个就行，新增一个文本是每日排名」。竖排收集目标、右下礼包列、底部操作条同 v2.5。只出图，代码等确认后再动。</p>
<div class="box"><b>定稿（11-10 用户通过）</b>：用户原话「世界排名放每日排名前面，其他没问题了」→ 两个入口顺序调换：<b>世界排名（总榜）在前，每日排名在后</b>；又按用户「排行界面也可以删掉…保留一个图鉴」<b>去掉底部「排行」页签</b>（主界面原排行榜奖杯钮也不显示），排行只从顶部两个入口进；最高档竿「自动钓鱼」改为「跳过动画」开关（现役开关只改字，不另出图），原「自动钓鱼进行中」画面作废；其余同 v2.6 初稿。</div>
<div class="box"><b>v2.6 相对 v2.5 改了什么</b><ul>
<li><b>排行榜入口照 X3 现役格式</b>：领奖台圆钮（2·1·3）+ 下方榜名 + 右侧半透明奖励条，结构和奖励条照抄<b>马戏福箱</b>「世界排名 / 海域排名」行，领奖台圆钮用<b>万圣老虎机</b>实机（1080 宽高清）裁片，<b>万圣福箱 H5</b> 同格式佐证（下方参照图）。</li>
<li><b>奖励只展示第 1 名的一个格子</b>：每日排名 = 第 1 名的灰鲸潜航号；世界排名（总榜）= 第 1 名的钓鱼俱乐部岛屿皮肤。格子是道具格 + 右下数量（ItemUnitView），底框和图标都是道具表配的现役图。</li>
<li><b>新文案「每日排名」</b>：日榜入口标题，已新增 Text key（16 语言，已推 !5327）；总榜沿用现有「世界排名」文案。</li>
</ul></div>
<section class="card"><h2>参照：X3 现役活动的排行榜入口（实机截图）</h2>
<div class="grid">{fig('v26_00_参照_现役排行榜入口', '马戏福箱 / 万圣老虎机 / 万圣福箱 H5')}</div></section>
{cards}
</main></body></html>'''
open(DST, 'w', encoding='utf-8').write(html)
print(DST, round(os.path.getsize(DST) / 1024), 'KB')
