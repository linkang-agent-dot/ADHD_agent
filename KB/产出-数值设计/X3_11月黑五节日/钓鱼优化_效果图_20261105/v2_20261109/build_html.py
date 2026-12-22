"""把 out/ 下 v2 效果图打成单文件自包含 HTML（图片 JPEG 内嵌 base64，可单独转发）。
用法：python -X utf8 build_html.py → 钓鱼3749_界面效果图_v2_20261109.html
"""
import base64
import io
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
DST = os.path.join(HERE, '钓鱼3749_界面效果图_v2_20261109.html')

PAGES = [
    ('v2_01_主界面待机', '主界面待机', '§1 §9 §10 §12',
     '现役原样：顶栏、倒计时、今日目标、成就礼包 / 精品鱼竿特卖按钮、开始钓鱼按钮、鱼饵 / 海螺 / 倍数芯片、钓鱼大师 / 鱼币兑换 / 钓鱼战令 / 每日补给页签。'
     '拼装示意：「本轮目标鱼 x/3」面板（市集面板换标题 + 现役打勾图 SplashCheckIcon）、图鉴 / 排行页签（现役页签换字，图标用主页签图占位）。人物与甲板 = 运镜分镜 01。'),
    ('v2_02_鱼竿购买_组合礼包', '鱼竿购买（组合礼包三档 + 一键全购）', '§6 §13',
     '现役原样：「超值1+1」UICombinationPack 实机截图的框架、三列柱子、价格按钮、一键全购条、关闭按钮、倒计时。'
     '拼装示意：标题、头图（阿米娜现役海报）、皮肤名牌、三列权益内容、皮肤占位头像格、价格、划线价；角标 % / VIP 点 / 礼包道具写「待定」。'),
    ('v2_03_自动钓鱼进行中', '自动钓鱼进行中', '§13 §9',
     '现役原样：同主界面。拼装示意：「停止自动」按钮字（复用现有文案 Text_BlackMarket_AutoIdentify_Stop）、自动钓鱼开关（prefab FishingBtn3/AutoFishing 的三张现役贴图按 prefab 尺寸摆；现役录屏没有最高档竿，无截图）、目标鱼 2/3 打勾。'),
    ('v2_04_出鱼入篓_手动', '出鱼 → 入篓（手动）', '§5',
     '底图 = 运镜分镜 07（鱼飞入甲板上的鱼篓）；只叠现役顶栏、倒计时和页签。入篓动画是运镜方案落地项，当前代码收线后直接弹结果。'),
    ('v2_05_收到物品_手动单条', '收到物品（手动单条）', '§5 §9',
     '现役原样：「收到物品」弹窗框、标题、关闭、银鲫格 + NEW、积分行、重量牌、钓鱼积分 / 额外奖励两行、继续钓鱼按钮。'
     '拼装示意：两个鱼币格（现役鱼卡底框 + 顶栏鱼币图标 + 数量），按代码 otherRewards 逐行展示：钓鱼鱼币 3、目标命中 20。'),
    ('v2_06_自动钓鱼汇总结果', '自动钓鱼停下后的汇总结果', '§13 §9',
     '现役原样：弹窗框与各控件同上；鱼格用现役市集鱼卡（锦鲤、帝王蟹）和结果页银鲫格。拼装示意：多格排布与加高（代码 FitNormalResult 按行数撑高）、合并后的鱼币格、去掉继续钓鱼按钮（汇总页 ContinueCallback 为空）。'),
]


def b64(path):
    im = Image.open(path).convert('RGB')
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=86, optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


cards = []
for key, title, sec, desc in PAGES:
    a = b64(os.path.join(OUT, key + '.png'))
    c = b64(os.path.join(OUT, key + '_无批注.png'))
    cards.append(f'''<section class="card">
  <header><h2>{title}</h2><span class="sec">{sec}</span></header>
  <div class="pair">
    <figure><img alt="{title}（带批注）" src="data:image/jpeg;base64,{a}"><figcaption>带批注</figcaption></figure>
    <figure><img alt="{title}（无批注）" src="data:image/jpeg;base64,{c}"><figcaption>无批注</figcaption></figure>
  </div>
  <p>{desc}</p>
</section>''')

html = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>钓鱼界面效果图 v2</title>
<style>
:root{{--bg:#f6f3ee;--fg:#2a2420;--muted:#6d6259;--card:#fff;--line:#e3dbd0;--accent:#b8321f}}
@media (prefers-color-scheme: dark){{:root{{--bg:#1b1917;--fg:#ece6de;--muted:#a99f94;--card:#262320;--line:#3a3530;--accent:#e2735f}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",system-ui,sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:24px 16px 48px}}
h1{{font-size:24px;margin:0 0 6px}} .lead{{color:var(--muted);margin:0 0 20px}}
.legend{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin-bottom:22px}}
.legend b{{color:var(--accent)}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin-bottom:22px}}
.card header{{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}} .card h2{{font-size:19px;margin:0}}
.sec{{color:var(--accent);font-weight:600}}
.pair{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin:12px 0}}
figure{{margin:0}} img{{width:100%;height:auto;border-radius:8px;border:1px solid var(--line);display:block}}
figcaption{{color:var(--muted);font-size:13px;text-align:center;margin-top:4px}}
.card p{{margin:6px 0 0;color:var(--fg)}}
</style></head><body><main>
<h1>钓鱼大师 3749 · 界面效果图 v2</h1>
<p class="lead">2026-11-09 · 按《钓鱼优化方向_讨论记录》§1 / §5 / §6 / §9~§13 出。只出图，不改工程。</p>
<div class="legend">现役能截到的控件一律用 11-05 钓鱼实机录屏帧和「超值1+1」实机截图原样裁用；现役没有的新控件只用现役同类控件换字拼出，图上用<b>黄框 + 「拼装」角标</b>标出。人物构图沿用运镜方案 v2 定稿分镜。数值（礼包内容、角标 %、目标奖励）均为占位。</div>
{''.join(cards)}
</main></body></html>'''
open(DST, 'w', encoding='utf-8').write(html)
print(DST, round(os.path.getsize(DST) / 1024), 'KB')
