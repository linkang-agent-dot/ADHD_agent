"""v2.5 单文件自包含 HTML：两个排行榜入口 + 竖向收集目标（主界面待机 / 自动钓鱼进行中，无批注 + 带批注）。
用法：python -X utf8 build_html.py → 钓鱼3749_界面效果图_v2.5_20261110.html
"""
import base64
import io
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
DST = os.path.join(HERE, '钓鱼3749_界面效果图_v2.5_20261110.html')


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


pages = [('主界面待机', 'v25_01_主界面待机'), ('自动钓鱼进行中', 'v25_03_自动钓鱼进行中')]
cards = ''.join(f'''<section class="card"><h2>{t}</h2>
<div class="grid">{fig(k + '_无批注', '无批注')}{fig(k, '带批注')}</div></section>''' for t, k in pages)

html = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>钓鱼界面效果图 v2.5</title>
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
<h1>钓鱼大师 3749 · 界面效果图 v2.5</h1>
<p class="lead">2026-11-10 · 按用户原话改：「漏了排行榜主界面得展示……不要遮住人……改成竖得收集目标，然后原来放木板得地方改为放2个排行榜」。其余（标题、倒计时、底部操作条、右下礼包列）同 v2.4。只出图，代码等确认后再动。</p>
<div class="box"><b>本轮改了什么</b><ul>
<li><b>两个排行榜入口</b>：放在原来木板横条的位置，现役钓鱼「排行榜」奖杯圆钮 + 木牌两行字。今日积分榜：没到 1200 门槛时显示「我的积分 / 1200」，到门槛后显示「第 N 名」；总榜：显示我的名次（没到 10000 门槛时同样显示积分 / 10000）。点击进对应榜单。</li>
<li><b>收集目标改竖排</b>：放在竿尖右侧的海面空白处，人物、钓竿、钓线、浮漂都不挡；上段「钓鱼等级」（等级 + 经验条），下段「额外收集目标」三格竖排，钓到就打勾。日榜改成当日积分后已没有「今日指定鱼」，所以上段只留等级。</li>
<li><b>木板</b>：沿用 v2.4 已确认方向的新绘木板，竖排用时旋转 90°（木板变竖纹）。</li>
</ul></div>
{cards}
</main></body></html>'''
open(DST, 'w', encoding='utf-8').write(html)
print(DST, round(os.path.getsize(DST) / 1024), 'KB')
