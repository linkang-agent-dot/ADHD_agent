"""v2.4 单文件自包含 HTML：木板横条（主界面待机 / 自动钓鱼进行中，无批注 + 带批注）+ 新底板原图。
用法：python -X utf8 build_html.py → 钓鱼3749_界面效果图_v2.4_20261110.html
"""
import base64
import io
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
DST = os.path.join(HERE, '钓鱼3749_界面效果图_v2.4_20261110.html')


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


pages = [('主界面待机', 'v24_01_主界面待机'), ('自动钓鱼进行中', 'v24_03_自动钓鱼进行中')]
cards = ''.join(f'''<section class="card"><h2>{t}</h2>
<div class="grid">{fig(k + '_无批注', '无批注')}{fig(k, '带批注')}</div></section>''' for t, k in pages)
board = b64(os.path.join(HERE, 'board_ai', 'FishingGame_frame_goal_strip_wood_clean.png'), 'PNG')

html = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>钓鱼界面效果图 v2.4</title>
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
<h1>钓鱼大师 3749 · 界面效果图 v2.4</h1>
<p class="lead">2026-11-10 · 按用户对 v2.3 A3 横条的反馈改。其余（标题、倒计时、底部操作条、右下礼包列）同 v2.3。只出图，代码等确认后再动。</p>
<div class="box"><b>本轮改了什么</b><ul>
<li><b>底板换木板</b>：去掉外层金边和四角绳结，整块改成船甲板木牌（四条木板 + 木纹收边），x3-media 新绘；和甲板、底部木纹页签同族。</li>
<li><b>内边距放宽</b>：去掉金边后，「今日目标 / 额外收集目标」两块之间、三个鱼格之间、等级条两侧都留出空隙，不再挤在一起；横条底边 y≈167，竿尖 y≈195，钓竿和钓线仍完整露出。</li>
<li><b>木底文字</b>：改成米白字 + 深棕描边，保证在木纹上看得清。</li>
</ul></div>
{cards}
<section class="card board"><h2>新底板原图（透明底，棋盘格 = 透明）</h2>
<figure><img alt="木板底板" src="{board}"><figcaption>1963×556，绿幕出图后确定性抠图 + 去绿边；四角为圆角木收边，中段可横向拉伸。用户确认后作正式资源走 DK 落库</figcaption></figure></section>
</main></body></html>'''
open(DST, 'w', encoding='utf-8').write(html)
print(DST, round(os.path.getsize(DST) / 1024), 'KB')
