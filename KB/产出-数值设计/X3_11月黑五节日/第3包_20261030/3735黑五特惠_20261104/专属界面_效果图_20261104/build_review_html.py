# -*- coding: utf-8 -*-
"""把 竖版图/*.png 内嵌成单文件审阅页：黑五特惠专属界面_效果图_v2.html"""
import base64, glob, os, html

ROOT = os.path.dirname(os.path.abspath(__file__))
imgs = sorted(glob.glob(os.path.join(ROOT, "竖版图", "*.png")))
CAP = {
    "01": "海妖期（11/25-26 预热）· 默认停在玩家最常买的档（示例 $49.99）",
    "02": "英雄期（11/27-29）· 玩家手动切到 $99.99",
    "03": "船只期（11/30-12/01）· $19.99 本期已买：按钮变灰，其他档照常可买",
}
CHANGES = [
    "限购改成本期限购：每个包整期只能买 1 次，不再每天刷新。页签下写「本期限购 1/1 / 本期已购」，按钮下的刷新倒计时去掉，只保留标题下的本期剩余时间。",
    "背景改成纯黑金：黑底 + 中间金色光晕 + 金色细边，用程序画，不用新图。原来的黑五场景图、海妖设计图、神殿图都拿掉了。",
    "主视觉改成本期卖的道具，数量跟着当前档变：海妖期＝驯养经验，英雄期＝万能传奇信物，船只期＝高级木板 + 硬木板。",
    "单人三期全买的上限从 $1189.79 降到 $509.91（3 期 × $169.97）。",
]
ASK = [
    ("整体结构", "从上到下：标题 + 本期剩余时间 → 三期进度条 → 本期道具大图 → 三个价格页签 → 当前档奖励卡 → 购买按钮。购买、切档、记住常买档全部沿用现有逻辑，只换外观。"),
    ("海妖期预热文案", "「黑五 11/27 正式开启 · 预热特惠」只在海妖期显示。要不要？文案改不改？"),
    ("折扣章", "数字读礼包表 Tag 列，按主题不按档：海妖 1670%、英雄 1600%、船只 1640%，是从同价周特惠原样继承的面值口径。按成交价算实际是：海妖 468%、英雄 391%~395%、船只 402%~407%（含 VIP 点数）。A 沿用继承值；B 改成成交口径（约 470% / 395% / 405%）；C 不显示。只动配置一列，不改界面代码。"),
    ("三期进度条", "顶部三个胶囊同时预告下一期。要不要保留？"),
]
NOTE = ("素材全部是现成资源，没有用 AI 生图：道具图标、品质框、按钮、倒计时、关闭按钮都来自客户端现有资源和组合礼包截图，黑金底是程序画的。"
        "道具图标原图是 256 像素，大图位置放大约 1.6 倍，真机上略软；要更清晰可以提美需出高清道具图（非必须）。倒计时读活动实例时间，不写死。")


def b64(p):
    return base64.b64encode(open(p, "rb").read()).decode()


cards = "".join(
    f'<figure><img src="data:image/png;base64,{b64(p)}" alt=""><figcaption>{html.escape(CAP.get(os.path.basename(p)[:2], os.path.basename(p)))}</figcaption></figure>'
    for p in imgs)
asks = "".join(f"<li><b>{html.escape(k)}</b>：{html.escape(v)}</li>" for k, v in ASK)
chg = "".join(f"<li>{html.escape(v)}</li>" for v in CHANGES)
page = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>黑五特惠界面效果图</title><style>
:root{{--bg:#151210;--fg:#f2e6cc;--mut:#b9ab8c;--gold:#e8c26a;--card:#211b15}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:24px 16px}} h1{{color:var(--gold);font-size:24px;margin:0 0 6px}}
.sub{{color:var(--mut);margin:0 0 18px}} .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}}
figure{{margin:0;background:var(--card);border:1px solid #4a3b22;border-radius:10px;padding:10px}}
figure img{{width:100%;display:block;border-radius:6px;cursor:zoom-in}} figcaption{{color:var(--mut);margin-top:8px;font-size:14px}}
section{{background:var(--card);border:1px solid #4a3b22;border-radius:10px;padding:14px 18px;margin:18px 0}}
h2{{color:var(--gold);font-size:18px;margin:0 0 8px}} li{{margin:6px 0}} b{{color:var(--gold)}}
</style></head><body><main>
<h1>X3 黑五特惠（3735）专属界面 · 效果图 v2</h1>
<p class="sub">1080×1920 竖版，三期各一张。按 11-04 两条意见改过（本期限购、黑金背景）。请看完下面 4 个问题，逐条回复即可。</p>
<section><h2>这一版改了什么</h2><ul>{chg}</ul></section>
<section><h2>要你定的 4 件事</h2><ol>{asks}</ol></section>
<div class="grid">{cards}</div>
<section><h2>素材说明</h2><p>{html.escape(NOTE)}</p></section>
</main><script>document.querySelectorAll('figure img').forEach(i=>i.onclick=()=>window.open().document.write('<body style="margin:0;background:#000"><img src="'+i.src+'" style="max-width:100%">'));</script>
</body></html>"""
out = os.path.join(ROOT, "黑五特惠专属界面_效果图_v2.html")
open(out, "w", encoding="utf-8").write(page)
print(out, len(page))
