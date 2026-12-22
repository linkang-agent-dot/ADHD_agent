# -*- coding: utf-8 -*-
"""竖版图_v3/*.png 内嵌成单文件审阅页：黑五特惠专属界面_效果图_v3.html"""
import base64, glob, os, html, io
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
imgs = sorted(glob.glob(os.path.join(ROOT, "竖版图_v3", "*.png")))
CAP = {
    "01": "海妖期（11/25-26）· 默认停在玩家最常买的档（示例 $49.99）",
    "02": "英雄期（11/27-29）· 切到 $99.99",
    "03": "船只期（11/30-12/01）· $19.99 本期已买：卡片压暗＋已购，按钮变灰",
}
FIX = [
    ("中间主视觉太空、没有堆叠感", "中间改成本档道具堆：主道具最大放前排，其余道具压在后面错落摆放，脚下撒一堆钻石；每样一条「名字 x数量」标签（参考 Epic Seven 黑五礼包）"),
    ("价格重复，三档按钮看着像购买按钮", "三档改成并排卡片，只写主道具和钻石数量，不写价格。选中金色描边发光，未选正常亮度（不做灰），已购才压暗。价格只出现在购买按钮上（参考 War Thunder Mobile 黑五）"),
    ("购买按钮格式跟现在不一样（用户）", "改成 X3 现役格式：上方「剩余购买次数:1」＋黄色价格按钮＋下方 VIP 点数小胶囊（$19.99/49.99/99.99 → 200/500/1000），直接用现役礼包截图裁的按钮"),
    ("主视觉和下方格子内容重复", "下方一排奖励格子去掉，堆叠区就是内容展示"),
    ("三期页签像能随便切换", "改成时间轴：已结束（灰 ✓）/ 进行中（金）/ 预告（写「11/27 开启」），只看不能点"),
    ("折扣章压在角上，和额外 % 重复", "去掉角上红印章，只留堆叠区下面一条大横幅「额外 +XXX%」，全页唯一的 % 数字（参考 Evony）"),
    ("限购说明出现三次", "只留按钮上方「剩余购买次数」一处，卡片上已买的才标「已购」"),
    ("公会礼物灰字看不清", "提亮成米白色，前面加小图标"),
    ("关闭按钮是白色圆 X", "换成 X3 通用弹窗关闭（Common/Shared/img_cm_zhizuo_guanbianniu，棕底米色 X）"),
    ("顶部倒计时左对齐、英雄期标题下空一块", "标题、本期剩余时间、时间轴三行居中；三期版式一致"),
    ("背景太花（11-04 用户）", "保持纯黑金底 + 中间金色光晕"),
]
ASK = [
    ("「额外 +XXX%」的数字", "图上暂用 A。A＝沿用 1670% / 1600% / 1640%（和线上周特惠一致）；B＝按成交价算，约 470% / 395% / 405%；C＝不显示横幅。只改礼包表 Tag 一列，不动界面代码。"),
    ("礼包说明文字", "九个包现在都没有说明文字，v3 也没放说明区。保持不放就不用补文案；要放的话我加一行并补 16 种语言。"),
    ("海妖期预热文案", "v2 里的「黑五 11/27 正式开启 · 预热特惠」这次拿掉了，时间轴上英雄期已写「11/27 开启」。要不要加回来？"),
]
NOTE = ("素材全部是 X3 现成资源，没有生图、没用别家图：道具图标、品质框来自客户端；按钮和 VIP 胶囊是现役礼包截图裁片；关闭按钮是通用弹窗原图；"
        "黑金底、横幅、卡片、时间轴是程序画的。道具图标原图 256 像素，堆叠区放大约 1.7 倍，真机上略软，要更清晰可提美需出高清道具图（非必须）。")


def b64(p):
    im = Image.open(p).convert("RGB"); bio = io.BytesIO(); im.save(bio, "PNG", optimize=True)
    return base64.b64encode(bio.getvalue()).decode()


cards = "".join(
    f'<figure><img src="data:image/png;base64,{b64(p)}" alt=""><figcaption>{html.escape(CAP.get(os.path.basename(p)[:2], os.path.basename(p)))}</figcaption></figure>'
    for p in imgs)
rows = "".join(f"<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td></tr>" for a, b in FIX)
asks = "".join(f"<li><b>{html.escape(k)}</b>：{html.escape(v)}</li>" for k, v in ASK)
page = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>黑五特惠界面效果图</title><style>
:root{{--bg:#151210;--fg:#f2e6cc;--mut:#b9ab8c;--gold:#e8c26a;--card:#211b15}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:24px 16px}} h1{{color:var(--gold);font-size:24px;margin:0 0 6px}}
.sub{{color:var(--mut);margin:0 0 18px}} .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}}
figure{{margin:0;background:var(--card);border:1px solid #4a3b22;border-radius:10px;padding:10px}}
figure img{{width:100%;display:block;border-radius:6px;cursor:zoom-in}} figcaption{{color:var(--mut);margin-top:8px;font-size:14px}}
section{{background:var(--card);border:1px solid #4a3b22;border-radius:10px;padding:14px 18px;margin:18px 0;overflow-x:auto}}
h2{{color:var(--gold);font-size:18px;margin:0 0 8px}} li{{margin:6px 0}} b{{color:var(--gold)}}
table{{border-collapse:collapse;width:100%;min-width:520px}} td,th{{border:1px solid #4a3b22;padding:6px 10px;vertical-align:top}} th{{color:var(--gold);text-align:left}}
td:first-child{{color:var(--mut);width:32%}}
</style></head><body><main>
<h1>X3 黑五特惠（3735）专属界面 · 效果图 v3</h1>
<p class="sub">1080×1920 竖版，三期各一张。按你确认的网上参考构图重做：道具堆叠＋额外 % 横幅＋三档卡片＋现役购买按钮。请回复下面 3 件事。</p>
<section><h2>要你定的 3 件事</h2><ol>{asks}</ol></section>
<div class="grid">{cards}</div>
<section><h2>v2 问题 → v3 怎么改</h2><table><tr><th>v2 的问题</th><th>v3 的改法</th></tr>{rows}</table></section>
<section><h2>素材说明</h2><p>{html.escape(NOTE)}</p></section>
</main><script>document.querySelectorAll('figure img').forEach(i=>i.onclick=()=>window.open().document.write('<body style="margin:0;background:#000"><img src="'+i.src+'" style="max-width:100%">'));</script>
</body></html>"""
out = os.path.join(ROOT, "黑五特惠专属界面_效果图_v3.html")
open(out, "w", encoding="utf-8").write(page)
print(out, len(page))
