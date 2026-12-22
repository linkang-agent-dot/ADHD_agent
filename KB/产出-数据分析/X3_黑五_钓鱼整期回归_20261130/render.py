# -*- coding: utf-8 -*-
"""黑五钓鱼整期(D1-D5)回归：只读 ground_truth.json 渲染单文件 HTML（无外部资源）。
重跑：python compute.py && python render.py && python audit.py
"""
import json, re
from pathlib import Path

H = Path(__file__).resolve().parent
G = json.loads((H / "ground_truth.json").read_text(encoding="utf-8"))
PRIOR = H.parent / "X3_黑五钓鱼首日ROI_20261126" / "首日回归_demo" / "黑五钓鱼首日回归_FINAL.html"
CSS = re.search(r"<style>(.*?)</style>", PRIOR.read_text(encoding="utf-8"), re.S).group(1)
OUT = H / "黑五钓鱼整期回归_D1-D5_FINAL.html"

def usd(x, d=2): return f"${float(x):,.{d}f}"
def pct(x, d=1): return f"{float(x)*100:.{d}f}%"
def n(x): return f"{int(x):,}"
def sgn(x, d=0): return f"{float(x)*100:+.{d}f}%"

P = G["period"]; D = G["daily"]; FAM = G["family"]; LV = G["level"]; RK = G["rank_daily"]; RO = G["rank_overall"]
ROI = G["roi"]; CMP = {c["play"]: c for c in G["compare"]}; EX = G["extrapolation"]; BS = G["bait_sources"]
fam = {f["code"]: f for f in FAM}
COL = {"rod": "#a7442d", "bp": "#ccad6b", "achv": "#235e51", "piggy": "#6d8fa5", "bait": "#b9b7aa"}

# ---------- SVG：逐日分族堆叠柱 ----------
def svg_stack():
    W, Hh, pad, bw = 640, 260, 40, 70
    mx = max(d["rev"] for d in D) * 1.1
    out = [f'<svg viewBox="0 0 {W} {Hh+40}" role="img" aria-label="钓鱼逐日收入按礼包族堆叠" style="width:100%;max-width:680px">']
    for i, d in enumerate(D):
        x = pad + i * 115; y = Hh
        for code in ["rod", "bp", "achv", "piggy", "bait"]:
            v = fam[code]["byday"][i]; h = v / mx * (Hh - 20)
            y -= h
            out.append(f'<rect x="{x}" y="{y:.1f}" width="{bw}" height="{h:.1f}" fill="{COL[code]}"><title>D{d["d"]} {fam[code]["name"]} {usd(v)}</title></rect>')
        out.append(f'<text x="{x+bw/2}" y="{y-6:.1f}" text-anchor="middle" font-size="12" font-weight="700">{usd(d["rev"],0)}</text>')
        out.append(f'<text x="{x+bw/2}" y="{Hh+16}" text-anchor="middle" font-size="12">D{d["d"]}（11-{24+d["d"]}）</text>')
    out.append(f'<line x1="{pad-6}" y1="{Hh}" x2="{W-10}" y2="{Hh}" stroke="#999"/></svg>')
    return "".join(out)

def legend():
    return "".join(f'<span><i style="background:{COL[c]}"></i>{fam[c]["name"]} {pct(fam[c]["share"])}</span>' for c in ["rod", "bp", "achv", "piggy", "bait"])

# ---------- SVG：四玩法 D1=100 指数 ----------
def svg_idx():
    W, Hh, pad = 640, 240, 44
    colors = {"fish": "#a7442d", "box": "#ccad6b", "voyage": "#235e51", "dig": "#6d8fa5"}
    out = [f'<svg viewBox="0 0 {W} {Hh+50}" role="img" aria-label="四玩法逐日收入指数" style="width:100%;max-width:680px">']
    for v in (25, 50, 75, 100, 125):
        y = Hh - v / 130 * (Hh - 10)
        out.append(f'<line x1="{pad}" y1="{y:.1f}" x2="{W-90}" y2="{y:.1f}" stroke="#e2e0d6"/><text x="{pad-6}" y="{y+4:.1f}" font-size="11" text-anchor="end">{v}</text>')
    for p, c in CMP.items():
        pts = [(pad + i * ((W - 90 - pad) / 4), Hh - (c["byday"][i] / c["byday"][0] * 100) / 130 * (Hh - 10)) for i in range(5)]
        out.append(f'<polyline fill="none" stroke="{colors[p]}" stroke-width="{3.5 if p=="fish" else 2}" points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}"/>')
        out.append(f'<text x="{pts[-1][0]+6:.1f}" y="{pts[-1][1]+4:.1f}" font-size="12" fill="{colors[p]}" font-weight="700">{c["name"].split("（")[0][:5]} {c["d5_vs_d1"]*100:.0f}</text>')
    for i in range(5):
        out.append(f'<text x="{pad + i*((W-90-pad)/4):.1f}" y="{Hh+18}" font-size="12" text-anchor="middle">D{i+1}</text>')
    out.append("</svg>")
    return "".join(out)

# ---------- SVG：等级分布 ----------
def svg_level():
    segs = [("0free", "未付费", "#b9b7aa"), ("1lt20", "<$20", "#6d8fa5"), ("2lt100", "$20–99", "#235e51"), ("3ge100", "≥$100", "#a7442d")]
    rows = {(r["seg_code"], r["lv"]): r["users"] for r in LV["rows"]}
    W, Hh, pad = 640, 250, 44
    mx = max(sum(rows.get((s, l), 0) for s, _, _ in segs) for l in range(1, 9))
    out = [f'<svg viewBox="0 0 {W} {Hh+40}" role="img" aria-label="钓鱼玩家截至D5所在等级分布" style="width:100%;max-width:680px">']
    for l in range(1, 9):
        x = pad + (l - 1) * 72; y = Hh; tot = 0
        for s, nm, c in segs:
            v = rows.get((s, l), 0); tot += v; h = v / mx * (Hh - 20); y -= h
            if v: out.append(f'<rect x="{x}" y="{y:.1f}" width="52" height="{h:.1f}" fill="{c}"><title>Lv{l} {nm} {v} 人</title></rect>')
        out.append(f'<text x="{x+26}" y="{y-5:.1f}" text-anchor="middle" font-size="11" font-weight="700">{n(tot)}</text>')
        out.append(f'<text x="{x+26}" y="{Hh+16}" text-anchor="middle" font-size="12">Lv{l}</text>')
        out.append(f'<text x="{x+26}" y="{Hh+31}" text-anchor="middle" font-size="10" fill="#575c55">≥{LV["thresholds"][str(l)]}饵</text>')
    out.append("</svg>")
    lg = "".join(f'<span><i style="background:{c}"></i>{nm}</span>' for _, nm, c in segs)
    return "".join(out), lg

stack_svg = svg_stack(); idx_svg = svg_idx(); lvl_svg, lvl_lg = svg_level()

# ---------- 表 ----------
daily_rows = "".join(
    f'<tr><td>D{d["d"]} 11-{24+d["d"]}</td><td class="num">{usd(d["rev"])}</td><td class="num">{"—" if d["dod"] is None else sgn(d["dod"])}</td>'
    f'<td class="num">{n(d["buyers"])}</td><td class="num">{n(d["new_buyers"])}</td><td class="num">{n(d["all_payers"])}</td><td class="num">{pct(d["payrate"])}</td>'
    f'<td class="num">{usd(d["arpu"])}</td><td class="num">{usd(d["arppu"])}</td><td class="num">{n(d["dau"])}</td><td class="num">{usd(d["rev_per_dau"],3)}</td>'
    f'<td class="num">{n(d["fishers"])}</td><td class="num">{d["bait_per_fisher"]:.1f}</td><td class="num">{pct(d["share"])}</td></tr>' for d in D)
fam_rows = "".join(
    f'<tr><td>{f["name"]}</td><td class="num">{usd(f["rev"])}</td><td class="num">{pct(f["share"])}</td><td class="num">{n(f["buyers"])}</td><td class="num">{pct(f["payrate"])}</td><td class="num">{usd(f["arppu"])}</td>'
    + "".join(f'<td class="num">{usd(v,0)}</td>' for v in f["byday"]) +
    f'<td class="num">{pct(f["d5_vs_d1"],0)}</td><td class="num">{usd(f["rev"]/P["all_payers"],3)}</td><td>{"、".join(f["zero_skus"]) or "—"}</td></tr>' for f in FAM)
sku_rows = "".join(
    f'<tr class="{"zero" if s["orders"]==0 else ""}"><td>{s["iap"]}</td><td>{s["name"]}</td><td class="num">{usd(s["price"])}</td><td class="num">{n(s["orders"])}</td><td class="num">{n(s["buyers"])}</td><td class="num">{usd(s["rev"])}</td><td class="num">{pct(s["rev"]/P["rev"])}</td><td class="num">{pct(s["payrate"])}</td><td class="num">{usd(s["arpu"],3)}</td>'
    + "".join(f'<td class="num">{usd(v,0)}</td>' for v in s["byday"]) + "</tr>" for s in G["sku"])
rt_rows = "".join(
    f'<tr><td>{r["name"]}</td><td class="num">{n(r["payers"])}</td><td class="num">{n(r["buyers"])}</td><td class="num">{pct(r["payrate"])}</td><td class="num">{usd(r["rev"])}</td>'
    f'<td class="num">{pct(r["rev_share"])}</td><td class="num">{usd(r["arpu"])}</td><td class="num">{usd(r["arppu"])}</td><td class="num">{n(r["multi_day"])}</td><td class="num">{usd(r["max"])}</td></tr>' for r in G["rtier"])
cmp_rows = "".join(
    f'<tr class="{"fish" if c["play"]=="fish" else ""}"><td>{c["name"]} <span class="quiet">{c["win"]}</span></td><td class="num">{usd(c["rev"])}</td><td class="num">{n(c["buyers"])}</td><td class="num">{n(c["payers"])}</td>'
    f'<td class="num">{pct(c["payrate"])}</td><td class="num">{usd(c["arpu"])}</td><td class="num">{usd(c["arppu"])}</td><td class="num">{pct(c["multi_day_rate"])}</td><td class="num">{n(c["b100"])}</td><td class="num">{pct(c["d5_vs_d1"],0)}</td></tr>' for c in G["compare"])
lvl_rows = "".join(
    f'<tr><td>{r["seg"]}</td><td>Lv{r["lv"]}</td><td class="num">{n(r["users"])}</td><td class="num">{r["avg_used"]:.0f}</td><td class="num">{r["med_bal"]:.0f}</td>'
    f'<td class="num">{pct(r["bal_lt10"]/r["users"],0)}</td><td class="num">{pct(r["stopped"]/r["users"],0)}</td><td class="num">{r["avg_fdays"]:.1f}</td></tr>' for r in LV["rows"])
ach_rows = "".join(
    f'<tr><td>Lv{a["lv"]}</td><td class="num">≥{LV["thresholds"][str(a["lv"])]}</td><td class="num">{n(a["reach"])}</td><td class="num">{" / ".join(str(o) for o in a["orders"])}</td><td class="num">{pct(a["conv"])}</td></tr>' for a in G["achv_conv"])
rk_rows = "".join(
    f'<tr><td>D{d["d"]}</td><td class="num">{n(d["n_ge1200"])}</td><td class="num">{n(d["s1"])}</td><td class="num">{n(d["s10"])}</td><td class="num">{n(d["s20"])}</td><td class="num">{usd(d["top10_fish"],0)}</td><td class="num">{usd(d["top10_med_fish"])}</td></tr>' for d in RK["days"])
ro_rows = "".join(
    f'<tr><td>{b["b"]}</td><td class="num">{n(b["users"])}</td><td class="num">{n(b["min_score"])}–{n(b["max_score"])}</td><td class="num">{n(b["ge10000"])}</td><td class="num">{usd(b["fish"])}</td><td class="num">{n(b["zero_pay"])}</td></tr>' for b in RO["buckets"])
ra, rt = ROI["d5"]["all"], ROI["d5"]["top20"]

d1, d5 = D[0], D[4]
free_lv3 = LV["free_lv3"]; free_n = LV["free_fishers"]
rod = fam["rod"]; bp = fam["bp"]; achv = fam["achv"]; piggy = fam["piggy"]
r100 = P["rev100_share"]

CSS_ADD = """.switch-row{display:flex;gap:6px;margin:12px 0}.cap{border:1px solid var(--line);background:var(--card);padding:6px 12px;border-radius:999px;font:inherit;font-size:.82rem;cursor:pointer;min-height:34px}.cap[aria-pressed=true]{background:var(--dark);color:#f2e4bd;border-color:var(--dark)}
.view{margin-top:6px}.svgbox{background:var(--card);border:1px solid var(--line);padding:12px}.mm{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.mm .panel ul{margin:6px 0 0 18px;padding:0;font-size:.86rem}
.todo li{margin:4px 0}@media(max-width:760px){.mm{grid-template-columns:1fr}}"""

def caps(group, items):
    btn = "".join(f'<button class="cap" data-g="{group}" data-v="{k}" aria-pressed="{"true" if i==0 else "false"}">{lab}</button>' for i, (k, lab) in enumerate(items))
    return f'<div class="switch-row" role="group">{btn}</div>'

JS = """<script>document.querySelectorAll('.cap').forEach(b=>b.addEventListener('click',()=>{const g=b.dataset.g;document.querySelectorAll('.cap[data-g="'+g+'"]').forEach(x=>x.setAttribute('aria-pressed',x===b));document.querySelectorAll('.view[data-g="'+g+'"]').forEach(v=>v.hidden=v.dataset.v!==b.dataset.v);}));</script>"""

html = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>黑五钓鱼整期回归</title><style>{CSS}{CSS_ADD}</style></head><body>
<header class="mast" style="background:var(--dark);color:#f4f0e4;border-bottom:5px solid var(--amber)"><div class="wrap">
<div class="mast-meta"><span>X3 / 黑五 W2 / 钓鱼大师 3749 单模块回归</span><span>2026.11.25 08:00 → 11.30 08:00（D1–D5）· 82 服 · FINAL</span></div>
<div class="mast-body"><div><p class="kicker">Black Friday / Fishing D1–D5 Review</p>
<h1>钓鱼整期<em>回归</em></h1>
<p>结论：前 5 天卖了 {usd(P["rev"],0)}，付费率 {pct(P["payrate"])}，在四个小游戏里最高；但收入集中在开头几天。一次性特权货架（鱼竿和通行证）卖完后，D5 收入只剩 D1 的 {pct(d5["vs_d1"],0)}。参与人数没有掉，买的东西变少了。免费玩家全部停在 Lv3，鱼饵用光。活动实际开到 12-02，本报告只覆盖已走完的 D1–D5。<br><a href="#s2" style="color:#edcf88">看付费件 →</a>　<a href="#s4" style="color:#edcf88">看等级卡点 →</a>　<a href="#s8" style="color:#edcf88">看下期建议 →</a></p></div>
<div class="hero-quote"><strong>{pct(P["payrate"])}</strong><span>D1–D5 付费率（钓鱼买家 {n(P["buyers"])} ÷ 同窗 82 服全游戏付费人数 {n(P["all_payers"])}）</span></div></div></div></header>
<main class="wrap">
<nav class="toc" aria-label="目录"><a href="#s1">01 大盘与走势</a><a href="#s2">02 付费件贡献</a><a href="#s3">03 ROI 兑现</a><a href="#s4">04 等级与集饵</a><a href="#s5">05 榜单头部</a><a href="#s6">06 同窗对照</a><a href="#s7">07 设计回溯</a><a href="#s8">08 下期建议</a><a href="#s9">09 待人工补充 / 口径</a></nav>

<section class="sec"><div class="kpis">
<div class="kpi"><b>{usd(P["rev"],0)}</b><span>D1–D5 钓鱼收入 · 占同窗全游戏 {pct(P["share"])}</span></div>
<div class="kpi"><b>{usd(P["arpu"])}</b><span>付费玩家 ARPU（÷ {n(P["all_payers"])} 付费玩家）· ARPPU {usd(P["arppu"])}</span></div>
<div class="kpi"><b>{pct(d5["vs_d1"],0)}</b><span>D5 收入 / D1 收入（{usd(d5["rev"],0)} / {usd(d1["rev"],0)}）</span></div>
<div class="kpi hot"><b>{float(ra["core_roi"]):.2f}×</b><span>全体买家核心实领 ROI（首日 4.52×）· 积分前 20 {float(rt["core_roi"]):.2f}×（首日 2.02×）</span></div>
</div></section>

<section class="sec" id="s1"><p class="sec-k">01 / 大盘与走势</p><h2>付费率最高，收入前高后低：D3 起每天 $3.1k–4.0k</h2>
<p class="sec-sub">窗口：北京 11-25 08:00 起每 24 小时一天，D1–D5 · 服段：10072106 实际开启的 82 服 · 分母：付费率 / ARPU = 同窗同服段全游戏付费人数（逐日用当日，整期用 5 天去重 {n(P["all_payers"])}）· 衰减用 /DAU 判</p>
<div class="verdict green">整期付费率 <b>{pct(P["payrate"])}</b>（{n(P["buyers"])} / {n(P["all_payers"])}），付费玩家 ARPU <b>{usd(P["arpu"])}</b>，ARPPU {usd(P["arppu"])}，占同窗全游戏收入 {pct(P["share"])}。≥$100 的 {P["b100"]} 人贡献 {pct(r100)}（{usd(P["rev100"],0)}），单人最高 {usd(P["max"])}。</div>
{caps("s1", [("chart", "逐日分族柱"), ("table", "逐日明细表")])}
<div class="view" data-g="s1" data-v="chart"><div class="svgbox">{stack_svg}<div class="legend">{legend()}</div></div>
<div class="note">小结：收入在 D2 降 23%，D3 降 40%，D4 降 4%，D5 降 17%。每 DAU 收入从 {usd(d1["rev_per_dau"],3)} 降到 {usd(d5["rev_per_dau"],3)}，DAU 一直在 9.0k 左右，所以下降不是因为人少了。</div></div>
<div class="view" data-g="s1" data-v="table" hidden><div class="table-wrap"><table class="detail-table"><thead><tr><th>天</th><th>收入</th><th>环比</th><th>买家</th><th>其中新买家</th><th>全游戏付费人数</th><th>付费率</th><th>付费玩家 ARPU</th><th>ARPPU</th><th>DAU</th><th>收入/DAU</th><th>钓鱼人数</th><th>人均耗饵</th><th>占全游戏</th></tr></thead><tbody>{daily_rows}</tbody></table></div>
<div class="note">小结：每天钓鱼的人数在 4.5k–5.3k 之间（约 DAU 的 50%–59%），D5 比 D4 还多一些。人均耗饵从 {d1["bait_per_fisher"]:.1f} 降到 {d5["bait_per_fisher"]:.1f}：大家照常上线钓鱼，但手里的饵少了（<a href="#s4">见 04</a>）。</div></div>
<div class="verdict">走势判断：这是「货架一次性」型衰减。每天新买家从 298 降到 48；整期只有 {n(P["multi_day"])} 人（{pct(P["multi_day_rate"])}）在两天及以上付过费，是四个小游戏里最低的（<a href="#s6">见 06</a>）。</div>
<div class="table-wrap"><table class="detail-table"><thead><tr><th>R 级（11-24 快照）</th><th>窗口付费人数</th><th>钓鱼买家</th><th>付费率</th><th>钓鱼收入</th><th>收入占比</th><th>付费玩家 ARPU</th><th>ARPPU</th><th>多日复购人数</th><th>最高</th></tr></thead><tbody>{rt_rows}</tbody></table></div>
<div class="note">表注：本表付费率 / 付费玩家 ARPU 的分母是<b>该 R 档自己</b>在 D1–D5、82 服的去重付费人数（「窗口付费人数」列，合计 2,012），不是 2,012 整体。<br>小结：超R、大R 的付费率是 71% / 57%，两档合计贡献 {pct((G["rtier"][0]["rev"]+G["rtier"][1]["rev"])/P["rev"],0)} 的收入；小R 有 {n(G["rtier"][3]["buyers"])} 个买家，但收入只占 {pct(G["rtier"][3]["rev_share"])}。拉宽主要拉到的是中R、小R。R 级用 dl_user_rlevel_all_info 的 11-24 快照；这张表的分档阈值没有在代码里核过（<b>未验证</b>），表里没有的玩家记为「未分级」。</div>
<p class="foot-src">来源：① 首日版 `X3_黑五钓鱼首日ROI_20261126/首日回归_demo/first_day_kpi.sql`、第二天 `kpi_d1d2.json`：D1 $8,624.10 / 298 / 890，D2 $6,598.81 / 203 / 878，本次逐位一致（阳性对照）② ActvOnline 10072106 ActivityBoundPacks 23 个 + ChainPack 960 四档竿 = 27 个 SKU，@origin/dev_festival ace1f73382b；窗口：ods_user_activity 82 服 start 11-25 08:00 / end 12-02 07:59:59 ③ sql/kpi_daily.sql、kpi_period.sql、part_daily.sql（11-30 跑数，订单数据截至 11-30 10:59）</p>
</section>

<section class="sec" id="s2"><p class="sec-k">02 / 付费件贡献</p><h2>鱼竿链占 {pct(rod["share"],0)}，但 D5 只剩 D1 的 {pct(rod["d5_vs_d1"],0)}；成就礼包每天稳在 $0.9k–1.7k</h2>
<p class="sec-sub">窗口 / 服段同 01 · 人群：27 个钓鱼 SKU 的全部成交 · 付费率 / 付费玩家 ARPU 分母 = 82 服 5 天去重全游戏付费人数 {n(P["all_payers"])}；ARPPU = 族收入 ÷ 族买家</p>
{caps("s2", [("fam", "按礼包族"), ("sku", "逐 SKU（含零成交）")])}
<div class="view" data-g="s2" data-v="fam"><div class="table-wrap"><table class="detail-table"><thead><tr><th>礼包族</th><th>收入</th><th>占比</th><th>买家（5 天去重）</th><th>付费率</th><th>ARPPU</th><th>D1</th><th>D2</th><th>D3</th><th>D4</th><th>D5</th><th>D5/D1</th><th>付费玩家 ARPU</th><th>零成交 SKU</th></tr></thead><tbody>{fam_rows}</tbody></table></div>
<div class="note">小结：每人只能买一次的两族（鱼竿链、通行证）合计 {usd(rod["rev"]+bp["rev"],0)}，占 {pct(rod["share"]+bp["share"],0)}，D5 分别只剩 D1 的 {pct(rod["d5_vs_d1"],0)} 和 {pct(bp["d5_vs_d1"],0)}。能反复买或随等级解锁的两族（成就、存钱罐）D5/D1 是 {pct(achv["d5_vs_d1"],0)} / {pct(piggy["d5_vs_d1"],0)}。</div></div>
<div class="view" data-g="s2" data-v="sku" hidden><div class="table-wrap"><table class="detail-table"><thead><tr><th>iap</th><th>名称</th><th>价格</th><th>订单</th><th>买家</th><th>收入</th><th>占比</th><th>付费率</th><th>付费玩家 ARPU</th><th>D1</th><th>D2</th><th>D3</th><th>D4</th><th>D5</th></tr></thead><tbody>{sku_rows}</tbody></table></div>
<div class="note">小结：一键全购（$49.99）171 单、$8,548，占整期收入 {pct(8548.29/P["rev"])}，是最大的单个 SKU；单买顶档只有 17 单。4903083 / 4903084（第二组 $49.99 / $99.99 鱼饵包）5 天零成交。</div></div>
<div class="verdict">达标判断：特权件做到了首日放量（首日 61%），但它是一次性的，后面几天接不上。能持续卖的只有成就礼包，而成就礼包又受等级门槛限制（<a href="#s4">见 04</a>）。通行证至尊档（{n(143)} 单）卖得比高级档（{n(121)} 单）多，$19.99 这一档用户能接受。</div>
<div class="note">同窗干扰核查：双倍券 ActvGiftCouponPack 只映射 4903005–007（药水包），钓鱼 27 个 SKU 都不在里面；钓鱼 Pack 行的 Allowance 都为空，所以折扣券也用不到钓鱼包。挖孔 W2 是 11-23 起，和钓鱼 D1–D5 重叠（对比见 06）。</div>
<p class="foot-src">来源：① 首日 fish_sku.json / 第二天 fish_sku_d1d2.json（族划分沿用首日 render_review.py FAM）② Pack__Pack（PackType 11 链 / 16 成就·饵·罐 / 18 BP，BuyCount、Allowance、ColdTime）、ActvGiftCouponPack、PackAllowance @df ace1f73382b ③ sql/sku_daily.sql</p>
</section>

<section class="sec" id="s3"><p class="sec-k">03 / ROI 兑现</p><h2>首日的 2.02× 到 D5 涨到 {float(rt["core_roi"]):.2f}×，全体买家从 4.52× 涨到 {float(ra["core_roi"]):.2f}×</h2>
<p class="sec-sub">窗口：北京 11-25 08:00 → 11-30 08:00（D1–D5）· 服段：10072106 开启的 82 服 · 口径同首日 realized_roi.py：核心 = 图鉴万能传奇信物（52003，5,000 钻）+ 鱼币商店已兑换物，按官方快照 500 钻 / $ 估价；分母 = 该组 D1–D5 钓鱼 27 SKU 实付。鱼币、鱼饵、纪念卡 180112、阿米娜耳语信物 1249、日榜皮 15191 等没有可靠价格，不计价</p>
<div class="table-wrap"><table class="detail-table"><thead><tr><th>人群</th><th>人数</th><th>钓鱼实付</th><th>图鉴信物</th><th>商店已兑换</th><th>核心合计</th><th>核心 ROI</th><th>+日榜加速</th><th>首日同口径</th></tr></thead><tbody>
<tr><td>D1–D5 全体钓鱼买家</td><td class="num">{n(ra["users"])}</td><td class="num">{usd(ra["spend"])}</td><td class="num">{usd(ra["atlas_usd"])}</td><td class="num">{usd(ra["exchange_usd"])}</td><td class="num">{usd(ra["core_usd"])}</td><td class="num"><b>{float(ra["core_roi"]):.2f}×</b></td><td class="num">{float(ra["core_plus_rank_roi"]):.2f}×</td><td class="num">4.52×（298 人 / $8,624）</td></tr>
<tr class="fish"><td>累计积分前 20（截至 D5）</td><td class="num">20</td><td class="num">{usd(rt["spend"])}</td><td class="num">{usd(rt["atlas_usd"])}</td><td class="num">{usd(rt["exchange_usd"])}</td><td class="num">{usd(rt["core_usd"])}</td><td class="num"><b>{float(rt["core_roi"]):.2f}×</b></td><td class="num">{float(rt["core_plus_rank_roi"]):.2f}×</td><td class="num">2.02×（首日日榜前 20）</td></tr></tbody></table></div>
<div class="verdict">兑现判断：首日 ROI 偏低，是因为首日赚到的鱼币大多还没兑换。到 D5，前 20 已兑换 {usd(rt["exchange_usd"],0)}，其中 769 个万能传奇信物（$7,690）是用鱼币在商店换的。前 20 人均图鉴信物 30 个，图鉴已经集满，后面再付费只能换商店里的东西。D6/D7 和期末回收都还没算进来，所以 {float(rt["core_roi"]):.2f}× 是中途值，不是最终值。</div>
<div class="note">怎么读：两行前 20 不是同一批人（首日是 D1 日榜积分前 20，这里是 D1–D5 累计积分前 20）。核心 ROI 包含免费途径拿到的奖励，不等于因为付费多拿到的部分。全体 5.50× 的分子里，图鉴占 {pct(float(ra["atlas_usd"])/float(ra["core_usd"]),0)}；只买 $1.99 的玩家也能集图鉴，所以 ROI 被低价买家抬高了。</div>
<p class="foot-src">来源：① 首日 realized_roi_summary.json（4.52×）、同窗玩法ROI对照/口径统一.md（前 20 核心 2.02×）② 估价 = 钓鱼优化_数值_20261105/sources/per_bait 官方完整道具价值摘录 + 整活动价值复核；Rank 2086–2092、2096 / Reward 82062182–195 / 82062337 ③ sql/roi_assets.sql → realized_roi_5d.py → realized_roi_5d.json</p>
</section>

<section class="sec" id="s4"><p class="sec-k">04 / 等级与集饵</p><h2>免费玩家 {n(free_n)} 人最高只到 Lv3，Lv3 的人里 {pct(LV["free_lv3_bal_lt10"]/free_lv3,0)} 手里的饵不到 10 个</h2>
<p class="sec-sub">窗口：D1–D5（北京 11-25 08:00 → 11-30 08:00）· 服段：10072106 开启的 82 服 · 等级 = 截至 D5 累计耗饵（服务端 Catch.cs：levelExp += 实际钓鱼条数；ActvFishingGameLevel 门槛 0/20/70/170/320/520/820/1320）· 人群：D1–D5 有耗饵的 {n(LV["fishers"])} 人 · 分段按 D1–D5 钓鱼实付 · 余额 = 窗口内鱼饵净流入（活动开始时为 0）</p>
{caps("s4", [("chart", "等级分布"), ("table", "分段 × 等级明细"), ("ach", "成就礼包转化")])}
<div class="view" data-g="s4" data-v="chart"><div class="svgbox">{lvl_svg}<div class="legend">{lvl_lg}</div></div>
<div class="note">小结：未付费玩家只分布在 Lv1–Lv3，Lv4 以上 {n(LV["reach"]["4"])} 人全部是付费玩家。≥$100 的 46 人里有 29 人到了 Lv8。</div></div>
<div class="view" data-g="s4" data-v="table" hidden><div class="table-wrap"><table class="detail-table"><thead><tr><th>付费段</th><th>等级</th><th>人数</th><th>人均累计耗饵</th><th>余额中位</th><th>余额 &lt;10 占比</th><th>D5 前已停钓</th><th>平均钓鱼天数</th></tr></thead><tbody>{lvl_rows}</tbody></table></div>
<div class="note">小结：免费 Lv3 有 {n(free_lv3)} 人，人均累计耗饵 119（Lv3 门槛 70，Lv4 要 170），余额中位 0，84% 到 D5 还在钓。他们每天都来，但只能用当天领到的饵。</div></div>
<div class="view" data-g="s4" data-v="ach" hidden><div class="table-wrap"><table class="detail-table"><thead><tr><th>成就档</th><th>耗饵门槛</th><th>到达人数</th><th>成交（Lv8 为三个包）</th><th>到达者购买率</th></tr></thead><tbody>{ach_rows}</tbody></table></div>
<div class="note">小结：Lv1–Lv3 档到达的人多，购买率只有 0.9%–1.6%。Lv4 以上到达的人少（{n(LV["reach"]["4"])} 人），购买率 12%–24%。成就礼包的瓶颈是能到高等级的人太少，到了的人买的比例并不低。</div></div>
<div class="verdict red">卡点：<b>Lv3→Lv4 之间要多耗 100 饵</b>。免费玩家 5 天的饵量（通行证免费轨、拼图、每日补给，加上钓鱼首获返饵）大约够 120 饵，到不了 Lv4。前期超发（Lv1 返还约 308%）这些玩家都用到了，但它没有带来付费：Lv1–Lv3 成就档的到达者购买率只有约 1%。用户定的「保留前期超发」玩家确实体验到了，没有发现副作用（<b>未验证</b>：没有和不超发的版本对照）。</div>
<div class="table-wrap"><table class="detail-table"><thead><tr><th>鱼饵来源（D1–D5，82 服）</th><th>数量</th><th>占耗饵</th></tr></thead><tbody>
<tr><td>通行证 10072107（免费 + 付费轨）</td><td class="num">{n(BS["bp"])}</td><td class="num">{pct(BS["bp"]/BS["used"])}</td></tr>
<tr><td>钓鱼 reason 增加（首获返饵 + 部分礼包发货混记）</td><td class="num">{n(BS["fishinggame_in"])}</td><td class="num">{pct(BS["fishinggame_in"]/BS["used"])}</td></tr>
<tr><td>拼图 10072111</td><td class="num">{n(BS["puzzle"])}</td><td class="num">{pct(BS["puzzle"]/BS["used"])}</td></tr>
<tr><td>每日补给 10072109</td><td class="num">{n(BS["daily_supply"])}</td><td class="num">{pct(BS["daily_supply"]/BS["used"])}</td></tr>
<tr><td>鱼竿链礼包直发（buy_gift）</td><td class="num">{n(BS["buy_gift_rod"])}</td><td class="num">{pct(BS["buy_gift_rod"]/BS["used"])}</td></tr>
<tr><td><b>实际耗饵</b></td><td class="num"><b>{n(BS["used"])}</b></td><td class="num">—</td></tr></tbody></table></div>
<div class="note">未计入：钓鱼 reason 的增加里混有成就礼包、存钱罐、鱼饵包的发货（首日用同人同半秒订单匹配拆过，整期没有逐笔拆），所以这一行偏高（<b>未验证</b>拆分比例）。</div>
<p class="foot-src">来源：① 设计 收口_20261110/等级返还曲线_1130（免费竿 Lv1 308% → Lv4+ 约 110%，每级集齐饵数 Lv1 约 10 / Lv8 约 68）② Catch.cs:282-283（levelExp=累计条数）、ActvFishingGameLevel、ActvFishingGameRod @df ace1f73382b ③ sql/level_dist.sql、bait_flow.sql、bait_src_cfg.sql</p>
</section>

<section class="sec" id="s5"><p class="sec-k">05 / 榜单头部</p><h2>日榜 5 天 50 个前十名额给了 {RK["unique_top10"]} 人；D3 起第 10 名只要约 4.9k 分</h2>
<p class="sec-sub">日榜 2087–2092 + 2096（共 7 个）：DAILY_POINT、跨服（82 服一个实例）、门槛 1200 分、按 UTC 日（= 北京 08:00）结算 · 积分 = FishingGame 增加的鱼币 9201077（Catch.cs:261/294 与 ScoreGain 同源）· 名次 = 按积分重建，再用结算邮件 1000501 的加速数量核对（第 1 名 514、第 2 名 429、第 3 名 343、第 4–20 名 120、第 21–50 名 85、第 51–200 名 51）；1000501 只有这 7 个钓鱼日榜在用</p>
{caps("s5", [("d", "日榜逐日"), ("o", "总榜（截至 D5，未结算）")])}
<div class="view" data-g="s5" data-v="d"><div class="table-wrap"><table class="detail-table"><thead><tr><th>日</th><th>≥1200 分人数</th><th>第 1 名分</th><th>第 10 名分</th><th>第 20 名分</th><th>前 10 名 5 天钓鱼实付合计</th><th>前 10 名实付中位</th></tr></thead><tbody>{rk_rows}</tbody></table></div>
<div class="note">小结：D1–D4 前 3 名重建的名次和邮件指纹核对了 {RK["fingerprint_check"]["matched"]}/{RK["fingerprint_check"]["checked"]}，全部一致。过 1200 分门槛的人从 130 降到 49–60。同一个人最多拿了 {RK["max_repeat"]} 次日榜前十，日榜专属皮 15191 重复获得会补 25,000 钻。</div></div>
<div class="view" data-g="s5" data-v="o" hidden><div class="table-wrap"><table class="detail-table"><thead><tr><th>累计名次</th><th>人数</th><th>分数区间</th><th>≥10000（MinScore）</th><th>5 天钓鱼实付</th><th>零付费</th></tr></thead><tbody>{ro_rows}</tbody></table></div>
<div class="note">小结：截至 D5，{RO["ge10000"]} 人过了总榜门槛 10000；第 20 名 {n(RO["top20_cut"])} 分。前 20 共付了 {usd(RO["top20_fish"],0)}，占整期钓鱼收入 {pct(RO["top20_fish"]/P["rev"])}。总榜 12-02 结算，这里是按积分重建的中途排名，<b>未经结算指纹验证</b>。</div></div>
<div class="verdict">达标判断：日榜让中小额玩家也有机会拿到皮肤（D3、D5 第 10 名的 5 天实付中位不到 $250），重复上榜的人不多。代价是后几天的竞争变弱：门槛 1200 分基本没有起到筛选作用。</div>
<p class="foot-src">来源：① 首日积分榜前20/README.md（重建积分与日终打点 20/20 一致）② ActvFishingGameRank、Rank__RankCfg（MailID 1000501 只有 2087–2092、2096 这 7 个在用）、Rank__RankRewardSlotCfg、Reward @df ace1f73382b；Catch.cs CurrentFishingDay（按 UTC 日）③ sql/rank_daily.sql、rank_overall.sql</p>
</section>

<section class="sec" id="s6"><p class="sec-k">06 / 同窗对照</p><h2>付费率第一，ARPPU 只有福箱的一半；衰减形状和福箱一样</h2>
<p class="sec-sub">各玩法用自己开启后的前 5 天（北京 08:00 起）· 服段统一为钓鱼开启的 82 服 · 分母 = 该玩法 5 天窗口、82 服去重全游戏付费人数 · SKU 清单沿用首日四玩法对照的 kpi_d1d2.sql</p>
{caps("s6", [("c", "D1=100 收入指数"), ("t", "5 天汇总表")])}
<div class="view" data-g="s6" data-v="c"><div class="svgbox">{idx_svg}</div>
<div class="note">小结：钓鱼 D5 是 D1 的 {pct(CMP["fish"]["d5_vs_d1"],0)}，福箱 {pct(CMP["box"]["d5_vs_d1"],0)}，两者都是开头冲高、后面下滑；航海 {pct(CMP["voyage"]["d5_vs_d1"],0)}、挖孔 {pct(CMP["dig"]["d5_vs_d1"],0)}，基本走平，因为它们卖的是能反复买的入场道具。</div></div>
<div class="view" data-g="s6" data-v="t" hidden><div class="table-wrap"><table class="kpi-table"><thead><tr><th>玩法</th><th>5 天收入</th><th>买家</th><th>付费玩家</th><th>付费率</th><th>付费玩家 ARPU</th><th>ARPPU</th><th>多日复购率</th><th>≥$100</th><th>D5/D1</th></tr></thead><tbody>{cmp_rows}</tbody></table></div>
<div class="note">小结：钓鱼付费玩家 ARPU {usd(CMP["fish"]["arpu"])}，仅次于福箱（{usd(CMP["box"]["arpu"])}），高于航海和挖孔。</div></div>
<div class="note">怎么读：福箱是 W1（11-13 起），挖孔 11-23 起，航海 P3、钓鱼 11-25 起，所处的节日阶段不同。服段相同，所以只比比率。往期没有同构的钓鱼可以比：数仓自 2026-06 起只有这一期 3749；前期服的「夜下垂钓」（ActvType 17）是另一种玩法，付费件已经下线（前期付费空档_取数 表 5），不作对照。</div>
<p class="foot-src">来源：① 同窗玩法ROI对照/口径统一.md、第二天 kpi_d1d2.json（D1/D2 与本次一致）② 四玩法 SKU 名单同 kpi_d1d2.sql ③ sql/cmp_5d.sql</p>
</section>

<section class="sec" id="s7"><p class="sec-k">07 / 设计回溯</p><h2>三个设计目标：表现换新、付费点重做、积分循环简化</h2>
<p class="sec-sub">设计意图来自 钓鱼优化开发_20261105（11-16 沟通稿「出发点」）、钓鱼优化_数值_20261105（_决策记录_按模块、收口_20261110）。原设计文档里没有写收入预期；这里用 11-27 前期取数的 D1/D2 外推当预期</p>
<div class="mm">
<div class="panel"><h3>礼包支</h3><ul>
<li>设计：P2 顶档竿约 120 人占收入 53%–61%，改成三档竿 + 全购 + 顶档卖真皮肤 → 实际：鱼竿链占 {pct(rod["share"],0)}，全购 171 人，单买顶档只有 17 人。<b>首日放量达到了</b>。</li>
<li>设计：通行证 $9.99 / $19.99 两档 → 121 / 143 单，至尊档更多。</li>
<li>设计：存钱罐 60/120/180 饵解锁三档 → 低档 60 单，中档 15 单，高档 9 单。</li>
<li>设计：成就礼包 Lv4–Lv7 放纪念卡 → 高等级档的到达者购买率 12%–24%，但到达的人少。</li>
<li>4903083 / 4903084 零成交（<b>设计了但没人买</b>）。</li></ul></div>
<div class="panel"><h3>流程支</h3><ul>
<li>设计：鱼币就是积分，交单改成目标鱼 → 积分重建和邮件指纹 12/12 一致，日榜按积分结算正常。</li>
<li>设计：日榜门槛 1200 分、前 10 名发 15191 → 过门槛的人从 130 降到约 50，D3 起第 10 名约 4.9k 分。</li>
<li>每天钓鱼的人数稳定在 4.5k–5.3k，没有出现「玩法太绕导致流失」的信号。</li></ul></div>
<div class="panel"><h3>数值支</h3><ul>
<li>设计：等级返还前期超发（Lv1 约 308%）保留 → 免费玩家全部停在 Lv1–Lv3，超发都发给了他们。</li>
<li>设计：Lv8 约 1320 饵 → 到达 Lv8 的 29 人全部是付费 ≥$100 的玩家。</li>
<li>首日单饵返还实际比预期高 5.9 个百分点（首日 README），整期没有重算（<b>未验证</b>）。</li></ul></div></div>
<div class="table-wrap"><table class="detail-table"><thead><tr><th>预期（11-27 前期取数的外推方法）</th><th>下限：D3 起按 D2/D1={EX["ratio"]:.3f} 逐日衰减</th><th>上限：D3 起持平 D2</th><th>实际 / 推算</th></tr></thead><tbody>
<tr><td>D1–D5 收入</td><td class="num">{usd(EX["low5"],0)}</td><td class="num">{usd(EX["up5"],0)}</td><td class="num"><b>{usd(EX["act5"],0)}</b>（比下限低 {pct(1-EX["act5"]/EX["low5"])}）</td></tr>
<tr><td>7 天收入</td><td class="num">{usd(EX["low7"],0)}</td><td class="num">{usd(EX["up7"],0)}</td><td class="num">{usd(EX["proj7"],0)}（推算，D6/D7 按 D3→D5 的日均衰减 {EX["dec_d3_d5"]:.3f} 外推，<b>未验证</b>）</td></tr>
<tr><td>7 天每服</td><td colspan="2">前期 D16 版估算用的就是这套外推</td><td class="num">{usd(EX["proj7_per_server"],0)} / 服（成熟服节日口径）</td></tr></tbody></table></div>
<div class="verdict red">对账：前 5 天实际低于外推的下限，7 天推算和下限基本持平。前期版（D16×7）估的 $471–1,278 / 服应该取下限 $471，区间的上半段没有依据。</div>
<p class="foot-src">来源：① 钓鱼优化开发_20261105/钓鱼优化_给原开发沟通稿_20261116.html（出发点）、前期付费空档_取数_20261127.md（外推方法、D16 $471–1,278）；钓鱼优化_数值_20261105/_目录说明.md（BP、存钱罐、成就、榜单定稿）② 配置 @df ace1f73382b ③ ground_truth.json extrapolation</p>
</section>

<section class="sec" id="s8"><p class="sec-k">08 / 下期建议</p><h2>重点给前期版（服龄 D16 开 7 天）</h2>
<ul class="recs">
<li><span class="tag">P0</span><b>前期版收入预期按下限算</b>：整期实际走在外推下限上，D16×7 用每服约 $470（成熟服 7 天推算约 {usd(EX["proj7_per_server"],0)} / 服）。前期服 DAU 和付费人数都比成熟服少，绝对值还会更低。上线后先看 D1–D3，跟这条下限比。</li>
<li><span class="tag">P0</span><b>D3 起要有能反复买的货</b>：钓鱼 D3 起每天约 $3.1k–4.0k，主要靠成就礼包和存钱罐。前期版只开 7 天，特权件 D1–D2 就卖完了。建议给存钱罐或鱼饵包做每日刷新的复购档（挖孔、航海就是这样做的，D5/D1 在 93%–98%）。<b>未验证</b>。</li>
<li><span class="tag">P1</span><b>处理 Lv3→Lv4 的断档</b>：免费玩家 5 天都到不了 Lv4，前期服的玩家更穷。可以考虑降低 Lv4 门槛（170→约 130），或者在 Lv3 加一个 $4.99–9.99 的鱼饵档，把 Lv4 成就礼包 12% 的购买率带到更多人面前。数值改动要交给 x3-numerical-design 重算返还，本报告不定数。</li>
<li><span class="tag">P1</span><b>零成交和重复的 SKU</b>：4903083 / 4903084 五天零成交，前期版可以下架或合并；一键全购和单买顶档同价，单买顶档只有 17 单，可以考虑只保留全购。</li>
<li><span class="tag">P2</span><b>日榜门槛</b>：D3 起过 1200 分的约 50 人，前期服是单服、人更少，跨服日榜照抄的话前十会更容易拿。前期版是 Center 托管单服（交接文档），确认榜是单服还是跨服后再定门槛和皮肤数量。</li>
<li><span class="tag">P2</span><b>期末补看</b>：12-02 结束后补 D6/D7、总榜结算指纹、期末鱼饵回收（1 钻 / 饵），再定稿 ROI。</li>
</ul></section>

<section class="sec" id="s9"><p class="sec-k">09 / 待人工补充 · 口径附录</p><h2>未核与阻塞</h2>
<ul class="todo">
<li><b>窗口与任务描述不一致</b>：任务写的是 11-25 → 11-29 共 5 天，实际活动开到 12-02 07:59:59（7 天，82 服，ods_user_activity 核实）。本报告取已走完的 D1–D5，D6/D7、总榜结算、期末回收都没有计入，<b>待人工补充</b>。</li>
<li>总榜 2086 未结算：前 20 名是按积分重建的，没有邮件指纹可以核对。</li>
<li>R 级快照表 dl_user_rlevel_all_info 的分档阈值没有核过代码（只用了表里的标签）。</li>
<li>钓鱼 reason 增加的鱼饵里，首获返饵和礼包发货没有逐笔拆开。</li>
<li>iGame 部署单没有拉取，服段用的是参与口径（82 服），和首日一致。</li>
<li>纪念卡 180112（图鉴 871 + 兑换 1,206 张，拼图另计未取）、耳语信物 1249、皮肤 15191 没有价格，不计入 ROI。</li>
</ul>
<div class="note">口径：收入 = usd 单取 actual_charge，其余取 pay_price（两者对 usd 单相等），pay_status=1；SKU 27 个（ActivityBoundPacks 23 + ChainPack 960 四档竿）；服段 = 10072106 在 11-25 08:00 开启的 82 服；逐日窗口 = 北京 08:00 起 24 小时；付费率 / ARPU 分母 = 同窗同服段全游戏付费人数（逐日按当日，整期按 5 天去重）；ARPPU = 收入 ÷ 钓鱼买家；复购 = 2 天及以上有钓鱼付费；估值 500 钻 / $。全部口径继承 `X3_黑五钓鱼首日ROI_20261126/同窗玩法ROI对照/口径统一.md`，本案的增补在同目录的 口径统一.md。</div>
<p class="foot-src">生成：compute.py → ground_truth.json → render.py → audit.py。跑数日期 2026-11-30，TRINO_HF。</p>
</section>
</main>{JS}</body></html>"""
OUT.write_text(html, encoding="utf-8")
print("written", OUT, len(html))
