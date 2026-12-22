# -*- coding: utf-8 -*-
"""黑五钓鱼首日回归报告：只读同案 ground-truth JSON 渲染单文件 HTML（无外部资源）。
重跑：python render_review.py  → 同目录 黑五钓鱼首日回归_FINAL.html
"""
import json, re
from decimal import Decimal as D
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASE = HERE.parent
CMP = CASE / "同窗玩法ROI对照"
ROI_URL = "https://demo.tap4fun.com/x3_bf_fishing_d1_roi_compare/"

def jl(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))

kpi = {r["play"]: r for r in jl(HERE / "first_day_kpi.json")}
cohorts = {(r["cohort"] or "total"): r for r in jl(CASE / "cohorts.json")}
coh = jl(CASE / "roi_cohorts_summary.json")
real = jl(CASE / "realized_roi_summary.json")
top = jl(CASE / "首日积分榜前20" / "review_summary.json")
cmpj = jl(CMP / "comparison.json")
src_html = (CMP / "黑五首日_四玩法ROI对比报告.html").read_text(encoding="utf-8")
base_css = re.search(r"<style>(.*?)</style>", src_html, re.S).group(1)

NAMES = {"fish": "钓鱼大师", "box": "黑五福箱", "dig": "深渊探宝", "voyage": "航海之路 P3"}
WIN = {"fish": "11-25", "box": "11-13", "dig": "11-23", "voyage": "11-25"}
ORDER = ["fish", "box", "dig", "voyage"]

def usd(x, d=2): return f"${float(x):,.{d}f}"
def pct(x, d=1): return f"{float(x)*100:.{d}f}%"
def n(x): return f"{int(x):,}"
def roi(lo, hi=None):
    lo = float(lo); hi = float(hi) if hi is not None else lo
    return f"{lo:.2f}×" if abs(lo - hi) < 0.005 else f"{lo:.2f}–{hi:.2f}×"

# ---------- 01 大盘 ----------
rows = []
for p in ORDER:
    r = kpi[p]
    r["payrate"] = r["buyers"] / r["all_payers"]
    r["arpu"] = r["mod_rev"] / r["all_payers"]
    r["arppu"] = r["mod_rev"] / r["buyers"]
    r["share"] = r["mod_rev"] / r["all_rev"]
    rows.append(r)
mx_rate = max(r["payrate"] for r in rows); mx_arpu = max(r["arpu"] for r in rows)
f = kpi["fish"]

def bars(key, mx, fmt):
    out = []
    for r in rows:
        w = r[key] / mx * 100
        out.append(f'<div class="hb {"is-fish" if r["play"]=="fish" else ""}"><span class="hb-name">{NAMES[r["play"]]}</span>'
                   f'<span class="hb-rail"><span style="width:{w:.2f}%"></span></span><span class="hb-val num">{fmt(r[key])}</span></div>')
    return "".join(out)

kpi_rows = "".join(
    f'<tr class="{"fish" if r["play"]=="fish" else ""}"><td>{NAMES[r["play"]]} <span class="quiet">{WIN[r["play"]]}</span></td>'
    f'<td class="num">{usd(r["mod_rev"])}</td><td class="num">{n(r["buyers"])}</td><td class="num">{n(r["all_payers"])}</td>'
    f'<td class="num"><b>{pct(r["payrate"])}</b></td><td class="num"><b>{usd(r["arpu"])}</b></td><td class="num">{usd(r["arppu"])}</td>'
    f'<td class="num">{r["orders"]/r["buyers"]:.2f}</td>'
    f'<td class="num">{usd(r["med"])}</td><td class="num">{usd(r["max_spend"])}</td>'
    f'<td class="num">{r["b100"]} 人 / {usd(r["rev100"],0)}</td><td class="num">{pct(r["share"])}</td></tr>'
    for r in rows)

# ---------- 02 付费结构 ----------
CO = [("all", "一键全购", "买过 4903089"), ("auto", "自动逐条顶档竿", "买过 4903088，未全购"),
      ("rod10", "×10 竿", "买过 4903087，无更高"), ("rod5", "×5 竿", "买过 4903086，无更高"),
      ("no_rod", "未买竿", "只买饵/战令/礼包等")]
tot = cohorts["total"]
co_rows = "".join(
    f'<tr><td>{lab}<div class="quiet small">{note}</div></td><td class="num">{n(cohorts[k]["users"])}</td>'
    f'<td class="num">{pct(cohorts[k]["users"]/tot["users"])}</td><td class="num">{usd(cohorts[k]["spend"])}</td>'
    f'<td class="num"><b>{pct(cohorts[k]["spend"]/tot["spend"])}</b></td><td class="num">{usd(cohorts[k]["spend"]/cohorts[k]["users"])}</td>'
    f'<td class="num">{usd(cohorts[k]["med"])}</td><td class="num">{pct(cohorts[k]["users"]/kpi["fish"]["all_payers"])}</td><td class="num">{usd(cohorts[k]["spend"]/kpi["fish"]["all_payers"])}</td><td class="num">{coh[k]["actual_per_bait"]:.2f} / {coh[k]["expected_per_bait"]:.2f}</td>'
    f'<td class="num">{coh[k]["vs_pct"]:+.2f}%</td></tr>'
    for k, lab, note in CO)
stack = "".join(
    f'<span class="seg s{i}" style="width:{cohorts[k]["spend"]/tot["spend"]*100:.2f}%" title="{lab} {pct(cohorts[k]["spend"]/tot["spend"])}"></span>'
    for i, (k, lab, _) in enumerate(CO))
legend = "".join(f'<span><i class="s{i}"></i>{lab} {pct(cohorts[k]["spend"]/tot["spend"])}</span>' for i, (k, lab, _) in enumerate(CO))
all_share = cohorts["all"]["spend"] / tot["spend"]


# ---------- 02b SKU ----------
sku = {r["iap_id"]: r for r in jl(HERE / "fish_sku.json")}
FAM = [
 ("鱼竿链（ChainPack 960，按顺序解锁）", [("4903086","档1 ×5 竿",4.99),("4903087","档2 ×10 竿",19.99),("4903088","档3 跳过动画（顶档）",49.99),("4903089","一键全购（三档全拿）",49.99)]),
 ("通行证", [("4903130","高级通行证",9.99),("4903131","至尊通行证",19.99)]),
 ("钓鱼等级成就礼包", [("4903063","档1",1.99),("4903064","档2",4.99),("4903065","档3",9.99),("4903066","档4",19.99),("4903067","档5",29.99),("4903068","档6",49.99),("4903069","档7",99.99),("4903070","档8",99.99),("4903123","Lv8 $99.99（刺豚护卫）",99.99),("4903124","Lv8 $99.99（蝠鲼风筝）",99.99)]),
 ("存钱罐", [("4903120","低档",19.99),("4903121","中档",49.99),("4903122","高档",99.99)]),
 ("鱼饵礼包（每档限购 1，4903081 限购 10）", [("4903077","$4.99",4.99),("4903078","$9.99",9.99),("4903079","$19.99",19.99),("4903082","$19.99",19.99),("4903080","$49.99",49.99),("4903083","$49.99",49.99),("4903081","$99.99（限购 10）",99.99),("4903084","$99.99",99.99)]),
]
P_ALL = kpi["fish"]["all_payers"]; F_REV = kpi["fish"]["mod_rev"]; F_B = kpi["fish"]["buyers"]
fam_rows, sku_rows, fam_bar = [], [], []
for fi, (fname, items) in enumerate(FAM):
    frev = sum(sku.get(i, {}).get("rev", 0) for i, _, _ in items)
    ford = sum(sku.get(i, {}).get("orders", 0) for i, _, _ in items)
    sold = sum(1 for i, _, _ in items if i in sku)
    fam_rows.append(f'<tr><td>{fname}</td><td class="num">{sold}/{len(items)}</td><td class="num">{n(ford)}</td><td class="num">{usd(frev)}</td><td class="num"><b>{pct(frev/F_REV)}</b></td><td class="num">{usd(frev/P_ALL)}</td></tr>')
    fam_bar.append(f'<span class="seg s{fi}" style="width:{frev/F_REV*100:.2f}%"></span>')
    for i, lab, price in items:
        r = sku.get(i)
        if r:
            sku_rows.append(f'<tr><td>{fname.split("（")[0]} · {lab}<div class="quiet small">{i}</div></td><td class="num">{usd(price)}</td><td class="num">{n(r["buyers"])}</td><td class="num">{n(r["orders"])}</td><td class="num">{usd(r["rev"])}</td><td class="num">{pct(r["rev"]/F_REV)}</td><td class="num">{pct(r["buyers"]/P_ALL)}</td><td class="num">{pct(r["buyers"]/F_B)}</td></tr>')
        else:
            sku_rows.append(f'<tr class="zero"><td>{fname.split("（")[0]} · {lab}<div class="quiet small">{i}</div></td><td class="num">{usd(price)}</td><td class="num">0</td><td class="num">0</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num">—</td></tr>')
fam_legend = "".join(f'<span><i class="s{fi}"></i>{FAM[fi][0].split("（")[0]} {pct(sum(sku.get(i,{}).get("rev",0) for i,_,_ in FAM[fi][1])/F_REV)}</span>' for fi in range(len(FAM)))
fam_rev = [sum(sku.get(i,{}).get("rev",0) for i,_,_ in it) for _,it in FAM]
zero_n = sum(1 for _, items in FAM for i, _, _ in items if i not in sku)
total_n = sum(len(items) for _, items in FAM)

# ---------- 03 设计 vs 实际 ----------
T = coh["total"]
coin_e, coin_a = real["coin_estimate"], real["coin_actual"]
pb_e, pb_a = coin_e / real["bait"], coin_a / real["bait"]
ret_e, ret_a = pb_e * 0.048 / 0.1996, pb_a * 0.048 / 0.1996
reb_e, reb_a = real["catch_bait_refund_design"], real["catch_bait_refund"]
dva = [("钓鱼产币（不含每日补给）", n(coin_e), n(coin_a), f"{(coin_a/coin_e-1)*100:+.2f}%"),
       ("每饵鱼币", f"{pb_e:.2f}", f"{pb_a:.2f}", f"{(pb_a/pb_e-1)*100:+.2f}%"),
       ("单饵鱼币返还（币 $0.048 / 饵 $0.1996）", pct(ret_e), pct(ret_a), f"{(ret_a-ret_e)*100:+.1f} 个百分点"),
       ("首获返饵", n(reb_e), n(reb_a), f"{(reb_a/reb_e-1)*100:+.1f}%")]
dva_rows = "".join(f"<tr><td>{a}</td><td class='num'>{b}</td><td class='num'>{c}</td><td class='num'><b>{d}</b></td></tr>" for a, b, c, d in dva)

# ---------- 04 实领 ROI ----------
R = real["realized"]
parts = [("图鉴", R["atlas"]["known_usd"], "3,445 个万能传奇信物 × 5,000 钻"),
         ("鱼币商店已兑换", R["exchange"]["known_usd"], "已兑出的物品，花掉的鱼币不另计"),
         ("已领战令（含免费轨）", R["bp"]["known_usd"], ""),
         ("已领拼图", R["puzzle"]["known_usd"], ""),
         ("首日日榜已领加速", R["rank"]["known_usd"], "邮件领取日志，追到 11-26 14:00")]
sumv = sum(D(str(v)) for _, v, _ in parts)
core = D(str(R["atlas"]["known_usd"])) + D(str(R["exchange"]["known_usd"]))
spend = D(real["cash_spend"])
part_rows = "".join(f"<tr><td>{a}<div class='quiet small'>{c}</div></td><td class='num'>{usd(b)}</td><td class='num'>{pct(D(str(b))/sumv)}</td></tr>" for a, b, c in parts)
part_rows += f"<tr class='fish'><td><b>合计</b></td><td class='num'><b>{usd(sumv)}</b></td><td class='num'>100%</td></tr>"

# ---------- 05 四玩法 ROI ----------
def cmp_rows(band):
    out = []
    for p in ORDER:
        c = cmpj[p][band]
        out.append(f'<tr class="{"fish" if p=="fish" else ""}"><td>{NAMES[p]}</td><td class="num">{c["players"]}</td>'
                   f'<td class="num">{usd(c["spend"])}</td><td class="num">{usd(c["reward_low"]) if c["reward_low"]==c["reward_high"] else usd(c["reward_low"])+"–"+usd(c["reward_high"])}</td>'
                   f'<td class="num"><b>{roi(c["roi_low"], c["roi_high"])}</b></td></tr>')
    return "".join(out)
mx_roi = max(float(cmpj[p]["all"]["roi_high"]) for p in ORDER)
roi_bars = "".join(
    f'<div class="hb {"is-fish" if p=="fish" else ""}"><span class="hb-name">{NAMES[p]}</span><span class="hb-rail">'
    f'<span style="width:{float(cmpj[p]["all"]["roi_low"])/mx_roi*100:.2f}%"></span></span>'
    f'<span class="hb-val num">{roi(cmpj[p]["all"]["roi_low"], cmpj[p]["all"]["roi_high"])}</span></div>' for p in ORDER)

fish_roi = float(cmpj["fish"]["all"]["roi_low"])
box = kpi["box"]

CSS_EXTRA = """
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:6px}.kpi{background:var(--card);border:1px solid var(--line);padding:16px 16px 14px}.kpi b{display:block;font:700 1.9rem/1.1 var(--serif);font-variant-numeric:tabular-nums}.kpi span{display:block;color:var(--muted);font-size:.8rem;margin-top:6px}.kpi.hot b{color:var(--rust)}
.verdict{border-left:4px solid var(--amber);background:#fbf3df;padding:12px 16px;margin:14px 0;font-size:.95rem}.verdict.red{border-color:var(--rust);background:#f8e6de}.verdict.green{border-color:var(--forest);background:#e3efe9}
.note{border-left:3px solid #6d8fa5;background:#eaf0f3;padding:9px 14px;margin:12px 0;font-size:.88rem}
.hb{display:grid;grid-template-columns:120px 1fr 92px;gap:12px;align-items:center;padding:7px 0}.hb-name{font-weight:700;font-size:.88rem}.hb-rail{height:13px;background:#eceade;display:block}.hb-rail span{display:block;height:100%;background:var(--forest)}.hb.is-fish .hb-rail span{background:var(--rust)}.hb-val{text-align:right;font-size:.88rem}
.duo{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:10px}.panel{background:var(--card);border:1px solid var(--line);padding:14px 16px}.panel h3{font-size:.9rem;margin-bottom:6px}
.stack{display:flex;height:26px;margin:12px 0 8px;border:1px solid var(--line)}.stack .seg{display:block;height:100%}.s0{background:#a7442d}.s1{background:#ccad6b}.s2{background:#6d8fa5}.s3{background:#235e51}.s4{background:#b9b7aa}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:.8rem;color:var(--muted)}.legend i{display:inline-block;width:10px;height:10px;margin-right:5px;vertical-align:-1px}
.small{font-size:.75rem;font-weight:400}.sec-sub{color:var(--muted);font-size:.88rem;margin-top:6px}.foot-src{font-size:.78rem;color:var(--muted);margin-top:10px;line-height:1.6}
.recs li{margin:6px 0}.tag{display:inline-block;font:700 .7rem var(--mono);padding:1px 6px;margin-right:6px;color:#fff;background:var(--rust)}.tag.p1{background:#b48a2e}.tag.p2{background:#6d8fa5}
.btn-link{display:inline-block;margin-top:12px;padding:8px 14px;background:var(--dark);color:#f2e4bd;text-decoration:none;font-size:.85rem}
.kpi-table{min-width:980px}tr.zero td{color:#9a9a90}.detail-table{min-width:880px}.toc{display:flex;flex-wrap:wrap;gap:6px 22px;padding:14px 0;border-bottom:1px solid var(--line);font-size:.86rem}.toc a{text-decoration:none}
section.sec{padding:34px 0 8px}.sec-k{font:700 .75rem var(--mono);letter-spacing:.12em;color:var(--rust)}.sec h2{font:700 clamp(1.4rem,3vw,2rem)/1.25 var(--serif);margin-top:6px}
@media(max-width:760px){.kpis{grid-template-columns:1fr 1fr}.duo{grid-template-columns:1fr}.hb{grid-template-columns:86px 1fr 74px}}
"""

html = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>黑五钓鱼首日回归</title><style>{base_css}{CSS_EXTRA}</style></head><body>
<header class="mast" style="background:var(--dark);color:#f4f0e4;border-bottom:5px solid var(--amber)"><div class="wrap">
<div class="mast-meta"><span>X3 / 黑五数据回归</span><span>2026.11.25 08:00 → 11.26 08:00 · 82 服</span></div>
<div class="mast-body"><div><p class="kicker">Black Friday / Fishing Day-1 Review</p>
<h1>钓鱼首日<em>回归</em></h1>
<p>首日付费率是四个玩法里最高的，买家人数也最多。但付费深度不如福箱，头部玩家每付 1 美元拿回的核心奖励也最少，判断为「拉宽强、拉深弱」。<br><a href="#s1" style="color:#edcf88">看付费率与深度 →</a>　<a href="#s5" style="color:#edcf88">看四玩法 ROI →</a></p></div>
<div class="hero-quote"><strong>{pct(f["payrate"])}</strong><span>钓鱼首日付费率（买家 ÷ 同窗 82 服全部付费玩家）</span></div></div></div></header>
<main class="wrap">
<nav class="toc" aria-label="目录"><a href="#s1">01 大盘</a><a href="#s2">02 付费结构</a><a href="#s2b">02b SKU</a><a href="#s3">03 设计 vs 实际</a><a href="#s4">04 实领回报</a><a href="#s5">05 四玩法 ROI</a><a href="#s6">06 前 20</a><a href="#s7">07 结论与下一步</a><a href="#s8">口径</a></nav>

<section class="sec"><div class="kpis">
<div class="kpi"><b>{usd(f["mod_rev"],0)}</b><span>首日钓鱼收入 · 占同窗全游戏 {pct(f["share"])}</span></div>
<div class="kpi"><b>{n(f["buyers"])}</b><span>买家 · {n(f["orders"])} 笔 · 中位 {usd(f["med"])}</span></div>
<div class="kpi"><b>{usd(f["arpu"])}</b><span>付费玩家 ARPU（÷ {n(f["all_payers"])} 付费玩家）</span></div>
<div class="kpi hot"><b>{fish_roi:.2f}×</b><span>前 20 核心奖励 ROI · 四玩法最低</span></div>
</div></section>

<section class="sec" id="s1"><p class="sec-k">01 / 大盘</p><h2>付费率最高，ARPU 和福箱差不多，头部比福箱浅</h2>
<p class="sec-sub">窗口：各玩法首日北京 08:00 起 24 小时 · 服段：钓鱼实际开启的 82 服 · 分母：该窗该段全游戏付费人数</p>
<div class="verdict green">钓鱼首日付费率 <b>{pct(f["payrate"])}</b>，比福箱首日（{pct(box["payrate"])}）高 {(f["payrate"]-box["payrate"])*100:.1f} 个百分点。付费玩家 ARPU {usd(f["arpu"])}，福箱 {usd(box["arpu"])}，两者接近。</div>
<div class="verdict">差在付费深度。钓鱼 ARPPU {usd(f["arppu"])}，福箱 {usd(box["arppu"])}。$100 以上的买家人数差不多（{f["b100"]} vs {box["b100"]}），这部分收入钓鱼 {usd(f["rev100"],0)}，福箱 {usd(box["rev100"],0)}；单人最高 {usd(f["max_spend"])}，福箱 {usd(box["max_spend"])}。</div>
<div class="duo"><div class="panel"><h3>付费率（买家 ÷ 付费玩家）</h3>{bars("payrate", mx_rate, lambda v: pct(v))}</div>
<div class="panel"><h3>付费玩家 ARPU</h3>{bars("arpu", mx_arpu, lambda v: usd(v))}</div></div>
<div class="table-wrap"><table class="kpi-table"><thead><tr><th>玩法 / 首日</th><th>收入</th><th>买家</th><th>付费玩家</th><th>付费率</th><th>付费玩家 ARPU</th><th>ARPPU</th><th>人均笔数</th><th>中位</th><th>最高</th><th>≥$100</th><th>占全游戏</th></tr></thead><tbody>{kpi_rows}</tbody></table></div>
<div class="note">怎么读：福箱是 W1 首日（11-13），挖孔是 W2 首日（11-23），航海是第 3 期（P3）首日，钓鱼和航海 P3 是同一天，四个首日的节日阶段不同。服段相同，所以只比比率；收入绝对值不直接比较。</div>
<p class="foot-src">来源：① 同案 同窗玩法ROI对照/口径统一.md（服段、窗口、四玩法 SKU）② SKU = x3_blackfriday_daily.py FISHING_PACK_IDS（ActivityBoundPacks + ChainPack 960 + 战令 9203），其余三项沿用对照案 *_orders.sql ③ first_day_kpi.sql（11-26 跑数）。阳性对照：钓鱼 298 人 / {usd(f["mod_rev"])} 与已有 cohorts.json 一致。</p></section>

<section class="sec" id="s2"><p class="sec-k">02 / 付费结构</p><h2>{n(cohorts["all"]["users"])} 个「一键全购」买家贡献了 {pct(all_share,0)} 的收入</h2>
<p class="sec-sub">窗口：11-25 08:00 → 11-26 08:00（北京）· 服段：钓鱼开启的 82 服 · 人群：首日钓鱼 27 个 SKU 的全部买家 · 按当日买过的最高档鱼竿分组 · 付费率 / 付费玩家 ARPU 分母 = 同窗 82 服全游戏付费人数 {n(kpi["fish"]["all_payers"])}</p>
<div class="stack" role="img" aria-label="各分组收入占比">{stack}</div><div class="legend">{legend}</div>
<div class="table-wrap"><table class="detail-table"><thead><tr><th>分组</th><th>人数</th><th>人数占比</th><th>收入</th><th>收入占比</th><th>人均</th><th>中位</th><th>付费率</th><th>付费玩家 ARPU</th><th>每饵鱼币 实际/预期</th><th>偏差</th></tr></thead><tbody>{co_rows}</tbody></table></div>
<div class="verdict">×5 竿人数最多（{n(cohorts["rod5"]["users"])} 人，{pct(cohorts["rod5"]["users"]/tot["users"],0)}），中位只有 {usd(cohorts["rod5"]["med"])}。收入主要来自一键全购（中位 {usd(cohorts["all"]["med"])}）。自动逐条顶档竿只有 {cohorts["auto"]["users"]} 人，人均 {usd(cohorts["auto"]["spend"]/cohorts["auto"]["users"])}，是人均最高的一组。</div>
<p class="foot-src">来源：① 原设计「三档竿 + 全购 + 顶档卖皮肤」（钓鱼优化_讨论记录_20261105 §13）② Pack 4903086–89 = ×5 / ×10 / 自动逐条 / 全购 ③ cohorts.sql、roi_cohorts_summary.json。自动逐条组 8 人、×10 组 6 人，样本小，波动大。</p></section>

<section class="sec" id="s2b"><p class="sec-k">02b / 付费结构 · SKU</p><h2>鱼竿链占 {pct(fam_rev[0]/F_REV,0)}，其中一键全购一个 SKU 占 {pct(sku["4903089"]["rev"]/F_REV,0)}</h2>
<p class="sec-sub">窗口：11-25 08:00 → 11-26 08:00（北京）· 服段：钓鱼开启的 82 服 · 范围：钓鱼专属 {total_n} 个 SKU（= 日报 FISHING_PACK_IDS）· 付费率分母 = 同窗全游戏付费人数 {n(P_ALL)}</p>
<div class="stack" role="img" aria-label="各礼包族收入占比">{"".join(fam_bar)}</div><div class="legend">{fam_legend}</div>
<div class="table-wrap"><table class="detail-table"><thead><tr><th>礼包族</th><th>有成交 SKU</th><th>订单</th><th>收入</th><th>收入占比</th><th>付费玩家 ARPU</th></tr></thead><tbody>{"".join(fam_rows)}</tbody></table></div>
<div class="verdict">一键全购（$49.99）{n(sku["4903089"]["buyers"])} 单、{usd(sku["4903089"]["rev"])}，占钓鱼首日收入的 {pct(sku["4903089"]["rev"]/F_REV)}。它和单买顶档（4903088）同价，而按顺序买齐三档要 $74.97；仍有 {sku["4903088"]["buyers"]} 人走了逐档购买。档1 ×5 竿（$4.99）买的人最多（{n(sku["4903086"]["buyers"])} 人，占钓鱼买家 {pct(sku["4903086"]["buyers"]/F_B,0)}），是首日最主要的入口 SKU。</div>
<div class="verdict">通行证 {usd(sku["4903130"]["rev"]+sku["4903131"]["rev"])}，至尊（$19.99）{n(sku["4903131"]["buyers"])} 人，高级（$9.99）{n(sku["4903130"]["buyers"])} 人。鱼饵礼包 8 档只卖出 3 档，共 {usd(fam_rev[4])}。{zero_n} 个 SKU 首日零成交（灰色行），其中有 Lv8 成就礼包 2 个，首日可能还没人到 Lv8，<b>未验证</b>。</div>
<details><summary style="font-weight:700;cursor:pointer;margin-top:10px">展开 {total_n} 个 SKU 明细（含零成交）</summary>
<div class="table-wrap"><table class="detail-table"><thead><tr><th>SKU</th><th>售价</th><th>买家</th><th>订单</th><th>收入</th><th>收入占比</th><th>付费率（÷{n(P_ALL)}）</th><th>占钓鱼买家</th></tr></thead><tbody>{"".join(sku_rows)}</tbody></table></div></details>
<p class="foot-src">来源：① 日报 x3_blackfriday_daily.py FISHING_PACK_IDS ② Pack__Pack（PackType、Price 档、BuyCount）、Pack__ChainPack 960、Text 礼包名 @origin/dev_festival ③ fish_sku.sql（11-26 跑数），合计 {usd(sum(r["rev"] for r in sku.values()))} = 01 大盘钓鱼收入。售价按 Price 档和实际成交单价核对。</p></section>

<section class="sec" id="s3"><p class="sec-k">03 / 设计 vs 实际</p><h2>产币比设计多 {(coin_a/coin_e-1)*100:.1f}%，在设计范围内</h2>
<p class="sec-sub">窗口：11-25 08:00 → 11-26 08:00（北京）· 服段：钓鱼开启的 82 服 · 人群：298 买家 · 基准：定稿「三目标奖励按等级分档」表 B/C + tiered_rewards.json；按每人实际耗饵、等级和当时已购最高竿重算预期</p>
<div class="table-wrap"><table class="core-table"><thead><tr><th>指标</th><th>预期</th><th>实际</th><th>差异</th></tr></thead><tbody>{dva_rows}</tbody></table></div>
<div class="verdict green">整体每饵鱼币比预期高 {(pb_a/pb_e-1)*100:.2f}%，偏差主要来自一键全购组（{coh["all"]["vs_pct"]:+.2f}%）和自动逐条组（{coh["auto"]["vs_pct"]:+.2f}%，8 人）。其余三组在 −0.6% 到 −1.0% 之间，和设计基本一致。</div>
<div class="note">首获返饵 {n(reb_a)}：资产日志 FishingGame 原因同时记录了礼包发货、图鉴和钓鱼，已剔除 13,944 个能和订单唯一匹配的礼包发货饵（同人、同服、同半秒）。另有每日补给 {n(real["coins_from_daily_supply"])} 币、商店兑换消耗 {n(real["coins_redeemed"])} 币；净入库 {n(real["coin_flow_remainder"])} 币是窗口内的流量差，不是背包余额。</div>
<p class="foot-src">来源：① 钓鱼优化_数值_20261105 收口_20261110/等级返还曲线_1130 ② origin/master 5de873a8916 Catch.cs / OrdersAndCollection.cs / Payment.cs，ActvFishingGameCfg、Rod、Level、OrderRule ③ per_buyer.sql、rod_phase.sql、scope_check.sql、asset_group.sql</p></section>

<section class="sec" id="s4"><p class="sec-k">04 / 实领回报（全部 298 买家）</p><h2>每付 $1，实际领到约 ${float(sumv/spend):.2f} 的可估价奖励</h2>
<p class="sec-sub">窗口：11-25 08:00 → 11-26 08:00（北京）· 服段：钓鱼开启的 82 服 · 领奖追到 11-26 14:00 · 分母 = 首日钓鱼消费 {usd(spend)} · 估值 = 设计官方快照 500 钻/$ · 只计已实际领取</p>
<div class="duo"><div class="panel"><h3>只算图鉴 + 已兑换（核心）</h3><b class="num" style="font:700 2.2rem var(--serif)">{float(core/spend):.2f}×</b><div class="quiet small">{usd(core)}</div></div>
<div class="panel"><h3>加上战令、拼图、日榜已领</h3><b class="num" style="font:700 2.2rem var(--serif)">{float(sumv/spend):.2f}×</b><div class="quiet small">{usd(sumv)}</div></div></div>
<div class="table-wrap"><table class="core-table"><thead><tr><th>来源</th><th>可估价面值</th><th>占比</th></tr></thead><tbody>{part_rows}</tbody></table></div>
<div class="verdict">图鉴信物占 {pct(D(str(R["atlas"]["known_usd"]))/sumv,0)}。这批信物里也有免费途径领到的，所以这个 ROI 只说明实际领到了多少，不能当作付费带来的净增量。</div>
<p class="foot-src"><b>未计入</b>：386 张纪念卡（图鉴 168 / 兑换 196 / 拼图 22）、20 个阿米娜耳语信物、9 套首日日榜皮肤，这些没有可靠单价；另有礼包直发、未兑换的鱼币和鱼饵、未领奖励、期末榜。来源：③ activity_rewards.sql、buyer_rank_reward.sql → realized_roi.py</p></section>

<section class="sec" id="s5"><p class="sec-k">05 / 四玩法 ROI 对比（各自前 20）</p><h2>只看核心物资，钓鱼 {fish_roi:.2f}×，四个玩法里最低</h2>
<p class="sec-sub">窗口：各玩法首日北京 08:00 起 24 小时（钓鱼/航海 11-25、福箱 11-13、挖孔 11-23）· 服段：同一 82 服 · 分子只计主玩法掉落、里程碑和已兑换物（不计战令、拼图、榜奖、外显）· 分母 = 各玩法专属订单</p>
<div class="panel" style="margin-top:12px">{roi_bars}</div>
<div class="duo"><div><h3 style="font-size:.9rem;margin-top:8px">各自前 20</h3><div class="table-wrap"><table class="core-table"><thead><tr><th>玩法</th><th>人数</th><th>实付</th><th>核心奖励</th><th>ROI</th></tr></thead><tbody>{cmp_rows("all")}</tbody></table></div></div>
<div><h3 style="font-size:.9rem;margin-top:8px">只看实付 $50–150</h3><div class="table-wrap"><table class="core-table"><thead><tr><th>玩法</th><th>人数</th><th>实付</th><th>核心奖励</th><th>ROI</th></tr></thead><tbody>{cmp_rows("spend_50_to_150")}</tbody></table></div></div></div>
<div class="verdict red">两个样本里钓鱼都最低。航海和挖孔高，主要是万能传奇信物和材料袋、自选箱数量多（航海三项占 62.6%，挖孔约八成）；它们入场用的罗盘、铲子也有不少来自战令和活动奖励。</div>
<div class="note">各玩法的进度节奏、免费入场方式和未估价的外显都不一样，这个对比只看首日核心物资，不能外推到整期，也不能据此直接决定补发或削减。</div>
<p class="foot-src">来源：同窗玩法ROI对照/README.md、口径统一.md；comparison.json（compare_core.py 生成）</p></section>

<section class="sec" id="s6"><p class="sec-k">06 / 首日积分榜前 20</p><h2>前 20 实付 {usd(top["spend"])}，含免费轨的 ROI 为 {roi(top["roi_min"], top["roi_max"])}</h2>
<p class="sec-sub">窗口：11-25 08:00 → 11-26 08:00（北京）· 服段：钓鱼开启的 82 服 · 分母 = 这 20 人自己的钓鱼订单 · 名次按真实积分重建（与日终 activity_type=3 最后分数逐人一致），不按花费排序 · 首日日榜 2087</p>
<div class="kpis"><div class="kpi"><b>{float(top["median_roi"]):.2f}×</b><span>个人 ROI 中位</span></div>
<div class="kpi"><b>{len(top["above_three"])} 人</b><span>ROI ≥ 3×</span></div>
<div class="kpi hot"><b>{len(top["below_one"])} 人</b><span>ROI &lt; 1×（第 {top["below_one"][0]} 名：0 图鉴信物）</span></div>
<div class="kpi"><b>{top["legendary_atlas"]}</b><span>图鉴万能传奇信物（{usd(top["reward_parts"]["fishing"],0)}）</span></div></div>
<div class="verdict">同口径（只算图鉴 + 已兑换）比较：前 20 是 {fish_roi:.2f}×，全体 298 买家是 {float(core/spend):.2f}×，前 20 不到一半。前 20 人每人的图鉴信物都在 24–30 个之间，付得越多，每美元摊到的就越少。前 20 里有 4 人首日日榜奖励还没领。</div>
<p class="foot-src">来源：首日积分榜前20/README.md、review_summary.json；逐人表只在内部 top20.json 中，本页不展示 UID。</p></section>

<section class="sec" id="s7"><p class="sec-k">07 / 结论与下一步</p><h2>钓鱼首日的作用是拉宽</h2>
<div class="verdict green"><b>达到目的的部分</b>（<a href="#s1">01</a> / <a href="#s3">03</a>）：首日付费率 {pct(f["payrate"])}，四玩法最高；收入占同窗全游戏 {pct(f["share"])}；产币、返饵和设计偏差在 +3% 到 +9% 之间，没有投放失控。</div>
<div class="verdict red"><b>没达到的部分</b>（<a href="#s1">01</a> / <a href="#s5">05</a> / <a href="#s6">06</a>）：头部付费深度。$100 以上买家的收入只有福箱的 {f["rev100"]/box["rev100"]*100:.0f}%，最高单人 {usd(f["max_spend"])}；前 20 核心 ROI {fish_roi:.2f}×，四玩法最低。</div>
<ul class="recs">
<li><span class="tag">P0</span>D2–D3 跟进：一键全购的 {n(cohorts["all"]["users"])} 人有多少继续买饵；首日买 ×5 竿的人有多少升级到更高档竿。首日数据还不能判断衰减。</li>
<li><span class="tag p1">P1</span>收官后用整期数据重算前 20 ROI（加上期末榜、外显），再判断头部回报是不是真的偏低。当前结论是首日口径，<b>未验证</b>。</li>
<li><span class="tag p2">P2</span>头部回报被摊薄，是因为图鉴信物在前 20 里数量接近（24–30 个），付费更多也拿不到更多；如果要提高头部回报，可以考虑在高等级目标鱼或顶档竿上加独占物（<b>未验证</b>，需数值评估）。</li>
</ul></section>

<section class="sec" id="s8"><p class="sec-k">口径</p><details open><summary style="font-weight:700;cursor:pointer">窗口 / 服段 / 分母 / 估值 / 收入</summary>
<ul style="font-size:.86rem;color:var(--muted)">
<li>窗口：北京时间 08:00 起 24 小时，左闭右开。钓鱼和航海 P3 是 11-25，福箱 11-13，挖孔 11-23。活动实例 7711712469742518274（10072106，11-25 08:00 → 12-02 07:59）。</li>
<li>服段：钓鱼实际开启的 82 服（ods_user_activity 活动开启日志）。日报的 93 服过滤中有 11 服未开启钓鱼，这些服没有钓鱼订单。</li>
<li>收入：ods_user_order 成功订单 pay_status=1，usd 单取 actual_charge，其余取 pay_price（按日报口径把金砖折成美元）。</li>
<li>付费率 = 玩法买家 ÷ 该窗该段全游戏付费人数；付费玩家 ARPU = 玩法收入 ÷ 同一分母；ARPPU = 玩法收入 ÷ 玩法买家。</li>
<li>估值：设计官方快照，500 钻/$；万能传奇信物 52003 = 5,000 钻。挖孔自选箱按五选一 $10–$12.80 取区间。</li>
<li>本页所有数字来自同目录 JSON（first_day_kpi / cohorts / roi_cohorts_summary / realized_roi_summary / review_summary / comparison），重跑 render_review.py 即可。</li>
</ul></details></section>
<p class="foot-src" style="padding:20px 0 40px">X3 黑五钓鱼首日回归 · 生成于 2026-11-26 · 数据：TRINO_HF v1090</p>
</main></body></html>"""

out = HERE / "黑五钓鱼首日回归_FINAL.html"
out.write_text(html, encoding="utf-8")
print(out, len(html))
