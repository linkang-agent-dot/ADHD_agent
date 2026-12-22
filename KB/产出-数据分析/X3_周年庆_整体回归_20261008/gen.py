"""读 gt.json → 渲染 X3周年庆整体回归_FINAL.html + rendered.json（审计用）。只读底稿，不查数。"""
import json, os, sys, html
D = os.path.dirname(os.path.abspath(__file__))
g = json.load(open(os.path.join(D, "gt.json"), encoding="utf-8"))
R = {}  # rendered key numbers for audit

PH = ["P1", "P2", "P3", "P4"]
PHN = {"P1": "一期 09-04~09-13（10天）", "P2": "二期 09-14~09-20（7天）", "P3": "三期 09-21~09-27（7天）", "P4": "四期 09-28~10-04（7天）"}
PHS = {"P1": "一期", "P2": "二期", "P3": "三期", "P4": "四期"}
DAYS = {"P1": 10, "P2": 7, "P3": 7, "P4": 7}
phase = {r["ph"]: r for r in g["phase"]}
tot = phase[None]
mp = {(r["ph"], r["md"]): r for r in g["mod_phase"]}
mall = {r["md"]: r for r in g["mod_all"]}
pp = {(r["pid"], r["ph"]): r for r in g["pack_phase"]}
info = g["pack_info"]
cmod = {r["md"]: r for r in g["c_mod"]}
ct = g["c_total"][0]

def money(v, d=0):
    v = float(v or 0)
    return f"${v/1000:,.1f}k" if abs(v) >= 10000 else f"${v:,.{d}f}"
def pct(a, b, d=1): return f"{(a/b*100 if b else 0):.{d}f}%"
def esc(s): return html.escape(str(s))

# ---------- 衍生指标 ----------
MW = {(r["ph"], r["md"]): r for r in g["mod_window"]}
def mrow(md, ph):
    r = mp.get((ph, md)); w = MW.get((ph, md)); p = w["payers"] if w else phase[ph]["payers"]
    if not r: return None
    return {"den": p, "win": (w["f"][5:16] + " ~ " + w["l"][5:16]) if w else "", "rev": r["rev"], "u": r["u"], "rate": r["u"] / p, "arpu": r["rev"] / p, "arppu": r["rev"] / r["u"], "rep": r["n"] / r["u"], "max": r["maxu"]}

# ---------- 小组件 ----------
def bars(items, unit="$", w=560, color="var(--c1)", fmt=None):
    """items=[(label,value,sub)] 横向条形图 SVG"""
    if not items: return ""
    mx = max(v for _, v, _ in items) or 1; h = 26 * len(items) + 8; lw = 150
    out = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img">']
    for i, (lab, v, sub) in enumerate(items):
        y = 6 + i * 26; bw = max(2, (w - lw - 120) * v / mx)
        txt = fmt(v) if fmt else (money(v) if unit == "$" else f"{v:,.0f}")
        out.append(f'<text x="{lw-8}" y="{y+14}" text-anchor="end" class="lab">{esc(lab)}</text>'
                   f'<rect x="{lw}" y="{y+2}" width="{bw:.1f}" height="16" rx="3" fill="{color}"/>'
                   f'<text x="{lw+bw+6:.1f}" y="{y+14}" class="val">{esc(txt)}{(" · "+esc(sub)) if sub else ""}</text>')
    out.append("</svg>"); return "".join(out)

def table(head, rows, note=""):
    t = "<div class='tw'><table><thead><tr>" + "".join(f"<th>{esc(h)}</th>" for h in head) + "</tr></thead><tbody>"
    for r in rows: t += "<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>"
    t += "</tbody></table></div>"
    if note: t += f"<p class='note'>{note}</p>"
    return t

def tone(t): return {"g": "ok", "y": "warn", "r": "bad", "c": "warn"}[t]
def chapter(cid, title, verdict, t, views, src, goal):
    caps = "".join(f"<button class='cap{' on' if i == 0 else ''}' data-v='{cid}-{i}'>{esc(n)}</button>" for i, (n, _, _) in enumerate(views))
    body = "".join(f"<div class='view{' on' if i == 0 else ''}' id='{cid}-{i}'><div class='small'>{s}</div>{c}</div>" for i, (_, s, c) in enumerate(views))
    return (f"<section id='{cid}'><h2>{esc(title)}</h2><div class='big {tone(t)}'>{verdict}</div>"
            f"<p class='goal'><b>达到目的了吗：</b>{goal}</p><div class='caps' data-ch='{cid}'>{caps}</div>{body}"
            f"<p class='src'>{src}</p></section>")

def chain_table(pids, phs, ret=True):
    head = ["档位", "价格", "BuyCount(刷新周期内)"] + [f"{PHS[p]}买家" for p in phs] + ([f"{PHS[p]}留存" for p in phs] if ret else [])
    rows = []; first = {p: None for p in phs}
    for pid in pids:
        i = info[pid]; r = [esc(i["name"]), f"${i['price']}", esc(i["buycount"])]
        us = []
        for p in phs:
            u = pp.get((pid, p), {}).get("u", 0); us.append(u)
            if first[p] is None and u: first[p] = u
        r += [f"{u}" for u in us]
        if ret: r += [pct(u, first[p], 0) if first[p] else "–" for u, p in zip(us, phs)]
        rows.append(r)
    return table(head, rows, "留存 = 该档买家 ÷ 第 1 档买家（限购 1 时近似「爬到这一档的人」）；服段 96 服，窗口同所在期。" if ret else "各档买家数（不是连锁，不算留存）；服段 96 服，窗口同所在期。")

# ================= 整体 =================
fr, ar = tot["frev"], tot["rev"]
share = fr / ar
R["fest_rev"] = fr; R["fest_share"] = round(share * 100, 1); R["payers"] = tot["payers"]; R["fbuyers"] = tot["fbuyers"]
cm = g["anniv_on_common"][0]; cc = g["circus_on_common"][0]; ncom = len(g["common_servers"])
a_spd = cm["frev"] / ncom / 31; c_spd = cc["frev"] / ncom / 14
R["anniv_spd"] = round(a_spd, 1); R["circus_spd"] = round(c_spd, 1)
a_sh = cm["frev"] / cm["rev"]; c_sh = cc["frev"] / cc["rev"]

blocks = {r["b"]: r for r in g["base_blocks"]}
def bday(b, k): d = 3 if b == 4 else 7; return blocks[b][k] / d
pre = [-2, -1]; dur = [0, 1, 2, 3]
pre_tot = sum(blocks[b]["rev"] for b in pre) / 2; dur_tot = sum(blocks[b]["rev"] for b in dur) / 4
pre_oth = sum(blocks[b]["other"] for b in pre) / 2; dur_oth = sum(blocks[b]["other"] for b in dur) / 4
dur_fest = sum(blocks[b]["fest"] for b in dur) / 4
R["pre_week"] = round(pre_tot); R["dur_week"] = round(dur_tot); R["dur_fest_week"] = round(dur_fest)
pre_pay = blocks[-1]["payers"]
pre_sir = sum(blocks[b]["siren"] for b in pre) / 2; dur_sir = sum(blocks[b]["siren"] for b in dur) / 4
pre_pp = sum(blocks[b]["payers"] for b in pre) / 2; dur_pp = sum(blocks[b]["payers"] for b in dur) / 4
pre_arpu = pre_tot / pre_pp; dur_arpu = dur_tot / dur_pp

TR = g["trend"]; TS = TR["fits"]["short"]; TL = TR["fits"]["long"]
def tseg(fit, k, name): return next(x for x in fit[k]["segs"] if x["seg"].startswith(name))
fr4 = [tseg(TS, "rev", n)["diff"] for n in ("09-04", "09-11", "09-18", "09-25")]
fp4 = [tseg(TS, "payers", n)["diff"] for n in ("09-04", "09-11", "09-18", "09-25")]
post_r = tseg(TS, "rev", "10-05")["diff"]; post_p = tseg(TS, "payers", "10-05")["diff"]; end_r = tseg(TS, "rev", "10-02")["diff"]
R["trend_rev_wk"] = TS["rev"]["weekly_change"]; R["trend_pay_wk"] = TS["payers"]["weekly_change"]; R["post_rev"] = post_r
segavg = {x["seg"]: x for x in TR["segavg"]}
trow = []
for x in TR["segavg"]:
    rs = next((y for y in TS["rev"]["segs"] if y["seg"] == x["seg"]), None); ps = next((y for y in TS["payers"]["segs"] if y["seg"] == x["seg"]), None)
    rl = next((y for y in TL["rev"]["segs"] if y["seg"] == x["seg"]), None)
    trow.append([esc(x["seg"]), money(x["rev"]), f"{x['payers']:,}", f"${x['arpu']:.1f}",
                 (f"{rs['diff']*100:+.0f}%" if rs else "（拟合段）"), (f"{ps['diff']*100:+.0f}%" if ps else "（拟合段）"), (f"{rl['diff']*100:+.0f}%" if rl else "（拟合段）")])
v_trend = table(["时段（日均）", "大盘", "付费人数", "每人每天", "流水 vs 趋势", "付费人数 vs 趋势", "流水 vs 长基线趋势"], trow,
    f"96 服逐日，北京 08:00 切日。趋势 = 节前无节日日子 log-linear 拟合后外推：主口径短基线 08-14~09-03（流水每周 {TS['rev']['weekly_change']*100:+.1f}%、付费人数每周 {TS['payers']['weekly_change']*100:+.1f}%）；稳健性用长基线 07-01~07-30 + 08-14~09-03（流水每周 {TL['rev']['weekly_change']*100:+.1f}%）。短基线含斯库拉上线周，长基线含 7 月高位，真实趋势大概率在两者之间。节后只有 3 天，结论待下周复核。")
UP = g["uplift"]; UC = g["uplift_cat"]; us = UP["短基线 08-14~09-03"]; ul = UP["长基线 07-01~07-30+08-14~09-03"]
v_uplift = table(["", "短基线 08-14~09-03", "长基线 7 月 + 08-14~09-03"], [
    ["节前大盘趋势（每周）", f"{us['weekly_change']*100:+.1f}%", f"{ul['weekly_change']*100:+.1f}%"],
    ["节日 31 天实际大盘", money(us['actual']), money(ul['actual'])],
    ["没节日的话（趋势外推）", money(us['counterfactual']), money(ul['counterfactual'])],
    ["<b>节日净拉升</b>", f"<b>{money(us['net_uplift'])}</b>", f"<b>{money(ul['net_uplift'])}</b>"],
    ["节日直接收入", money(us['fest_direct']), money(ul['fest_direct'])],
    ["常规流水比趋势少了", money(us['crowded_out']), money(ul['crowded_out'])],
    ["节后 3 天比趋势", money(us['post_gap']), money(ul['post_gap'])]],
    "统一口径：节日净拉升 = 节日期 96 服实际大盘 − 节前趋势外推（log-linear）。基线期无节日，所以趋势 = 没节日时的大盘。缺陷：会把节日期所有偏离（含内容节奏变化、上新空档）都算到节日头上，所以下表按大类拆开。")
v_ucat = table(["大类（非节日包）", "节前日均", "节日日均", "节前周趋势", "节日 31 天 vs 趋势"],
    [[esc(c), money(v['pre_daily']), money(v['fest_daily']), f"{v['weekly_change']*100:+.1f}%", money(v['gap'])] for c, v in sorted(UC.items(), key=lambda kv: kv[1]['gap'])],
    "短基线 08-14~09-03，各类各自拟合。海妖节前含斯库拉 08-20 上新、相册节前含相册活动——这两类的落差主要是基线期内容高峰，不是节日挤占（用户判断海妖与周年无关）。英雄线已剔除节日包（节日包里有 $83k 被 dim_iap 归为英雄系 / 英雄皮肤）。")
adj = us['net_uplift'] - UC.get('海妖', {}).get('gap', 0) - UC.get('相册', {}).get('gap', 0)
R["uplift_short"] = us['net_uplift']; R["uplift_adj"] = round(adj)
IT = g["its"]; im = IT["specs"]["rev"]["M2 +海妖上新期"]; inf = IT["specs"]["nonfest"]["M2 +海妖上新期"]; ipl = IT["placebo"]
itrow = []
for yk, yn in (("rev", "大盘流水"), ("payers", "付费人数"), ("nonfest", "非节日流水")):
    for sn, d in IT["specs"][yk].items():
        itrow.append([yn, esc(sn), f"{d['effect_pct']*100:+.1f}%", f"{d['ci_pct'][0]*100:+.1f}% ~ {d['ci_pct'][1]*100:+.1f}%", f"{d['p']:.3f}", f"{d['post_pct']*100:+.1f}%（p={d['post_p']:.3f}）"])
v_its = table(["指标", "模型设定", "周年期效应", "95% 置信区间", "p 值", "节后 3 天效应"], itrow,
    f"中断时间序列：96 服逐日 07-01~10-07，log(y) = 趋势 + 星期几 + 马戏期 + 周年期 + 节后 [+ 海妖斯库拉上新期 08-20~09-03] [+ 周年期斜率]，Newey-West（7 阶）稳健标准误。安慰剂：节前放 {ipl['n']} 个 31 天假节日，{ipl['fake_abs_ge_real']} 个假效应绝对值 ≥ 真实效应（{ipl['real']*100:+.1f}%），即真实效应与噪声不可区分。脚本 compute_its.py。")
R["its_rev"] = im["effect_pct"]; R["its_nonfest"] = inf["effect_pct"]
PN = g["panel"]; SG = g["segments"]["segs"]
NM = {"f_summer": "夏日恋语", "f_wc": "世界杯+深海", "f_circus": "马戏", "f_anniv": "周年", "f_post": "周年节后 3 天"}
prow2 = []
for k in NM:
    a1 = PN["ly|+海妖上新期"][k]; a2 = PN["lp|+海妖上新期"][k]
    prow2.append([NM[k], f"{a1['eff']*100:+.1f}%（{a1['ci'][0]*100:+.0f}% ~ {a1['ci'][1]*100:+.0f}%，p={a1['p']:.3f}）", f"{a2['eff']*100:+.1f}%（{a2['ci'][0]*100:+.0f}% ~ {a2['ci'][1]*100:+.0f}%，p={a2['p']:.3f}）"])
v_panel = table(["节日", "对流水（95% CI，p）", "对付费人数（95% CI，p）"], prow2,
    f"服×日面板：{PN['n_servers']} 服 / {PN['n_obs']:,} 观测，05-01~10-07；log(1+y) ~ 服固定效应 + 服龄周数 + 星期几 + 各节日期 + 海妖上新期，按服聚类标准误。各节日落在不同服龄上，所以服龄曲线与节日效应可分开估。脚本 compute_panel.py。") + table(
    ["时段", "类型", "日均流水", "日均付费人数", "流水每周变化", "付费人数每周变化"],
    [[esc(x["seg"]), esc(x["kind"]), money(x["rev_daily"]), f"{x['payers_daily']:,}", f"{x['rev_wk']*100:+.1f}%", f"{x['payers_wk']*100:+.1f}%"] for x in SG],
    "96 服大盘分段（未剥服龄）：5~7 月新服爬坡、07-20~07-30 见顶，之后自然下滑。脚本 compute_segments.py。")
pc = PN["ly|+海妖上新期"]["f_circus"]; pa = PN["ly|+海妖上新期"]["f_anniv"]; pp = PN["ly|+海妖上新期"]["f_post"]
PA = g["payer_arpu"]; pa_pre = sum(x["payer_arpu"] for x in PA if x["start"] in ("2026-08-21", "2026-08-28")) / 2
v_arpc = table(["周起始", "天", "付费人数（周去重）", "<b>ARPC</b>（流水 ÷ 付费人数）", "vs 节前两周", "其中节日", "其中非节日"],
    [[esc(x["start"][5:]), str(x["days"]), f"{x['payers']:,}", f"<b>${x['payer_arpu']:.1f}</b>" + (f"（7 天折算 ${x['payer_arpu']*7/x['days']:.1f}）" if x["days"] != 7 else ""),
      f"{(x['payer_arpu']*7/x['days'])/pa_pre*100-100:+.0f}%", f"${x['payer_arpu_fest']:.1f}", f"${x['payer_arpu_nonfest']:.1f}"] for x in PA],
    "ARPC = 付费玩家 ARPU = 该周流水 ÷ 该周去重付费人数（用户 10-08 定为核心指标）；96 服；节前两周 = 08-21 / 08-28 两周均值。脚本 compute_payer_arpu.py。")
AT = g["arpc_trend"]; atf = AT["fits"]["马戏后 3 周"]; atl = AT["fits"]["节前所有无节日周"]
v_arpc_tr = table(["周起始", "类型", "付费人数", "ARPC（折 7 天）", "其中节日", "其中非节日"],
    [[esc(x["start"][5:]), esc(x["kind"]), f"{x['payers']:,}", f"${x['arpc']:.1f}", f"${x['arpc_fest']:.1f}", f"${x['arpc_nonfest']:.1f}"] for x in AT["weeks"]],
    "第一批 96 服（用户定；补批服未开完不看），06-05 起每 7 天，与周年 D0 对齐。") + table(
    ["节前趋势拟合", "ARPC 每周", "周年 1", "周年 2", "周年 3", "周年 4", "10-02 起"],
    [[esc(k), f"{v['weekly_change']*100:+.1f}%"] + [f"{x['diff']*100:+.0f}%" for x in v["segs"]] for k, v in AT["fits"].items()],
    "各节日周实际 ARPC vs 节前 ARPC 趋势外推（log-linear）。节前 ARPC 一直在涨（低付费先流失、留下的更能花），8 月底已走平，所以「马戏后 3 周」(+2.4%/周) 最贴近节前真实走势，长窗口外推会高估。脚本 compute_arpc_trend.py。")
R["arpc_w1"] = PA[[x["start"] for x in PA].index("2026-09-04")]["payer_arpu"]
AR = g["arpu"]; ai0 = AR["its"]["arpu"]["基础"]["anniv"]; ai1 = AR["its"]["arpu"]["+海妖上新期"]["anniv"]
apr = AR["its"]["payrate"]["+海妖上新期"]; app = AR["its"]["arppu"]["+海妖上新期"]; adau = AR["its"]["dau"]["+海妖上新期"]
v_arpu = table(["周起始", "天", "日均 DAU", "ARPU（流水 ÷ DAU）", "付费率（付费人数 ÷ DAU）", "ARPPU"],
    [[esc(r["start"][5:]), str(r["days"]), f"{r['dau']:,.0f}", f"${r['arpu']:.2f}", f"{r['payrate']*100:.2f}%", f"${r['arppu']:.1f}"] for r in AR["weekly"]],
    "96 服；DAU = ods_user_login 当日去重；周从 09-04 起每 7 天切，10-02 起含节后 3 天。") + table(
    ["指标", "模型", "节前趋势/周", "马戏期", "周年期（95% CI）", "节后 3 天"],
    [[nm, sp, f"{o['trend_weekly']*100:+.1f}%", f"{o['circus']['eff']*100:+.0f}%（p={o['circus']['p']:.3f}）", f"{o['anniv']['eff']*100:+.0f}%（{o['anniv']['ci'][0]*100:+.0f}% ~ {o['anniv']['ci'][1]*100:+.0f}%，p={o['anniv']['p']:.3f}）", f"{o['post']['eff']*100:+.0f}%（p={o['post']['p']:.3f}）"]
     for yk, nm in (("arpu", "ARPU"), ("payrate", "付费率"), ("arppu", "ARPPU"), ("dau", "DAU")) for sp, o in AR["its"][yk].items()],
    "中断时间序列：log(指标) ~ 趋势 + 星期几 + 马戏期(08-01~08-13) + 周年期 + 节后 [+ 海妖上新期]，Newey-West 7 阶；窗口 08-01~10-07。脚本 compute_arpu.py。")
AF = g["arpc_final"]; af = AF["第一批 96 服"]; afc = AF["两节日交集服"]; CW = g["crowd2w"]
v_final = table(["服段", "马戏节日期 ARPC", "周年节日期 ARPC", "周年 vs 马戏", "节日部分", "非节日部分", "按周对齐"],
    [[f"{k}（{v['n_servers']} 服）", f"${v['马戏']['arpc']:.1f}", f"<b>${v['周年']['arpc']:.1f}</b>", f"<b>{v['lift']['arpc']*100:+.1f}%</b>",
      f"${v['马戏']['fest']:.1f} → ${v['周年']['fest']:.1f}", f"${v['马戏']['nonfest']:.1f} → ${v['周年']['nonfest']:.1f}（{v['lift']['nonfest']*100:+.1f}%）",
      f"W1 {v['lift']['w1']*100:+.0f}% / W2 {v['lift']['w2']*100:+.0f}%"] for k, v in AF.items()],
    "🔒 最终核对标准（用户 10-08 定）：本次节日期 ARPC vs 上次节日期 ARPC。ARPC = 每周流水 ÷ 每周去重付费人数，各自 D0 开场时刻起每 7 天切，节日周对齐取平均。主口径第一批 96 服；交集服为稳健性（96 服里部分服没开马戏，会摊薄马戏的节日部分）。两次节日之间 ARPC 有结构性上涨（低付费先流失），也计在提升里。脚本 compute_arpc_final.py。")
nfk = [k for k in CW if k != "★节日包"]
v_crowd = table(["大类（非节日包）", "节前两周 ARPC", "周年四周平均", "差额（每人每周）"],
    [[esc(k), f"${v['pre']:.1f}", f"${v['fest']:.1f}", f"{v['diff']:+.1f}"] for k, v in sorted(CW.items(), key=lambda kv: kv[1]["diff"])] +
    [["<b>非节日合计</b>", f"${sum(CW[k]['pre'] for k in nfk):.1f}", f"${sum(CW[k]['fest'] for k in nfk):.1f}", f"<b>{sum(CW[k]['diff'] for k in nfk):+.1f}</b>"]],
    "第一批 96 服；节前两周 = 08-21~09-04；每类只算非节日包；÷ 每周去重付费人数。海妖（斯库拉 08-20 上新）、相册（节前活动）属基线偏高。脚本 compute_crowd2w.py。")
R["arpc_lift"] = af["lift"]["arpc"]
kpi = f"""<div class='kpis'>
<div class='kpi'><div class='k'>节日流水（31天·96服）</div><div class='v'>{money(fr)}</div><div class='s'>{tot['fbuyers']:,} 人买过 · 占同期付费玩家 {pct(tot['fbuyers'], tot['payers'])}</div></div>
<div class='kpi'><div class='k'>节日占大盘</div><div class='v'>{share*100:.1f}%</div><div class='s'>9 月目标 30%；一期 {pct(phase['P1']['frev'],phase['P1']['rev'])} → 四期 {pct(phase['P4']['frev'],phase['P4']['rev'])}</div></div>
<div class='kpi'><div class='k'>节日每服每天 vs 马戏</div><div class='v'>${a_spd:.0f} vs ${c_spd:.0f}</div><div class='s'>同 {ncom} 服 · {(a_spd/c_spd-1)*100:+.0f}%</div></div>
<div class='kpi'><div class='k'>🔒 ARPC vs 上次节日（马戏）</div><div class='v'>{af['lift']['arpc']*100:+.1f}%</div><div class='s'>${af['马戏']['arpc']:.1f} → ${af['周年']['arpc']:.1f}（96 服）；62 共同服 {afc['lift']['arpc']*100:+.1f}%</div></div>
<div class='kpi'><div class='k'>节日期付费人数 vs 节前趋势</div><div class='v'>{min(fp4)*100:+.0f}% ~ {max(fp4)*100:+.0f}%</div><div class='s'>流水 vs 趋势 {min(fr4)*100:+.0f}% ~ {max(fr4)*100:+.0f}%；节前付费人数每周 {TS['payers']['weekly_change']*100:+.1f}%</div></div>
<div class='kpi bad'><div class='k'>节后 3 天流水 vs 趋势</div><div class='v'>{post_r*100:+.0f}%</div><div class='s'>付费人数 {post_p*100:+.0f}%（10-05~07，待复核）</div></div></div>"""

# 分期表
prow = []
for p in PH:
    r = phase[p]
    prow.append([PHN[p], money(r["rev"]), f"{r['payers']:,}", money(r["frev"]), money(r["frev"] / DAYS[p]), pct(r["frev"], r["rev"]), f"{r['fbuyers']:,}",
                 pct(r["fbuyers"], r["payers"]), f"${r['frev']/r['payers']:.1f}", f"${r['frev']/r['fbuyers']:.1f}"])
prow.append(["<b>全程 09-04~10-04</b>", money(ar), f"{tot['payers']:,}", money(fr), money(fr / 31), pct(fr, ar), f"{tot['fbuyers']:,}", pct(tot["fbuyers"], tot["payers"]), f"${fr/tot['payers']:.1f}", f"${fr/tot['fbuyers']:.1f}"])
v_phase = table(["分期", "大盘流水", "付费人数N", "节日流水", "节日日均", "节日占比", "节日买家", "节日付费率", "付费玩家ARPU", "ARPPU"], prow,
                "服段 96 服；窗口 = 各期北京 08:00 切；分母 N = 该期全游戏付费人数；节日付费率 = 节日买家 ÷ N，付费玩家 ARPU = 节日流水 ÷ N，ARPPU = 节日流水 ÷ 节日买家。一期 10 天，比较看日均。")

brow = []
names = {-2: "08-21~08-27（前）", -1: "08-28~09-03（前）", 0: "09-04~09-10", 1: "09-11~09-17", 2: "09-18~09-24", 3: "09-25~10-01", 4: "10-02~10-04（3天）"}
for b in [-2, -1, 0, 1, 2, 3, 4]:
    r = blocks[b]; d = 3 if b == 4 else 7
    brow.append([names[b], money(r["rev"] / d * 7), money(r["fest"] / d * 7), money(r["siren"] / d * 7), money(r["other"] / d * 7), f"{r['payers']:,}"])
v_base = table(["7 天块", "大盘（折 7 天）", "节日", "海妖线", "其他常规", "付费人数"], brow,
               "只用周年 96 服（用户定：没开节日的服不算）。块从 09-04 08:00 起每 7 天切；10-02~10-04 只有 3 天，按 7 天折算。")
oth = sorted(g["other_split"], key=lambda r: r["dur"] - r["pre"])[:10]
v_other = table(["分类", "周年前两周", "周年头两周", "变化"], [[esc(f"{r['t1']}·{r['t2']}"), money(r["pre"]), money(r["dur"]), money(r["dur"] - r["pre"])] for r in oth],
                "非节日、非海妖流水，按 dim_iap 分类；前 = 08-21~09-04，后 = 09-04~09-18，96 服。")
pre2 = sum(blocks[b]["rev"] for b in pre); dur2 = blocks[0]["rev"] + blocks[1]["rev"]
R["pre2"] = round(pre2); R["dur2"] = round(dur2)

crow = [["节日流水（每服每天）", f"${a_spd:.1f}", f"${c_spd:.1f}", f"{(a_spd/c_spd-1)*100:+.0f}%"],
        ["节日占大盘", pct(cm["frev"], cm["rev"]), pct(cc["frev"], cc["rev"]), f"{(a_sh-c_sh)*100:+.1f}pt"],
        ["节日礼包数", str(g["meta"]["anniv_packs"]), str(g["meta"]["circus_packs"]), ""],
        ["窗口", "31 天", "14 天", ""]]
v_circus = table(["指标（同 62 服）", "周年", "马戏", "差"], crow, f"两边清单交集 {ncom} 服。付费率因窗长不同不比。")

def rsplit(rows):
    d = {r["rb"]: r for r in rows}; t = sum(r["frev"] for r in rows); o = []
    for k in ["超R", "大R", "中R", "小R", "非R"]:
        r = d.get(k, {"payers": 0, "frev": 0, "fbuyers": 0}); o.append((k, r))
    return o, t
ra, ta = rsplit(g["r_total"]); rc, tc = rsplit(g["c_r_total"])
rrow = [[k, f"{a['payers']:,}", pct(a['fbuyers'], a['payers'], 0), money(a['frev']), (f"${a['frev']/a['payers']:.1f}" if a['payers'] else "–"), (f"${a['frev']/a['fbuyers']:.0f}" if a['fbuyers'] else "–"), pct(a['frev'], ta, 0), pct(c['frev'], tc, 0)] for (k, a), (_, c) in zip(ra, rc)]
v_r = table(["R级", "周年付费人数N", "节日付费率", "节日流水", "付费玩家ARPU", "ARPPU", "周年流水占比", "马戏流水占比"], rrow, "周年：96 服、09-04~10-04 全窗；分母 N = 该 R 级全窗全游戏付费人数（合计 3,689）；付费率 = 节日买家 ÷ N，ARPU = 节日流水 ÷ N。马戏：87 服、07-31~08-13，只比各 R 级占比（服段和窗长都不同，绝对值不比）。R 级 = 开始前一天快照 + 累充兜底。")
ca = g["conc_common"]; cc2 = g["c_conc_common"]; pcd = {r["ph"]: r for r in g["conc_phase"]}
crow2 = [         ["节日花费 ≥$585 的人 / 流水占比", f"{ca['n585']} 人 / {pct(ca['r585'], ca['rev'])}", f"{cc2['n585']} 人 / {pct(cc2['r585'], cc2['rev'])}"],
         ["<$50 的人数占比 / 流水占比", f"{pct(ca['n_lt50'], ca['users'])} / {pct(ca['r_lt50'], ca['rev'])}", f"{pct(cc2['n_lt50'], cc2['users'])} / {pct(cc2['r_lt50'], cc2['rev'])}"],
         ]
v_conc = table(["集中度（同 62 服）", "周年（31天）", "马戏（14天）"], crow2, f"两边清单交集 {ncom} 服；每人节日花费按各自全窗合计。⚠️ 窗长 31 天 vs 14 天，周年更容易过 $585，只作参考。")

overall = chapter("all", "一、整体：节日做大了，托住了在下滑的大盘，但没拉高",
    f"节日 31 天卖了 <b>{money(fr)}</b>，占大盘 <b>{share*100:.1f}%</b>，基本打到 9 月 30% 的目标；同服段每服每天比马戏高 <b>{(a_spd/c_spd-1)*100:.0f}%</b>。"
    f"96 服大盘节前就在下滑：付费人数每周 {TS['payers']['weekly_change']*100:+.1f}%、流水每周 {TS['rev']['weekly_change']*100:+.1f}%（<a href='#all-1'>看趋势</a>）。对比这条趋势线，<b>节日期间付费人数被托住</b>（四周比趋势 {', '.join(f'{x*100:+.0f}%' for x in fp4)}），<b>流水基本贴着趋势走</b>（{', '.join(f'{x*100:+.0f}%' for x in fr4)}），没变差也没拉高；但做显著性检验（<a href='#all-1'>看检验</a>），<b>节日对大盘没有显著拉升</b>（效应 {im['effect_pct']*100:+.0f}%，95% CI {im['ci_pct'][0]*100:+.0f}% ~ {im['ci_pct'][1]*100:+.0f}%），<b>非节日流水显著 {inf['effect_pct']*100:+.0f}%</b>，节日收入基本是替代：英雄线（剔除节日包后）比趋势少 {money(-UC['英雄线']['gap'])}，节日收入大部分是替代；且节日结束后英雄线没有反弹，下滑不全是节日造成的。<b>风险在节后</b>：10-05~07 付费人数 {post_p*100:+.0f}%、流水比趋势 {post_r*100:+.0f}%，节日托住的人一结束就掉了（只有 3 天，待复核）。", "y",
    [("分期总览", f"一期最强（日均 {money(phase['P1']['frev']/10)}、占比 {pct(phase['P1']['frev'],phase['P1']['rev'])}），二到四期日均都落在 {money(min(phase[p]['frev']/7 for p in PH[1:]))}～{money(max(phase[p]['frev']/7 for p in PH[1:]))}，开箱首轮之后就没有再打出同等量级的模块。", v_phase),
     ("最终核对：ARPC vs 上次节日", f"<b>周年节日期 ARPC ${af['周年']['arpc']:.1f}，比马戏 ${af['马戏']['arpc']:.1f} 高 {af['lift']['arpc']*100:.1f}%</b>（62 个两次都开节日的服 {afc['lift']['arpc']*100:+.1f}%）；节日部分 ${af['马戏']['fest']:.1f} → ${af['周年']['fest']:.1f}，非节日部分 {af['lift']['nonfest']*100:+.1f}%。", v_final),
     ("挤压（对比节前两周）", f"每个付费玩家每周在<b>英雄养成（英雄系）上少花 ${-CW['英雄系']['diff']:.1f}</b>（${CW['英雄系']['pre']:.1f} → ${CW['英雄系']['fest']:.1f}），是需要优先处理的挤压（见 ROI 平衡方案）；英雄线自身也在衰减，差额不全是节日挤的，不推替代比例（10-08 用户订正）。英雄皮肤 {CW['英雄皮肤']['diff']:+.1f} 属节日外显的正常挤压；海妖、相册主要是节前基线偏高", v_crowd),
     ("ARPC 自身趋势", f"ARPC 节前<b>没有衰减</b>：6 月初 $50 → 8 月底约 $100（低付费先流失），8 月底已走平（马戏后 3 周每周 {atf['weekly_change']*100:+.1f}%）。对比这条趋势，周年四周 {' / '.join(f'{x["diff"]*100:+.0f}%' for x in atf['segs'][:4])}：<b>前两周贴着趋势，第三周起 ARPC 第一次掉头往下</b>，节后（10-02 起）{atf['segs'][4]['diff']*100:+.0f}%。即节日没把 ARPC 拉到趋势之上，后半程 ARPC 开始衰减。", v_arpc_tr),
     ("ARPC 走势", f"核心指标 ARPC（流水 ÷ 去重付费人数）：节前从 7 月底 $64 涨到 8 月底约 ${pa_pre:.0f}（低付费先流失），已走平；<b>周年第一周 ${R['arpc_w1']:.0f}（{R['arpc_w1']/pa_pre*100-100:+.0f}%），之后逐周回落，第三、四周已低于节前</b>；非节日 ARPC 从 ${pa_pre:.0f} 掉到 $68~83，节日部分 $25~35 / 人 / 周，大部分是替代；节后（7 天折算）比节前低约 10%。", v_arpc),
     ("ARPU 走势", f"按用户要求的主口径：<b>大盘下滑来自 DAU（每周 {adau['trend_weekly']*100:+.0f}%，导量减少），节日对 DAU 没有显著影响</b>；<b>ARPU（流水 ÷ DAU）在周年期被抬高</b>：基础模型 {ai0['eff']*100:+.0f}%（p={ai0['p']:.2f}）、控制海妖上新期后 {ai1['eff']*100:+.0f}%（95% CI {ai1['ci'][0]*100:+.0f}% ~ {ai1['ci'][1]*100:+.0f}%，p={ai1['p']:.3f}），来自 ARPPU（{app['anniv']['eff']*100:+.0f}%），付费率没被节日拉动；<b>节后付费率 {apr['post']['eff']*100:+.0f}%（p<0.001）断崖</b>，节日一停付费玩家就停手。", v_arpu),
     ("剥离服龄", f"大盘 5~7 月是新服爬坡、7 月底见顶，之后的下滑主要是服龄曲线。剥掉服龄后：马戏对流水 {pc['eff']*100:+.0f}%（p={pc['p']:.2f}）、周年 {pa['eff']*100:+.0f}%（p={pa['p']:.2f}），<b>都不显著——节日既没拉高大盘，也没抑制住衰减</b>；只有夏日恋语对付费人数显著 +17%；<b>周年节后 3 天流水 {pp['eff']*100:+.0f}%（p={pp['p']:.2f}）显著下跌</b>。", v_panel),
     ("显著性检验", f"主口径（加海妖上新期）：周年期对大盘效应 {im['effect_pct']*100:+.1f}%（95% CI {im['ci_pct'][0]*100:+.0f}% ~ {im['ci_pct'][1]*100:+.0f}%，p={im['p']:.2f}），三种设定置信区间都含 0 ⇒ <b>节日没有显著拉高大盘</b>；非节日流水 {inf['effect_pct']*100:+.0f}%（CI {inf['ci_pct'][0]*100:+.0f}% ~ {inf['ci_pct'][1]*100:+.0f}%，p<0.001）⇒ <b>节日显著替代了常规付费</b>（约 {money(-inf['uplift_usd'])}，与节日收入同量级）；节后 3 天 {im['post_pct']*100:+.0f}%（p={im['post_p']:.3f}）显著。", v_its),
     ("节日净拉升", f"按统一口径，节日净拉升短基线 {money(us['net_uplift'])}、长基线 {money(ul['net_uplift'])}（节后 3 天再 {money(us['post_gap'])} ~ {money(ul['post_gap'])}）。拆开看，海妖（斯库拉上新）和相册（活动）的落差是基线期内容高峰，扣掉后短基线净拉升约 {money(adj)}；英雄线（剔除节日包）比趋势少 {money(-UC['英雄线']['gap'])}，是被挤占的主体。<b>结论：节日收入大部分是替代，净拉升在 0 到约 {money(adj)} 之间</b>。", v_uplift + v_ucat),
     ("节前趋势对比", f"节前三周已经在掉；节日四周付费人数一路高于趋势、流水贴着趋势；节日最后 3 天流水比趋势 {end_r*100:+.0f}%，节后 3 天 {post_r*100:+.0f}%、付费人数从节日末周日均 {segavg['09-25~10-01 周年4']['payers']} 人掉到 {segavg['10-05~10-07 节后3天']['payers']} 人。", v_trend),
     ("大盘拆分", f"周年前两周大盘 {money(pre2)}，周年头两周 {money(dur2)}（{(dur2/pre2-1)*100:+.0f}%），基本持平；后两周继续走低。每人每周花费周年第一周 ${blocks[0]['rev']/blocks[0]['payers']:.0f}（周年前 ${pre_arpu:.0f}），之后逐周回落到 ${blocks[3]['rev']/blocks[3]['payers']:.0f}；付费人数延续周年前的下滑。KPI 的周均 = 前 4 个完整 7 天块平均，不含 10-02~10-04 那 3 天。", v_base),
     ("谁被挪了", "常规流水下降是全面的，跌得最多的是英雄系弹窗、英雄皮肤、英雄 BP、英雄储蓄罐，说明玩家这个月的钱从英雄养成转到了节日；相册那一块是周年前刚好有活动，属于自然回落。", v_other),
     ("对比马戏", f"同 {ncom} 服：节日每服每天 ${a_spd:.0f} vs ${c_spd:.0f}，节日占比 {pct(cm['frev'],cm['rev'])} vs {pct(cc['frev'],cc['rev'])}。节日本身确实比马戏强。", v_circus),
     ("R级结构", "两届节日的 R 级结构几乎一样：超R 和中R 各拿三成多，小R 不到一成。周年没有改变谁在买。", v_r),
     ("集中度", f"同 {ncom} 服：周年节日花费 ≥$585 的 {ca['n585']} 人拿走 {pct(ca['r585'],ca['rev'])}，马戏 {cc2['n585']} 人 / {pct(cc2['r585'],cc2['rev'])}；但窗长 31 天 vs 14 天，周年天然更容易过线，只能说头部更深是方向性的。<$50 的人占 {pct(ca['n_lt50'],ca['users'])}、只贡献 {pct(ca['r_lt50'],ca['rev'])}。", v_conc)],
    "来源：①X3_周年庆_付费结构_20260923（中期快照）②ActvOnline 100601 白名单@origin/master ③compute.py / compute_base.py / compute_other.py / compute_common.py，跑数 2026-10-08。",
    "节日占比目标（30%）基本达到；按「节日把基本盘拉动了没有」的靶，对比节前趋势是<b>托住了付费人数、流水持平趋势</b>，没有拉高。节后 3 天掉到趋势下方，是下一个要盯的问题。")

# ================= 设计 vs 实际 =================
part = {r["cfg"]: r for r in g.get("actv_part", [])}
design = [
    ("福箱开箱 ×2 池", "W1-W2 凌霜 / W3-W4 柳柳", "池1 09-04~09-14、池2 09-21~09-28；二期整周没有开箱（设计已调整，文档未同步）", "c"),
    ("大富翁 ×4 期", "一周一期", "四期都开了，W1 09-07 才开、W2 09-16 才开，中间各空 2 天", "g"),
    ("弹珠", "W2，载体=新海妖皮肤", "09-14~09-21 开了；海妖皮肤改到挖孔榜（设计已调整，文档未同步）", "c"),
    ("挖孔", "W4，载体=周年行军皮", "09-28~10-05 开了；榜奖改成海妖皮肤", "g"),
    ("外圈内圈（寻宝）", "W4，内圈大奖=海妖主城皮", "开了，但只卖 $1.3k，寻宝券锚点 $0；门票阶梯礼包主动砍掉", "r"),
    ("集市兑换 ×2", "跟开箱池", "两期都开了；期 2 回收多补钻石（已处理）", "y"),
    ("节日 BP ×2", "W1-W2 / W3-W4", "福箱 BP 跨 09-04~09-28 一个实例，礼包只在一期、三期卖", "g"),
    ("特殊 BP ×2（星光）", "W2 挂弹珠 / W4 挂寻宝", "W2 开了（$8.4k）；W4 主动砍掉（收深度，0 参与）", "c"),
    ("扭蛋机 ×2", "W2 / W4", "两次都开了，但每次只卖 $1.3~1.5k", "y"),
    ("签到 ×2 / 累充 ×2", "W1 / W3", "都开了；寻宝累充 100602 误开过一次（已处理）", "g"),
    ("周卡", "仅 W2", "实际放在 W4，替代当周的每日礼包（设计调整）", "c"),
    ("每日礼包", "W1 / W3 两期", "实际开了一~三期；W4 按设计换成周卡，每日礼包 09-28~09-29 误上约 1 天（$364）后撤下", "c"),
    ("拜访礼包", "W4 跟海盗主题", "实际 09-19~09-28", "y"),
    ("装饰阶梯", "仅 W3", "主动不上（0 参与，后续也不做）；装饰礼包只在 09-04 卖了几小时", "c"),
    ("许愿池", "W3", "实际一期、三期都开", "g"),
    ("抢购 ×2", "W1 / W3 周末", "按排期开了", "g"),
    ("皮肤直售（加做）", "—", "赛米拉/玛琳娜 $99.99 + 中秋月影 $49.99，卖 $24.2k", "g"),
]
drow = [[esc(a), esc(b), c, f"<span class='tag {tone(t)}'>{'按设计' if t=='g' else '有偏差' if t=='y' else '主动调整' if t=='c' else '没落地'}</span>"] for a, b, c, t in design]
v_design = table(["设计动作", "设计", "实际", "判定"], drow, "设计来源：KB\\产出-数值设计\\X3_周年庆\\_周年庆_配置任务书_v0.1.md；实际 = 数仓成交 + ods_user_activity 参与。")
R["design_miss"] = sum(1 for d in design if d[3] == "r"); n_des = sum(1 for d in design if '加做' not in d[0])
design_ch = chapter("design", "二、设计 vs 实际：4 个动作没落地",
    f"{n_des} 个设计动作里，<b>{R['design_miss']} 个没落地或严重缩水</b>（<a href='#design-0'>看对账表</a>）：只有外圈内圈（寻宝）只卖了 $1.3k，是形式本身没卖动。星光 W4、门票阶梯、装饰阶梯是主动砍掉的；二期不开箱、海妖皮改投挖孔、W4 用周卡替代每日礼包是设计调整（文档未同步），都不算在内。W4 每日礼包误上约 1 天（$364）后撤下。", "r",
    [("对账表", "绿色按设计，橙色时间或载体有改动 / 主动调整，红色没落地。二期整周没有开箱、海妖皮肤改投挖孔榜，是设计调整但排期文档没同步更新；下次调整要同步改文档，否则回归对账会误判。", v_design)],
    "来源：①配置任务书 v0.1 ②ActvOnline@origin/master ③ods_user_activity 参与 + 成交，跑数 2026-10-08。",
    f"落地 {n_des-R['design_miss']}/{n_des}（另有加做的皮肤直售）；没落地的 {R['design_miss']} 个动作都在四期，四期日均是四期里最低的。")

# ================= 模块章 =================
def mtab(mds, phs):
    rows = []
    for md in mds:
        for p in phs:
            x = mrow(md, p)
            if x: rows.append([esc(md), PHS[p], x["win"], f"{x['den']:,}", money(x["rev"]), f"{x['u']:,}", pct(x["u"], x["den"]), f"${x['arpu']:.2f}", f"${x['arppu']:.1f}", f"{x['rep']:.2f}", money(x["max"])])
    return table(["模块", "期", "实际窗口（首末成交）", "分母N", "收入", "买家", "付费率", "付费玩家ARPU", "ARPPU", "单/人", "单人最高"], rows,
                 "服段 96 服。窗口 = 该模块在该期的首末成交时刻（北京时间）；分母 N = 同窗 96 服全游戏付费人数；付费率 = 买家 ÷ N，付费玩家 ARPU = 收入 ÷ N，ARPPU = 收入 ÷ 买家。")

kx1, kx3 = mrow("开箱豪礼连锁", "P1"), mrow("开箱豪礼连锁", "P3")
line1 = sum(mp[("P1", m)]["rev"] for m in ["开箱豪礼连锁", "钥匙锚点", "福箱通行证"]); line3 = sum(mp[("P3", m)]["rev"] for m in ["开箱豪礼连锁", "钥匙锚点", "福箱通行证"])
R["box_p1"] = line1; R["box_p3"] = line3
BO = {r["seg"]: r for r in g["box_overlap"]}; bo_h = BO["a.池1≥$585"]
v_bo = table(["池 1 花费分档", "人数", "池 2 回购人数", "回购率", "池 1 花费", "池 2 花费", "池 2 ≥ 池 1 的人"],
    [[esc(k[2:]), f"{r['users']:,}", f"{r['back']:,}", pct(r['back'], r['users'], 0), money(r['p1']), money(r['p2']), str(r['p2_ge_p1'])] for k, r in sorted(BO.items())],
    "开箱线 = 开箱豪礼连锁 + 钥匙锚点 + 福箱通行证；池 1 = 09-04~09-14，池 2 = 09-21~09-28；96 服；「池 1 没买」行的回购人数 = 池 2 新买家。")
box = chapter("box", "三、开箱线（福箱池1 凌霜 / 池2 柳柳）",
    f"开箱是全节第一大线：一期 {money(line1)}，三期复开只剩 {money(line3)}（日均 {(line3/7)/(line1/10)*100-100:+.0f}%；池1 09-04~09-14、池2 09-21~09-28，<a href='#box-0'>看对比</a>）。复开没有新人进来：连锁第 1 档买家 384 → 93，但留下的人更深（ARPPU ${kx1['arppu']:.0f} → ${kx3['arppu']:.0f}）。", "y",
    [("一期 vs 三期", f"付费玩家 ARPU 从 ${kx1['arpu']:.2f} 掉到 ${kx3['arpu']:.2f}，买家 {kx1['u']} → {kx3['u']}，三期只有 {pct(kx3['u'],kx3['den'])} 的付费玩家买开箱。", mtab(["开箱豪礼连锁", "钥匙锚点", "福箱通行证"], ["P1", "P3"])),
     ("池1买家回购", f"池 1 花费 ≥$585 的 {bo_h['users']} 人里 {bo_h['back']} 人回来买池 2（{pct(bo_h['back'],bo_h['users'],0)}），但只花了池 1 的 {bo_h['p2']/bo_h['p1']*100:.0f}%；小R基本没回来，池 2 新买家只有 {BO['d.池1没买']['users']} 人。用户判断：两池都是礼服主题的重度皮肤，同主题第二款区分度不够，头部付费意愿明显下降。", v_bo),
     ("连锁留存", "两期断崖都在第 1→2 档（$4.99 → $9.99），只剩 37-40%；三期 $99.99 加档还有 19 人，说明复开留下的是冲榜头部。", chain_table(["211110", "211112", "211114", "211116", "211118", "211120"], ["P1", "P3"])),
     ("头部", f"一期节日花费 ≥$585 的有 {pcd['P1']['n585']} 人、拿走该期 {pct(pcd['P1']['r585'],pcd['P1']['rev'])}；三期 {pcd['P3']['n585']} 人、{pct(pcd['P3']['r585'],pcd['P3']['rev'])}。W1 冲榜细节见 X3_周年庆_开箱头部付费_20260910。",
      table(["期", "节日买家", "≥$585 人数", "≥$585 流水占比", "Top20 花费线"], [[PHS[p], f"{pcd[p]['users']:,}", str(pcd[p]['n585']), pct(pcd[p]['r585'], pcd[p]['rev']), money(pcd[p]['top20_line'])] for p in PH], "按每人该期全部节日花费分层，非榜单名次。"))],
    "来源：①X3_周年庆_开箱头部付费_20260910（W1 D0-D6）②Pack 211110-120 / 130061-67 @origin/master ③compute.py，跑数 2026-10-08。",
    "首轮达到（拉深 + 拉宽都有）；复开<b>只达到一半</b>：头部回来了但只花池 1 的四分之一，腰部基本没回来。原因有两层：①（用户判断）两池都是周年宴会正装，同主题重度皮肤区分度不够；②（数据）没回购的 20 个头部在池 2 开之前的空档期全游戏花费就跌到节前的 0.33 倍，是池 1 花透了；历届换了主题的相邻开箱也同样 -56%（情人节→春节）。同主题贡献多少拆不出，深挖见 开箱复开衰减\\README.md。")

mono = ["巡游通行证", "大富翁成就礼包", "存钱罐", "大富翁罗盘连锁", "航海抽奖券"]
mono_ph = {p: sum(mp.get((p, m), {"rev": 0})["rev"] for m in mono) for p in PH}
R["mono"] = mono_ph
monopoly = chapter("mono", "四、大富翁线（W1-W4 四期）",
    f"大富翁是全节最稳的底盘：四期分别 {', '.join(money(mono_ph[p]) for p in PH)}（W1 09-07~09-14、W2 09-16~09-21 只有 5 天、W3 09-21~09-28、W4 09-28~10-05）。按各自窗口算，成就礼包付费玩家 ARPU 四期 {' / '.join('$'+format(mrow('大富翁成就礼包',p)['arpu'],'.2f') for p in PH)}，<b>多期连开没有衰减</b>（<a href='#mono-0'>看四期指标</a>）。", "g",
    [("四期指标", "通行证每期 $9.7-11.7k、按各自窗口付费率 19-22%，是买家最多的付费件；存钱罐、罗盘连锁每期都有固定一批人买。", mtab(mono, PH)),
     ("通行证档位", "每期都是 $19.99 至尊档买的人比 $9.99 高级档多，玩家直接买满。", chain_table(["130057", "130058", "130068", "130069", "130059", "130060", "130076", "130077"], PH, False) + "<p class='note'>130068/69 的配置名也写「W1-W2 凌霜」，实际在二期售卖（Pack.Name 撞名，日报已按售卖期归入巡游通行证）。</p>"),
     ("罗盘连锁", "罗盘连锁到第 3 档（$19.99）只剩 10-15%，$99.99 档四期几乎没人买；它是常驻复用包，自带底噪。", chain_table(["207104", "207106", "207108", "207110", "207112", "207130"], PH))],
    "来源：①X3_周年庆_大富翁三期衰减_20260923（W1/W2 FINAL）②AchievePack / ActvVoyage / Pack @origin/master ③compute.py，跑数 2026-10-08。",
    "达到。多期重开每期都有新的通行证和成就阶梯，购买理由在续，四期没有衰减。")

dz = mrow("弹珠直购连锁", "P2"); xg = mrow("星光巡演BP", "P2"); za = mrow("弹珠锚点", "P2") or {"rev": 0, "u": 0}
pin = chapter("pin", "五、弹珠线（二期：弹珠直购 + 星光 BP）",
    f"弹珠（直购连锁 + 锚点）和星光 BP（09-14~09-21）合计 {money(dz['rev']+xg['rev']+za['rev'])}，撑起了没有开箱的二期（<a href='#pin-0'>看指标</a>）。星光 BP 付费率 {pct(xg['u'],xg['den'])}，买家数在周年新增形式里仅次于挖孔；W4 第二次星光按计划砍掉（收深度）。", "y",
    [("二期指标", f"弹珠直购 {dz['u']} 人、ARPPU ${dz['arppu']:.0f}；弹珠锚点（庆典弹珠 13045-49，原日报漏圈，10-08 补）{money(za['rev'])}；星光 BP {xg['u']} 人、ARPPU ${xg['arppu']:.0f}。", mtab(["弹珠直购连锁", "弹珠锚点", "星光巡演BP", "扭蛋券礼包", "皮肤礼包"], ["P2"])),
     ("弹珠连锁留存", "第 1→2 档留存 36%，$99.99 两档合计 15 人，深度有限。", chain_table(["231602", "231604", "231606", "231608", "231610", "231612"], ["P2"])),
     ("星光 BP 档位", "通行票 238 人、贵宾席 215 人，$49.99 解锁 34 人。", chain_table(["820021", "820022", "820029"], ["P2"], False))],
    "来源：①无往期（周年新增形式）②Pack 231602-612 / 820021-39、ActvOnline 108202/108203 @origin/master ③compute.py + 参与口径，跑数 2026-10-08。",
    "二期达到了「补位」的目的；原设计的海妖皮肤载体没上，所以只算部分达到。")

gd2, gd4 = mrow("扭蛋券礼包", "P2"), mrow("扭蛋券礼包", "P4")
GR = g["gacha_runs"]; g0 = GR[0]; arpu = [x["rev"] / x["payers"] for x in GR]
v_runs = table(["次数", "买券人数", "流水", "当期付费人数N", "付费率", "付费玩家ARPU", "vs 第1次", "ARPPU", "参与抽奖人数", "人均抽掉的币"],
    [[esc(x["run"]), f"{x['buyers']:,}", money(x["rev"]), f"{x['payers']:,}", pct(x["buyers"], x["payers"]), f"${x['rev']/x['payers']:.2f}", f"{(x['rev']/x['payers'])/arpu[0]*100-100:+.0f}%" if i else "—", f"${x['rev']/x['buyers']:.1f}", f"{x['drawers']:,}", f"{x['coins']/x['drawers']:.0f}"] for i, x in enumerate(GR)],
    "共同 62 服；各取扭蛋实际开放 7 天（马戏 08-07~08-14、周年 09-14~09-21、09-28~10-05），窗长对齐；扭蛋券包 = 节日券包 + 常驻 13034-38；分母 N = 同窗同服段全游戏付费人数；参与 = 消耗节日扭蛋币 1211 的人。")
cmc = {r["md"]: r for r in g["c_mod_common"]}; amc = {r["md"]: r for r in g["mod_common"]}
cg = cmc.get("扭蛋券礼包", {"rev": 0, "u": 0}); ag = amc.get("扭蛋券礼包", {"rev": 0, "u": 0})
gacha = chapter("gacha", "六、扭蛋线（二期 / 四期）",
    f"扭蛋是马戏才搬进来的新形式，周年是第 2、3 次开。同 {ncom} 服、同 7 天比，付费玩家 ARPU 第 1 次 ${arpu[0]:.2f} → 第 2 次 ${arpu[1]:.2f}（{arpu[1]/arpu[0]*100-100:+.0f}%）→ 第 3 次 ${arpu[2]:.2f}（{arpu[2]/arpu[0]*100-100:+.0f}%）：<b>首次新鲜感过后衰减很快，第二次就掉了四成多</b>（<a href='#gacha-0'>看三次对比</a>）。周年两次合计 {money(gd2['rev']+gd4['rev'])}（96 服，含常驻扭蛋券包）。付费率只有 {pct(gd2['u'],gd2['den'])} / {pct(gd4['u'],gd4['den'])}。", "r",
    [("三次对比", f"参与抽奖的人也在少（{GR[0]['drawers']:,} → {GR[1]['drawers']:,} → {GR[2]['drawers']:,}），但留下的人抽得更多（人均 {GR[0]['coins']/GR[0]['drawers']:.0f} → {GR[2]['coins']/GR[2]['drawers']:.0f} 币）：免费部分越玩越熟，付费转化跟不上。周年二期同周有弹珠、四期同周有挖孔，可能被分流（未验证）。转化分档见 扭蛋转化\\README.md。", v_runs),
     ("两期指标", "二期买家 188 人、四期 106 人（含常驻券包）；$4.99 / $9.99 低档撑起了大部分买家。", mtab(["扭蛋券礼包"], ["P2", "P4"])),
     ("档位", "$49.99、$99.99 两档每期只有个位数买家。", chain_table(["13042", "13043", "13044"], ["P2", "P4"]))],
    "来源：①马戏日报对比侧（扭蛋券 $5.0k/219 人，87 服口径，仅来源引用；正文对比用 62 服）②Pack 13042-44、ActvOnline 101033/101035 @origin/master ③compute.py，跑数 2026-10-08。",
    f"没有达到。首次（马戏）之后衰减很快：第 2 次付费玩家 ARPU {arpu[1]/arpu[0]*100-100:+.0f}%、第 3 次 {arpu[2]/arpu[0]*100-100:+.0f}%。万圣只开一次、换新奖池。原因推测是没有独立外显大奖（未验证）。")

dk = mrow("挖孔寻宝", "P4")
dig = chapter("dig", "七、挖孔线（四期·海底探秘）",
    f"挖孔（09-28~10-05）卖 {money(dk['rev'])}（<a href='#dig-0'>看指标</a>），<b>付费率 {pct(dk['u'],dk['den'])} 是全节所有模块单期最高</b>，但 ARPPU 只有 ${dk['arppu']:.0f}：拉宽有效、拉深不足。前 20 名（拿海妖皮肤）贡献约 40%。", "y",
    [("四期指标", "挖孔是四期最大的模块；买家 831 人，比四期任何其他模块多一倍以上。", mtab(["挖孔寻宝", "大富翁成就礼包", "巡游通行证"], ["P4"])),
     ("直售连锁", "$0.99 首档 655 人，到 $4.99 只剩 14%，$49.99 以上只有 6 人。", chain_table([str(i) for i in range(208501, 208508)], ["P4"])),
     ("已有深挖", "关卡漏斗（L11 33% → L21 4%）、排行榜（前 20 占 39.5%）、海妖皮肤触达（仅 19 人）、本服榜价格节（建议 $100）、体验版放 L20，详见 <b>KB\\产出-数据分析\\X3_周年庆_挖孔分R_20261008\\README.md</b>。", "")],
    "来源：①X3_周年庆_挖孔分R_20261008 ②ActvDigKeysLevel / Rank 2085 / Pack 2085xx @origin/master ③compute.py + 挖孔目录脚本，跑数 2026-10-08。",
    "拉宽达到；拉深没达到（中段两道墙 L7-11、L12-16 卡住大部分付费玩家）。")

xb = mrow("寻宝豪礼阶梯", "P4"); cx = cmc.get("寻宝豪礼阶梯", {"rev": 0}); cxt = cmc.get("寻宝门票特惠", {"rev": 0}); ax = amc.get("寻宝豪礼阶梯", {"rev": 0})
treasure = chapter("treasure", "八、寻宝线（四期·外圈内圈）",
    f"寻宝四期（09-28~10-05）只卖 {money(xb['rev'])}（{xb['u']} 人，付费率 {pct(xb['u'],xb['den'])}），门票特惠和寻宝券锚点都是 $0，门票阶梯礼包主动砍掉；挂在寻宝上的星光 W4 是主动砍掉的深度，寻宝只剩豪礼阶梯一条付费线。同 {ncom} 服：周年 {money(ax['rev'])} vs 马戏同形式（豪礼阶梯 + 门票特惠）{money(cx['rev']+cxt['rev'])}（周年 7 天 vs 马戏 14 天窗口，窗长不同仅参考；<a href='#treasure-0'>看指标</a>）。", "r",
    [("指标", f"付费玩家 ARPU 只有 ${xb['arpu']:.2f}，同期挖孔是 ${mrow('挖孔寻宝','P4')['arpu']:.2f}。", mtab(["寻宝豪礼阶梯", "挖孔寻宝"], ["P4"])),
     ("档位", "只有 $4.99 首档在卖（90 人下了 148 单，BuyCount=1 是刷新周期内限购、可复购），往上几乎没有。订单层单价与标价一致，配置里 14 个发寻宝券（1228/1208）的礼包只有这 5 个有成交，没有漏圈。", chain_table(["81341", "81343", "81345", "81347", "81349"], ["P4"]) +
      table(["没卖出去的件", "状态"], [["寻宝门票特惠 81323-25", "$0"], ["寻宝券锚点 130079-83", "$0"], ["门票阶梯 103104", "0 参与（主动砍掉）"], ["星光集结 W4 108203", "0 参与（主动砍掉）"]]))],
    "来源：①马戏日报对比侧 ②ActvOnline 103103/103104/108203、Pack 81323-49 / 130079-83 @origin/master ③compute.py + 参与口径，跑数 2026-10-08。",
    "没有达到。门票阶梯、星光 W4 都主动砍掉后，寻宝只剩豪礼阶梯一条付费线；内圈大奖海妖主城皮没形成购买理由（未验证）。")

shelf_m = ["每日礼包", "限时抢购", "节日周卡", "拜访礼包", "许愿池", "装饰礼包", "皮肤礼包"]
dd = {p: mrow("每日礼包", p) for p in PH}
shelf = chapter("shelf", "九、货架（每日 / 抢购 / 周卡 / 拜访 / 许愿池 / 皮肤直售）",
    f"货架里最大的是皮肤直售 {money(mall['皮肤礼包']['rev'])} 和每日礼包 {money(mall['每日礼包']['rev'])}。每日礼包一期付费率 {pct(dd['P1']['u'],dd['P1']['den'])}，二、三期 14% 左右，四期按设计由周卡替代（每日礼包 09-28 08:05 ~ 09-29 09:34 误上约 1 天后撤下）；装饰阶梯主动不上（<a href='#shelf-1'>看每日礼包</a>）。", "y",
    [("各模块分期", "限时抢购两次各约 $1.6k、40 人上下；拜访 13 人；许愿池三期比一期少八成。⚠️ 装饰礼包（约 8 小时）、拜访二期（约 1.5 天）、每日礼包四期（约 1 天）、限时抢购（约 2 天）窗口很短，分母小，付费率会偏高，别和 7 天模块直接比。", mtab(shelf_m, PH)),
     ("每日礼包", "每期第 1 天买的人最多，第 2 天掉到六成左右；W4 是误上（按设计 W4 用周卡替代），第 2 天撤下后为 0。",
      chain_table([str(i) for i in range(800015, 800020)], ["P1"]) + chain_table([str(i) for i in range(800025, 800030)], ["P2"]) +
      chain_table([str(i) for i in range(800020, 800025)], ["P3"]) + chain_table([str(i) for i in range(800030, 800035)], ["P4"])),
     ("周卡", "周卡四期才开，$9.99 档 58 人、$49.99 全档 27 人。", chain_table(["2026114", "2026115", "2026116", "2026117"], ["P4"], False)),
     ("皮肤直售", "赛米拉 $99.99 在二期卖 38 人、玛琳娜 $99.99 在四期卖 34 人，中秋月影 $49.99 一期 108 人后逐期递减。", chain_table(["19242", "19243", "19244", "19245", "19246"], PH, False))],
    "来源：①马戏日报对比侧 ②Pack 8000xx / 2111xx / 20261xx / 192xx、ActvOnline 102995-998 @origin/master ③compute.py + 参与口径，跑数 2026-10-08。",
    "皮肤直售达到；每日礼包三期都达到（W4 按设计换周卡）；装饰阶梯主动不上。")

# ================= 建议 =================
sugg = table(["优先级", "建议", "依据"], [
    ["<span class='tag bad'>P0</span>", "上线后第 1 天按「参与口径」核每个活动是否开出来、窗口对不对", "W4 每日礼包误上约 1 天；节日结束时间日报写错 3 天；设计调整后排期文档没同步，回归对账靠人工逐条澄清"],
    ["<span class='tag bad'>P0</span>", "节日回归第一靶 = 节日服大盘 vs 节前趋势（不是 vs 节前平均）；万圣紧接周年，先看节后这几天的掉落会不会延续", f"节前付费人数每周 {TS['payers']['weekly_change']*100:+.1f}%；节日期托住、节后 3 天流水 {post_r*100:+.0f}%"],
    ["<span class='tag warn'>P1</span>", "开箱别留空周；复开要换新大奖并补腰部（$20-100）目标", f"二期没开箱；复开买家 384 → 93、ARPU {kx1['arpu']:.1f} → {kx3['arpu']:.1f}"],
    ["<span class='tag warn'>P1</span>", "挖孔：L20 放海妖 7 天体验、本服榜 $100 低档海妖皮，打中段两道墙", "付费率 38% 最高但 ARPPU $20；L11 → L21 到达率 33% → 4%"],
    ["<span class='tag warn'>P1</span>", "扭蛋、寻宝不再单独占一周：要么配专属外显大奖，要么并进主线当消耗出口", f"同 {ncom} 服同 7 天：扭蛋付费玩家 ARPU 第 1 次 ${arpu[0]:.2f} → 第 2 次 ${arpu[1]:.2f} → 第 3 次 ${arpu[2]:.2f}；寻宝 {money(ax['rev'])} vs 马戏 {money(cx['rev']+cxt['rev'])}（窗长不同，仅参考）"],
    ["<span class='tag ok'>P2</span>", "大富翁多期连开继续沿用，作为每期底盘", f"四期每期 {money(min(mono_ph.values()))}~{money(max(mono_ph.values()))}，无衰减"],
], "")

todo = table(["待人工补充", "说明"], [
    ["2105947 是否就是「超哥」号", "数据上是内部号（757 单标价 $42k、实付 0），已从全部口径剔除；需人工确认账号归属"],
    ["W4 每日礼包误上的环节", "用户确认 W4 按设计不上每日礼包（用周卡替代）；09-28~09-29 误上约 1 天的原因待查。星光 W4 / 门票阶梯 / 装饰阶梯已确认是主动砍"],
    ["节后掉落是不是持续", "10-05~07 只有 3 天，且万圣 10-16 才开、中间是空窗；下周按同口径复跑 compute_daily.py + compute_trend.py 复核"],
    ["节日净拉升的精确值", f"没有无节日对照服，只能用节前趋势外推给区间（0 ~ 约 {money(adj)}）；英雄线剔除节日包后比趋势少 23%~40% 的节日收入量级，但节后没反弹，结构性下滑与挤占拆不开。按人群切有回归均值偏差，已弃用"],
    ["寻宝（外圈内圈）设计预期", "没找到该模块的流水预期，按马戏同形式对照"],
], "")

body = overall + design_ch + box + monopoly + pin + gacha + dig + treasure + shelf
html_out = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>X3 周年庆整体回归</title><style>
:root{{--bg:#f7f7f5;--card:#fff;--fg:#1d1d1f;--mut:#666;--line:#e3e3e0;--c1:#3b6fd8;--ok:#1f8a4c;--warn:#c27a00;--bad:#c2372f;--okb:#e8f5ec;--warnb:#fff5e0;--badb:#fdecea;--blue:#eaf1fd}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#151517;--card:#1f1f22;--fg:#ececec;--mut:#a0a0a0;--line:#333;--c1:#6d98ef;--okb:#16301f;--warnb:#33290f;--badb:#3a1a18;--blue:#1b2740}}}}
:root[data-theme="dark"]{{--bg:#151517;--card:#1f1f22;--fg:#ececec;--mut:#a0a0a0;--line:#333;--c1:#6d98ef;--okb:#16301f;--warnb:#33290f;--badb:#3a1a18;--blue:#1b2740}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif}}
main{{max-width:1080px;margin:0 auto;padding:24px 16px 60px}} h1{{font-size:24px;margin:0 0 6px}} h2{{font-size:19px;margin:0 0 10px}}
section{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px;margin:18px 0}}
.lead{{font-size:16px;background:var(--card);border-left:4px solid var(--warn);padding:12px 16px;border-radius:6px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:16px 0}}
.kpi{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px}} .kpi .k{{color:var(--mut);font-size:13px}} .kpi .v{{font-size:24px;font-weight:700}} .kpi .s{{color:var(--mut);font-size:12px}}
.kpi.bad .v{{color:var(--bad)}}
.big{{padding:10px 14px;border-radius:6px;margin-bottom:8px}} .big.ok{{background:var(--okb);border-left:4px solid var(--ok)}} .big.warn{{background:var(--warnb);border-left:4px solid var(--warn)}} .big.bad{{background:var(--badb);border-left:4px solid var(--bad)}}
.small{{background:var(--blue);border-left:4px solid var(--c1);padding:8px 12px;border-radius:6px;margin:8px 0}}
.goal{{margin:6px 0 10px}} .caps{{display:flex;flex-wrap:wrap;gap:6px}} .cap{{border:1px solid var(--line);background:var(--bg);color:var(--fg);border-radius:999px;padding:4px 12px;cursor:pointer;font-size:13px}}
.cap.on{{background:var(--c1);color:#fff;border-color:var(--c1)}} .view{{display:none}} .view.on{{display:block}}
.tw{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;font-size:13px;margin:8px 0}} th,td{{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;white-space:nowrap}} th{{color:var(--mut);font-weight:600}}
.note,.src{{color:var(--mut);font-size:12px}} .tag{{padding:1px 8px;border-radius:999px;font-size:12px}} .tag.ok{{background:var(--okb);color:var(--ok)}} .tag.warn{{background:var(--warnb);color:var(--warn)}} .tag.bad{{background:var(--badb);color:var(--bad)}}
.chart{{width:100%;max-width:640px}} .chart .lab,.chart .val{{font-size:12px;fill:var(--fg)}}
nav a{{color:var(--c1);margin-right:10px;font-size:13px;text-decoration:none}}
</style></head><body><main>
<h1>X3 周年庆整体回归（09-04 ~ 10-05）</h1>
<p class="note">96 服 · 31 天 · 四期按实际成交分界 · 对照马戏节 · 生成于 2026-10-08 · FINAL</p>
<div class="lead"><b>一句话：</b>周年节日卖了 {money(fr)}、占大盘 {share*100:.1f}%。大盘下滑来自 DAU（导量减少，每周约 {adau['trend_weekly']*100:+.0f}%），节日抑制不了；但节日把每个活跃玩家的付费（ARPU = 流水 ÷ DAU）抬高了约 {ai0['eff']*100:+.0f}% ~ {ai1['eff']*100:+.0f}%（来自 ARPPU），节后付费率断崖 {apr['post']['eff']*100:+.0f}%。节日内部非节日流水显著 -36%，节日收入基本是替代。开箱首轮和大富翁是支柱；扭蛋、寻宝没卖动。</div>
{kpi}
<nav>{''.join(f"<a href='#{i}'>{t}</a>" for i,t in [('all','整体'),('design','设计对账'),('box','开箱'),('mono','大富翁'),('pin','弹珠'),('gacha','扭蛋'),('dig','挖孔'),('treasure','寻宝'),('shelf','货架'),('sugg','建议')])}</nav>
{body}
<section id="sugg"><h2>十、下期建议</h2>{sugg}<h2 style="margin-top:18px">待人工补充</h2>{todo}</section>
<section><h2>口径附录</h2><p class="note">大盘问题的主口径 = 96 服 ARPU（流水 ÷ DAU）近两个月走势 + 中断时间序列（用户 10-08 定：导量期人数变化大，看 ARPU 才能剥掉人数）。服段：周年 96 服（D35+）；跟马戏比用两边交集 {ncom} 服；判大盘涨跌只用 96 服。窗口：09-04 08:00 → 10-05 08:00（北京），四期按各模块首末成交分界。收入 = sum(pay_price)、pay_status=1，剔除实付为 0 的测试单（主要是 2105947）。分母：分期总览 / R 级表 = 该期（全窗）该服段全游戏付费人数；第三到九章模块表 = 该模块在该期首末成交之间（自身窗口）的 96 服全游戏付费人数。R 级 = 开始前一天快照 + 累充兜底。节日礼包 = 累充 100601 白名单 + 挖孔 6 包 + 寻宝门票特惠，共 {g['meta']['anniv_packs']} 包。完整口径见同目录 口径统一.md。</p></section>
</main><script>
function showView(id){{const v=document.getElementById(id);if(!v||!v.classList.contains('view'))return;const sec=v.closest('section');
sec.querySelectorAll('.view').forEach(x=>x.classList.toggle('on',x===v));sec.querySelectorAll('.cap').forEach(b=>b.classList.toggle('on',b.dataset.v===id));}}
document.addEventListener('click',e=>{{const a=e.target.closest('a[href^="#"]');if(a)showView(a.getAttribute('href').slice(1));}});
document.querySelectorAll('.caps').forEach(c=>c.addEventListener('click',e=>{{const b=e.target.closest('.cap');if(!b)return;const ch=c.dataset.ch;
c.querySelectorAll('.cap').forEach(x=>x.classList.toggle('on',x===b));document.querySelectorAll('#'+ch+' .view').forEach(v=>v.classList.toggle('on',v.id===b.dataset.v));}}));
</script></body></html>"""
open(os.path.join(D, "X3周年庆整体回归_FINAL.html"), "w", encoding="utf-8").write(html_out)
json.dump(R, open(os.path.join(D, "rendered.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("OK", len(html_out))
