# -*- coding: utf-8 -*-
"""竖版图_v4/*.png 内嵌成单文件审阅页：黑五特惠专属界面_效果图_v4.html"""
import base64, glob, os, html, io
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
CAP = {"01": "海妖期 · 默认停在最常买的档（示例 $49.99）", "02": "英雄期 · 选 $99.99", "03": "船只期 · $19.99 本期已买（包装压暗＋已购，按钮变灰）"}
FIX = [
    ("三期时间轴（用户：不用做出来）", "去掉，只留标题＋本期剩余时间"),
    ("中间道具散开环绕（用户：做黑金宝箱或礼物袋装道具）", "中间一个打开的黑金容器，主道具压在开口正中，其余道具从里面探出来，前沿溢出一堆钻石。出两版：A 黑金礼物盒、B 宝箱"),
    ("档位卡片（用户：上方加三个包装区分 19.99/49.99/99.99）", "上方三个同款包装，按档位由小到大、光效递增，下面写价格，点哪个切哪档，替代 v3 的三张卡片"),
    ("选中有问题（用户）", "自查发现：v3 已购档被选中时，金描边和压暗叠在一起，分不清是选中还是不可买；选中卡和未选卡只差描边粗细，不够明显。v4 改为：选中＝包装上浮＋金色光圈＋金底价格签＋下方小三角指向中间；未选＝正常亮度＋深底金字价格签（清楚可点）；已购＝包装压暗＋灰底「已购」签"),
    ("下方奖励（用户：v2 那样展示全部奖励是对的）", "恢复「本档奖励」格子，列出这一档全部道具；新增道具带红色「新增」角标"),
    ("额外 %（用户：可以搞多点）", "横幅放大，图上用较高的 A 口径（1670% / 1600% / 1640%），最终口径仍由你定"),
    ("公会礼物一行（用户：不要显示，纯做界面）", "去掉"),
    ("礼包内容（用户：海妖加渊海秘币、船只卖技能碎片）", "海妖每档加渊海秘币（1143）；船只主卖通用技能碎片（55000），保留高级木板、去掉硬木板。数量见下方建议，确认后再改配置并重算 ROI"),
    ("VIP 点数看着对不上（leader 抽查）", "不是同一个数：按钮下胶囊＝购买本身送的 VIP 点（PackPrice.Points：200/500/1000）；奖励里的是道具「100 VIP点数」×N。标签改用道具全名「100 VIP点数」"),
]
ASK = [
    ("中间容器", "A＝黑金礼物盒（周年庆黑金礼盒，配色最贴黑金）；B＝宝箱（图鉴宝箱，偏蓝紫，不算纯黑金）。礼物袋现成素材里没有，要的话需提美需。"),
    ("新增道具数量（建议值，待你拍板）",
     "海妖期渊海秘币 $19.99/$49.99/$99.99 各 5/12/25 个（海妖转盘直购礼包同价给 10/25/50，这里给一半，因为还有钻石和 VIP）；"
     "船只期通用技能碎片 10/25/50 个（船只技能商店通用礼包同价给 20/50/100，这里给一半），高级木板保留、硬木板去掉。"
     "定下来后我按数值流程重算 ROI，总价值不超过原来的口径（多出来的价值会从驯养经验 / 高级木板里扣），再改配置、导表、审查。"),
    ("「额外 +XXX%」的数字", "A 沿用 1670% / 1600% / 1640%（图上用的这个，最高）；B 按成交价约 470% / 395% / 405%；C 不显示。"),
]
NOTE = ("素材全是 X3 现成资源：黑金礼盒＝ActivityImg_Download/img_Activity_anniv_box_frost_close/open；宝箱＝ActivityImg/img_Activity_chest_handbook_kraken；"
        "渊海秘币＝icon_item_SirenWheel；通用技能碎片＝ShipSkillIcon/icon_global_fragments；按钮、VIP 胶囊来自现役礼包截图；关闭＝通用弹窗关闭。黑金底、横幅、价格签是程序画的。")


def b64(p):
    im = Image.open(p).convert("RGB"); bio = io.BytesIO(); im.save(bio, "PNG", optimize=True)
    return base64.b64encode(bio.getvalue()).decode()


def row(prefix, title):
    fs = sorted(glob.glob(os.path.join(ROOT, "竖版图_v4", prefix + "_*.png")))
    figs = "".join(f'<figure><img src="data:image/png;base64,{b64(p)}" alt=""><figcaption>{html.escape(CAP.get(os.path.basename(p).split("_")[1], ""))}</figcaption></figure>' for p in fs)
    return f'<section><h2>{html.escape(title)}</h2><div class="grid">{figs}</div></section>'


rows = "".join(f"<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td></tr>" for a, b in FIX)
asks = "".join(f"<li><b>{html.escape(k)}</b>：{html.escape(v)}</li>" for k, v in ASK)
page = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>黑五特惠界面效果图</title><style>
:root{{--bg:#151210;--fg:#f2e6cc;--mut:#b9ab8c;--gold:#e8c26a;--card:#211b15}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:24px 16px}} h1{{color:var(--gold);font-size:24px;margin:0 0 6px}}
.sub{{color:var(--mut);margin:0 0 18px}} .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px}}
figure{{margin:0;background:#191410;border:1px solid #4a3b22;border-radius:10px;padding:10px}}
figure img{{width:100%;display:block;border-radius:6px;cursor:zoom-in}} figcaption{{color:var(--mut);margin-top:8px;font-size:14px}}
section{{background:var(--card);border:1px solid #4a3b22;border-radius:10px;padding:14px 18px;margin:18px 0;overflow-x:auto}}
h2{{color:var(--gold);font-size:18px;margin:0 0 10px}} li{{margin:6px 0}} b{{color:var(--gold)}}
table{{border-collapse:collapse;width:100%;min-width:520px}} td,th{{border:1px solid #4a3b22;padding:6px 10px;vertical-align:top}} th{{color:var(--gold);text-align:left}}
td:first-child{{color:var(--mut);width:34%}}
</style></head><body><main>
<h1>X3 黑五特惠（3735）专属界面 · 效果图 v4</h1>
<p class="sub">1080×1920 竖版。按你对 v3 的意见重做：上方三个包装选档、中间黑金容器装道具、下方列全部奖励、去掉时间轴和公会礼物。中间容器出了两版，请回复下面 3 件事。</p>
<section><h2>要你定的 3 件事</h2><ol>{asks}</ol></section>
{row("A礼物盒", "A 版：黑金礼物盒")}
{row("B宝箱", "B 版：宝箱")}
<section><h2>v3 → v4 改了什么</h2><table><tr><th>问题 / 意见</th><th>v4 的改法</th></tr>{rows}</table></section>
<section><h2>素材说明</h2><p>{html.escape(NOTE)}</p></section>
</main><script>document.querySelectorAll('figure img').forEach(i=>i.onclick=()=>window.open().document.write('<body style="margin:0;background:#000"><img src="'+i.src+'" style="max-width:100%">'));</script>
</body></html>"""
out = os.path.join(ROOT, "黑五特惠专属界面_效果图_v4.html")
open(out, "w", encoding="utf-8").write(page)
print(out, len(page))
