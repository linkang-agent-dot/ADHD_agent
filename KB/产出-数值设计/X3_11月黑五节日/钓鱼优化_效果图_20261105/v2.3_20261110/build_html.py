"""v2.3 单文件自包含 HTML：改动说明 + 底板 A3/A1/A2 对比 + 带批注 + 新底板原图 + 代码阶段文案交接。
用法：python -X utf8 build_html.py → 钓鱼3749_界面效果图_v2.3_20261110.html
"""
import base64
import io
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
DST = os.path.join(HERE, '钓鱼3749_界面效果图_v2.3_20261110.html')

CHANGES = [
    ('① 横条换底板', '<b>A3【推荐】</b>AI 新绘：深藏青海图底（很淡的罗盘 / 航线）+ 木纹内框 + 金边 + 四角绳结，参考远航赛奖励页、钓鱼创纪录卡、X3 列表底板出的，中间均匀好叠字。'
     '对比项 A1 = 远航赛奖励页列表行（实机裁片），A2 = 钓鱼「创造新记录」重量卡（实机裁片）。用户确认 A3 后，这张图作正式资源走 DK 落库。'),
    ('② 改名', '「本轮目标鱼」→「额外收集目标」。'),
    ('③ 去计数', '去掉「1/3」，只留 3 个目标鱼格和打勾。'),
    ('④ 侧边礼包收拢', '「成就礼包」「升级鱼竿」从画面中间挪到右下，和「选鱼」排成一列，紧挨开钓按钮和倍数按钮；按现役侧边圆钮放大到 1.15 倍。中间的钓竿、海面整片空出来。'),
    ('⑤ 改名', '「精品鱼竿特卖」→「升级鱼竿」。'),
]

HANDOVER = [
    ('额外收集目标', '旧 key <code>Text_FishingGame_EVENT_actv_fishing_target_title</code> 是「本轮目标鱼 {0}/{1}」带计数参数。'
     '<b>建新 key</b> <code>Text_FishingGame_EVENT_actv_fishing_extra_target_title</code>（无参数，16 语言），'
     '<code>FishingGameText.cs</code> 映射和 <code>UIActivityFishGame.cs:461</code> 改用新 key、不再传计数；旧 key 保留不删（防合并回滚）。'),
    ('升级鱼竿', '<b>改原 key 的值</b>（入口名本身就是它）：<code>Text_FishingGame_EVENT_actv_fishing_rod_pkg_title</code>、'
     '<code>Text_FishingGame_IAP_actv_fishing_rod_pkg_title|TXT_ChainPack_Name_960</code>（链式礼包 960 名称）两行 16 语言一起改；'
     'ChainPack 960 备注列同步；<code>UIActivityFishGame.ActivityLayout.cs:52</code> 那段「精品鱼竿 / 特卖」中文分行逻辑跟着改或删。'),
]

PAGES = [('主界面待机', 'v23_01'), ('自动钓鱼进行中', 'v23_03')]
CAP = {'A3': 'A3【推荐】AI 新绘海图绳结底板', 'A1': 'A1 远航赛奖励行（实机裁片）', 'A2': 'A2 钓鱼创纪录卡（实机裁片）'}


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


changes = ''.join(f'<li><b>{t}</b>：{d}</li>' for t, d in CHANGES)
hand = ''.join(f'<li><b>{t}</b>：{d}</li>' for t, d in HANDOVER)
cmp_cards = ''.join(f'''<section class="card"><h2>{t} · 底板对比（无批注）</h2>
<div class="grid">{''.join(fig(f'{k}{v}_{t}_无批注', CAP[v]) for v in ('A3', 'A1', 'A2'))}</div></section>''' for t, k in PAGES)
note_cards = ''.join(f'''<section class="card"><h2>{t} · 带批注</h2>
<div class="grid">{''.join(fig(f'{k}{v}_{t}', CAP[v]) for v in ('A3', 'A1', 'A2'))}</div></section>''' for t, k in PAGES)
board = b64(os.path.join(HERE, 'board_ai', 'FishingGame_frame_goal_strip_clean.png'), 'PNG')

html = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>钓鱼界面效果图 v2.3</title>
<style>
:root{{--bg:#f6f3ee;--fg:#2a2420;--muted:#6d6259;--card:#fff;--line:#e3dbd0;--accent:#b8321f;--chk:#e9e3da}}
@media (prefers-color-scheme: dark){{:root:not([data-theme="light"]){{--bg:#1b1917;--fg:#ece6de;--muted:#a99f94;--card:#262320;--line:#3a3530;--accent:#e2735f;--chk:#33302c}}}}
:root[data-theme="dark"]{{--bg:#1b1917;--fg:#ece6de;--muted:#a99f94;--card:#262320;--line:#3a3530;--accent:#e2735f;--chk:#33302c}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",system-ui,sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:24px 16px 48px}}
h1{{font-size:24px;margin:0 0 6px}} .lead{{color:var(--muted);margin:0 0 16px}}
.box{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin-bottom:22px}}
.box ul{{margin:6px 0 0;padding-left:20px}} .box li{{margin:6px 0}} .box b{{color:var(--accent)}}
code{{font-size:13px;background:var(--chk);padding:1px 4px;border-radius:4px;word-break:break-all}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin-bottom:22px}}
.card h2{{font-size:19px;margin:0}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin:12px 0 0}}
figure{{margin:0}} img{{width:100%;height:auto;border-radius:8px;border:1px solid var(--line);display:block}}
.board img{{background:repeating-conic-gradient(#bbb 0 25%,#eee 0 50%) 0 0/20px 20px}}
figcaption{{color:var(--muted);font-size:13px;text-align:center;margin-top:4px}}
</style></head><body><main>
<h1>钓鱼大师 3749 · 界面效果图 v2.3</h1>
<p class="lead">2026-11-10 · 用户选定 v2.2 的 A（横条放顶部）后再改 5 处；底板出 A3 / A1 / A2 三版对比，推荐 A3。只出图，代码等确认后再动。</p>
<div class="box"><b>本轮改了什么</b><ul>{changes}</ul></div>
{cmp_cards}
<section class="card board"><h2>A3 新底板原图（透明底，棋盘格=透明）</h2>
<figure><img alt="A3 新底板" src="{board}"><figcaption>1984×592，绿幕出图后确定性抠图 + 去绿边；九宫格四角为绳结，中段可横向拉伸</figcaption></figure></section>
{note_cards}
<div class="box"><b>代码阶段文案交接</b><ul>{hand}</ul></div>
</main></body></html>'''
open(DST, 'w', encoding='utf-8').write(html)
print(DST, round(os.path.getsize(DST) / 1024), 'KB')
