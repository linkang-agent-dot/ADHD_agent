# -*- coding: utf-8 -*-
"""读 gt.json + shots/ → 单文件 HTML（截图全部 base64 内嵌）。python -X utf8 gen.py"""
import json, os, base64, io
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
gt = json.load(open(os.path.join(HERE, "gt.json"), encoding="utf-8"))
W = gt["windows"]
OUT = os.path.join(HERE, "X3_近期好数据节日形式_20261123.html")


def img64(name, w=360):
    im = Image.open(os.path.join(HERE, "shots", name)).convert("RGB")
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=82, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def rows(form):
    return [w for w in W if w["form"] == form]


# 形式卡：(形式, 档, 截图, 截图说明, 一句话, 主看节日)；用户 11-23：只放好的、改动只列有效果的、提升标红、对比到周年前一期（马戏）
CARDS = [
    ("英雄开箱(福箱)", "T0", "box.jpg", "黑五福箱", "大奖换成至尊皮肤后，ARPC 从马戏 $4.21 涨到周年 $24.32（5.8 倍），此后每个节日都是全节 ARPC 第一。", "周年"),
    ("大富翁", "T0", "monopoly.jpg", "航海之路（黑五）", "拉长成 4 期 + 每期配纪念卡后，ARPC 从马戏 $5.41 涨到周年 $15.35（2.8 倍），一半以上节日付费玩家都买。", "周年"),
    ("弹珠", "T1", "marble.jpg", "万圣阿迪娜弹弹乐", "大奖从海妖皮换成英雄皮后，同样 8 天 ARPC 涨到 2.9 倍、买家人均翻倍。", "万圣"),
    ("挖孔", "T1", "dig.jpg", "深渊探宝（黑五）", "最宽的一条：8 天里节日付费玩家 70% 都买过，用来拉付费面。", "周年"),
    ("猜酒杯", "待验证", "cups.png", "船长的酒窖（万圣）", "第一次上：6 天就有 1/3 节日付费玩家买，占盘 15%。", "万圣"),
    ("集卡册", "待验证", "album.png", "感恩·黑金收藏册（黑五）", "第一次上：7 天渗透 43%，宽度仅次于大富翁和挖孔；另有 1,810 万钻石消耗。", "黑五"),
]
# 有效果的改动（一条）；来源见 README「改动来源」
CHANGES = {
    "英雄开箱(福箱)": ("周年", "大奖改成新至尊皮肤（至尊品质周年首发）"),
    "大富翁": ("周年", "周期拉长：马戏 1 期 15 天 → 周年 4 期贯穿 29 天，每期配一张新纪念卡"),
    "弹珠": ("万圣", "大奖从海妖皮改成英雄皮（阿迪娜）"),
    "挖孔": ("周年", "新上（P2 搬）"),
    "猜酒杯": ("万圣", "新上（P2 搬）"),
    "集卡册": ("黑五", "新上（P2 搬）"),
}
MEDIA = {  # 用户 11-23：至尊皮细节截图+录屏、大富翁纪念卡、其余补录屏；来源见 README
    "英雄开箱(福箱)": [("img", "supreme_detail.jpg", "至尊皮细节 · 周年「鎏金纪年」"), ("vid", "supreme.mp4", "① 动态进场展示"),
                   ("vid", "supreme_interact.mp4", "② 专属互动 · 星璃至尊 实机"), ("vid", "box_hw.mp4", "福箱传说 / 至尊切换 · 万圣夜玫瑰 实机")],
    "大富翁": [("img", "card_level.jpg", "纪念卡详情页 · 属性与待解锁内容 实机"), ("img", "card_detail.jpg", "Lv2 解锁专属回忆 实机"), ("vid", "card.mp4", "纪念卡升级 · 万圣大富翁 实机")],
    "弹珠": [("vid", "marble.mp4", "万圣阿迪娜弹弹乐 · 实机")],
    "挖孔": [("vid", "dig.mp4", "黑五深渊探宝 · 实机")],
    "猜酒杯": [("vid", "cups.mp4", "船长的酒窖 · 开奖 / 通关 实机")],
    "集卡册": [("vid", "album.mp4", "黑金鉴藏册 · 实机")],
}


EXTRA = {
    "英雄开箱(福箱)": """<div class=extra><h4>至尊比传说多了什么</h4><ul>
<li><b>① 会动</b>：动态立绘 + 专属进场视频</li>
<li><b>② 专属互动</b>：女仆俱乐部三层互动（QTE + 语音），互动层额外加英雄属性</li>
<li><b>③ 英雄主页整套至尊主题</b> + 头衔 / 头像框身份套装</li>
<li>获取：抽奖集齐至尊套装 3 件自动晋升；互动和主页排面只有至尊有，低档不给</li></ul></div>""",
    "大富翁": "__MC__",
}


def vid64(name):
    return "data:video/mp4;base64," + base64.b64encode(open(os.path.join(HERE, "clips", name), "rb").read()).decode()


def mc_strip():
    """纪念卡各阶段解锁内容，按用户 11-23：不用表格，四张图（取客户端实际资源，万圣卡 93 绯月假面）"""
    tiles = [("img", "mc_memory1.png", "Lv2 · 回忆"), ("img", "mc_face2.png", "Lv3 · 私密卡面"),
             ("img", "mc_memory2.png", "Lv4 · 私密回忆"), ("vid", "mc_dynamic.mp4", "Lv5 · 动态卡面")]
    t = "".join(f"<figure class=mc>{f'<img src=\"{img64(f, 300)}\">' if k == 'img' else f'<video src=\"{vid64(f)}\" autoplay muted loop playsinline></video>'}<figcaption>{c}</figcaption></figure>"
                for k, f, c in tiles)
    return f"<div class=extra><h4>纪念卡升级解锁什么（万圣「绯月假面」）</h4><div class=mcs>{t}</div><p class=note>每升一级还加英雄属性（射手攻击 +5% → +60%）；满级共需 20 张。</p></div>"


def media(form):
    out = []
    for kind, f, cap in MEDIA.get(form, []):
        tag = (f'<img src="{img64(f, 300)}" alt="{cap}">' if kind == "img" else
               f'<video src="{vid64(f)}" autoplay muted loop playsinline preload=auto></video>')
        out.append(f"<figure class=m>{tag}<figcaption>{'▶ ' if kind == 'vid' else ''}{cap}</figcaption></figure>")
    return f"<div class=media>{mc_strip() if EXTRA.get(form) == "__MC__" else EXTRA.get(form, '')}{''.join(out)}</div>" if out else ""


NAME = {"英雄开箱(福箱)": "英雄开箱 · 福箱"}
COLOR = {"T0": "#b8862f", "T1": "#5b7fa6", "待验证": "#8a8f98"}
ORDER = ["马戏", "周年", "万圣", "黑五"]

money = lambda v: f"${v:,.0f}"
pct = lambda v: f"{v * 100:.0f}%"


def prev_of(rs, r):
    """同形式上一个节日的第一窗；同节日第二窗（复开）不比"""
    first = {}
    for x in rs:
        first.setdefault(x["fest"], x)
    if first.get(r["fest"]) is not r:
        return None
    for f in reversed(ORDER[:ORDER.index(r["fest"])]):
        if f in first:
            return first[f]
    return None


def up(r, p, k):
    return ' class=up' if p and r[k] > p[k] * 1.005 else ''


def card(form, tier, shot, cap, why, main):
    rs = sorted(rows(form), key=lambda r: r["d1"])
    m = next(r for r in rs if r["fest"] == main)
    trs = ""
    for r in rs:
        p = prev_of(rs, r)
        trs += (f"<tr><td>{r['fest']}{'<span class=on>进行中</span>' if r['ongoing'] else ''}</td><td>{r['d1'][5:]}~{r['d2'][5:]} · {r['days']}天</td>"
                f"<td{up(r,p,'rev')}>{money(r['rev'])}</td><td{up(r,p,'arpc')}><b>${r['arpc']:.2f}</b></td><td{up(r,p,'pen')}>{pct(r['pen'])}</td>"
                f"<td{up(r,p,'arppu')}>{money(r['arppu'])}</td><td{up(r,p,'share')}>{pct(r['share'])}</td></tr>")
    p = prev_of(rs, m)
    def kpi(k, txt, lab, fmt):
        d = f"<i>{p['fest']} {fmt(p[k])} → ×{m[k] / p[k]:.1f}</i>" if p and m[k] > p[k] * 1.005 else ""
        return f"<div{up(m,p,k)}><b>{txt}</b><span>{lab}</span>{d}</div>"
    f_, t_ = CHANGES[form]
    return f"""
<section class=card>
  <figure><img src="{img64(shot)}" alt="{cap}"><figcaption>{cap}</figcaption></figure>
  <div class=body>
    <div class=head><h2>{NAME.get(form, form)}</h2></div>
    <p class=why>{why}</p>
    <div class=chg><em>{f_}</em>{t_}</div>
    <div class=kpis>
      {kpi('arpc', f"${m['arpc']:.2f}", 'ARPC', lambda v: f'${v:.2f}')}
      {kpi('pen', pct(m['pen']), '渗透（宽）', pct)}
      {kpi('arppu', money(m['arppu']), '买家人均（深）', money)}
    </div>
    <div class=kcap>{m['fest']} · {m['days']} 天窗口　<span class=up>红色</span> = 比上一个节日同形式高</div>
    <div class=tw><table><thead><tr><th>节日</th><th>窗口</th><th>收入</th><th>ARPC</th><th>渗透</th><th>买家人均</th><th>占盘</th></tr></thead><tbody>{trs}</tbody></table></div>
  </div>
  {media(form)}
</section>"""


# 散点：宽（渗透）× 深（买家人均），每个形式取主看节日那一窗；气泡面积 = ARPC
pts = []
for form, tier, *_r, main in CARDS:
    r = next(x for x in rows(form) if x["fest"] == main)
    pts.append((NAME.get(form, form).split(" · ")[0], tier, r["pen"], r["arppu"], r["arpc"]))
SW, SH, PL, PB, PT, PR = 640, 360, 56, 44, 16, 24
x = lambda v: PL + v / 0.8 * (SW - PL - PR)
y = lambda v: SH - PB - v / 200 * (SH - PB - PT)
svg = [f'<svg viewBox="0 0 {SW} {SH}" role=img aria-label="渗透×买家人均">']
for v in (0, .2, .4, .6, .8):
    svg.append(f'<line x1={x(v):.0f} x2={x(v):.0f} y1={PT} y2={SH-PB} class=g /><text x={x(v):.0f} y={SH-PB+18} class=ax text-anchor=middle>{v*100:.0f}%</text>')
for v in (0, 50, 100, 150, 200):
    svg.append(f'<line x1={PL} x2={SW-PR} y1={y(v):.0f} y2={y(v):.0f} class=g /><text x={PL-8} y={y(v)+4:.0f} class=ax text-anchor=end>${v}</text>')
svg.append(f'<text x={(SW+PL)/2:.0f} y={SH-6} class=at text-anchor=middle>渗透 = 买家 ÷ 节日付费人数（宽）→</text>')
svg.append(f'<text x=14 y={(SH-PB)/2:.0f} class=at text-anchor=middle transform="rotate(-90 14 {(SH-PB)/2:.0f})">买家人均（深）→</text>')
for name, tier, pen, arppu, arpc in pts:
    rr = 6 + arpc * 1.3
    svg.append(f'<circle cx={x(pen):.0f} cy={y(arppu):.0f} r={rr:.1f} fill="{COLOR[tier]}" fill-opacity=.28 stroke="{COLOR[tier]}" stroke-width=1.5 />'
               f'<text x={x(pen)+rr+4:.0f} y={y(arppu)+4:.0f} class=pl>{name} ${arpc:.1f}</text>')
svg.append("</svg>")

html = f"""<!doctype html><html lang=zh-CN><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>X3 节日好形式</title>
<style>
:root{{--bg:#f6f3ee;--paper:#fffdf9;--ink:#23201c;--mute:#7a736a;--line:#e6dfd4;--gold:#b8862f}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif}}
main{{max-width:1040px;margin:0 auto;padding:40px 16px 64px}}
header h1{{font-size:30px;margin:0 0 6px;letter-spacing:.5px}}header p{{color:var(--mute);margin:0}}
.formula{{margin:28px 0;padding:22px 24px;background:var(--paper);border:1px solid var(--line);border-radius:14px;display:flex;flex-wrap:wrap;gap:8px 14px;align-items:baseline;font-size:20px}}
.formula b{{color:var(--gold)}}.formula small{{flex-basis:100%;font-size:13px;color:var(--mute)}}
.chart{{background:var(--paper);border:1px solid var(--line);border-radius:14px;padding:18px 18px 8px;margin-bottom:36px}}
.chart h3{{margin:0 0 4px;font-size:16px}}.chart p{{margin:0 0 8px;color:var(--mute);font-size:13px}}
svg{{width:100%;height:auto}}.g{{stroke:var(--line)}}.ax{{font-size:11px;fill:var(--mute)}}.at{{font-size:12px;fill:var(--mute)}}.pl{{font-size:12px;fill:var(--ink)}}
.card{{display:grid;grid-template-columns:220px 1fr;gap:26px;background:var(--paper);border:1px solid var(--line);border-radius:16px;padding:22px;margin-bottom:22px}}
figure{{margin:0}}figure img{{width:100%;border-radius:10px;display:block;box-shadow:0 6px 20px rgba(0,0,0,.12)}}
figcaption{{font-size:12px;color:var(--mute);text-align:center;margin-top:8px}}
.head{{display:flex;align-items:center;gap:12px}}.head h2{{margin:0;font-size:22px}}
.tier{{font-size:12px;font-weight:700;color:#fff;background:var(--c);padding:3px 10px;border-radius:99px}}
.body{{min-width:0}}.why{{font-size:16px;margin:12px 0 18px}}
.chg{{margin:0 0 18px;padding:12px 14px;border-left:3px solid var(--gold);background:#faf5ec;border-radius:0 10px 10px 0}}
.chg{{font-size:14px}}.up,.up b{{color:#d23a2a!important}}.kpis i{{display:block;font-style:normal;font-size:11.5px;color:#d23a2a;margin-top:2px}}.chg em{{font-style:normal;font-weight:700;color:var(--gold);margin-right:10px}}
.media{{grid-column:1/-1;min-width:0;display:flex;flex-wrap:wrap;gap:16px;padding-top:18px;border-top:1px dashed var(--line)}}.m{{width:180px;margin:0}}.m img,.m video{{width:100%;border-radius:10px;display:block;background:#111;box-shadow:0 4px 14px rgba(0,0,0,.12)}}.m figcaption{{font-size:12px;color:var(--mute);margin-top:6px;text-align:left}}
.extra{{flex-basis:100%;min-width:0;background:var(--bg);border-radius:12px;padding:14px 18px}}.extra h4{{margin:0 0 8px;font-size:15px}}.extra ul{{margin:0;padding-left:18px}}.extra li{{font-size:13.5px;margin:3px 0}}
.mcs{{display:flex;flex-wrap:wrap;gap:12px}}.mc{{margin:0;width:160px}}.mc img,.mc video{{width:100%;aspect-ratio:2/3;object-fit:cover;border-radius:10px;display:block;background:#111}}.mc figcaption{{font-size:13px;font-weight:600;margin-top:6px;text-align:center}}.lv{{max-width:560px}}.lv td,.lv th{{text-align:left!important}}.note{{font-size:12.5px;color:var(--mute);margin:8px 0 0}}
.kpis{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}}.kpis div{{background:var(--bg);border-radius:10px;padding:12px 14px}}
.kpis b{{display:block;font-size:24px;font-variant-numeric:tabular-nums}}.kpis span{{font-size:12px;color:var(--mute)}}
.kcap{{font-size:12px;color:var(--mute);margin:6px 0 14px}}
table{{width:100%;border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}}th,td{{padding:6px 8px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}}
th:first-child,td:first-child,th:nth-child(2),td:nth-child(2){{text-align:left}}th{{color:var(--mute);font-weight:500}}
.on{{font-size:11px;color:#b5542e;margin-left:4px}}
.tw{{overflow-x:auto}}
footer{{margin-top:36px;font-size:12.5px;color:var(--mute);line-height:1.8}}footer b{{color:var(--ink)}}
@media(max-width:720px){{.mc{{width:calc(50% - 6px)}}.card{{padding:16px}}.card>*{{min-width:0}}.m{{width:calc(50% - 8px)}}.card{{grid-template-columns:1fr}}figure{{max-width:240px;margin:0 auto}}.kpis b{{font-size:20px}}}}
</style></head><body><main>
<header><h1>X3 近期数据好的节日活动形式</h1><p>马戏（07-31~08-13）· 周年（09-04~10-05）· 万圣（10-16~11-07）· 黑五（11-13 起，数据截至 11-22）</p></header>



{''.join(card(*c) for c in CARDS)}

<footer><b>口径</b>（与 P2 节日形式排行同一套）：窗口＝该形式相邻售卖日间隔 ≤3 天连成一段；<b>ARPC</b>＝窗口内形式收入 ÷ 窗口内全游戏付费人数；<b>渗透</b>＝形式买家 ÷ 窗口内节日付费人数；<b>买家人均</b>＝形式收入 ÷ 形式买家；<b>占盘</b>＝形式收入 ÷ 窗口内节日收入。
BP / 通行证不算；ARPC 跟窗口天数有关，跨形式比较要看天数。服段＝各节日日报服段；收入＝订单 pay_price。黑五还在进行中，数字会变。<br>
数据来源：Datain v1090 订单表；付费件归属取自周年 / 万圣 FINAL 整体回归和黑五日报。集卡册钻石消耗出自黑五集卡册期中回归。</footer>
</main></body></html>"""
open(OUT, "w", encoding="utf-8").write(html)
print(OUT, len(html) // 1024, "KB")
