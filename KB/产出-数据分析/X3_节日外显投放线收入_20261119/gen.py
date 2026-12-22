# -*- coding: utf-8 -*-
"""读 gt.json 渲染「近三节日外显投放线收入」单文件 HTML + rendered.json，末尾 audit。运行：python -X utf8 gen.py
颜色（用户 11-19）：对上一个节日 ARPU 涨 ≥5% 标红、跌 ≥10% 标绿，其余不标。"""
import json, os, html
D = os.path.dirname(os.path.abspath(__file__))
g = json.load(open(os.path.join(D, "gt.json"), encoding="utf-8"))
gr = json.load(open(os.path.join(D, "gt_r.json"), encoding="utf-8"))   # 投放线 × R级（compute_r.py）
RB = gr["rlevel_order"]
import datetime as _dt
def _days(t0, t1): return round((_dt.datetime.strptime(t1, "%Y-%m-%d %H:%M") - _dt.datetime.strptime(t0, "%Y-%m-%d %H:%M")).total_seconds() / 86400, 1)
FESTS = ["周年", "万圣", "黑五"]
PREVF = {"万圣": "周年", "黑五": "万圣"}
ORDER = ["英雄线·开箱", "英雄线·第二抽奖", "海妖线·挖孔", "外显直售", "主城线", "行军线", "集卡册", "专属商店(混合)", "猜酒杯线", "大富翁线", "货架"]
XMAS = {"英雄线·开箱": "英雄 A 线（福箱）", "英雄线·第二抽奖": "英雄 B 线（打飞艇）", "海妖线·挖孔": "挖孔海妖", "外显直售": "至尊装扮直购 / 返场阶梯",
        "主城线": "预购 / 圣诞寻宝", "行军线": "战车抽奖", "集卡册": "集卡册×纪念卡", "猜酒杯线": "猜酒杯（阶段1）", "大富翁线": "大富翁 + 异族", "货架": "每日 / 抢购 / 许愿池"}
WHAT = {  # 当期对应玩法（用户 11-19：每条线要标当期是哪个活动）
    "英雄线·开箱": {"周年": "开箱豪礼", "万圣": "夜玫瑰福箱", "黑五": "艾琳娜福箱"},
    "英雄线·第二抽奖": {"周年": "星光弹珠", "万圣": "阿迪娜弹弹乐", "黑五": "星璃老虎机"},
    "海妖线·挖孔": {"周年": "挖孔寻宝", "黑五": "深渊探宝"},
    "外显直售": {"周年": "皮肤礼包", "万圣": "哈妮 / 露娜典藏 + 万圣之约", "黑五": "黑天鹅 / 秋林宁芙典藏 + 黑金至尊直购"},
    "主城线": {"周年": "寻宝 + 拜访 / 装饰礼包", "万圣": "万圣预购", "黑五": "黑五预购"},
    "行军线": {"黑五": "省省卡"}, "集卡册": {"黑五": "黑金鉴藏册"}, "专属商店(混合)": {"黑五": "3735 黑五特惠"},
    "猜酒杯线": {"万圣": "船长的酒窖"}, "大富翁线": {"周年": "巡游大富翁", "万圣": "航海之路", "黑五": "航海之路"},
    "货架": {"周年": "每日 / 抢购 / 许愿池 / 扭蛋 / 周卡", "万圣": "每日 / 抢购 / 许愿池 / 扭蛋", "黑五": "每日 / 抢购 / 许愿池"}}
rendered = {}

def met(tag, f, ln):
    R = g["fest"][f][tag]; row = next((l for l in R["lines"] if l["ln"] == ln), None)
    if not row: return None
    P = row["own_payers"] if tag == "full" else R["total"]["payers"]
    v = dict(rev=row["rev"], u=row["u"], P=P, arpu=round(row["rev"] / P, 2), pr=round(100 * row["u"] / P, 1), arppu=round(row["rev"] / row["u"], 1),
             share=round(100 * row["rev"] / R["fest"]["rev"], 1), win=(row.get("own_t0", "")[5:], row.get("own_t1", "")[5:]),
             days=_days(row["own_t0"], row["own_t1"]) if tag == "full" else 6)
    rendered[f"{tag}|{f}|{ln}"] = v
    return v

def color(tag, f, ln, v):
    if f != "黑五" or tag == "full": return ""   # 用户 11-19：只标当期（黑五 vs 万圣）；自窗口各线天数不同，不标色（11-19 复检 block）
    p = PREVF.get(f); r = met(tag, p, ln) if p else None
    if not r or not r["arpu"]: return ""
    d = v["arpu"] / r["arpu"] - 1
    return "up" if d >= 0.05 else ("down" if d <= -0.10 else "")

def table(tag):
    hdr = "".join(f"<th colspan='4'>{f}</th>" for f in FESTS)
    sub = "".join("<th>收入</th><th>付费率</th><th>ARPU</th><th>ARPPU</th>" for _ in FESTS)
    body = []
    for ln in ORDER:
        tds, anyv = [], False
        for f in FESTS:
            v = met(tag, f, ln)
            if v:
                anyv = True; c = color(tag, f, ln, v)
                w = f"<small>{v['win'][0]}~{v['win'][1]}（{v['days']} 天）</small>" if tag == "full" else f"<small>占节日 {v['share']}%</small>"
                tds.append(f"<td class='r'><b>${v['rev']:,.0f}</b><small class='what'>{html.escape(WHAT.get(ln, {}).get(f, ''))}</small>{w}</td><td class='r'>{v['pr']}%</td><td class='r {c}'><b>${v['arpu']:.2f}</b></td><td class='r'>${v['arppu']:.0f}</td>")
            else:
                has_full = tag == "d6" and met("full", f, ln)
                tds.append(f"<td class='na' colspan='4'>{'前 6 天无成交（后开）' if has_full else '本期无此线'}</td>")
        if anyv:
            body.append(f"<tr><td><b>{html.escape(ln)}</b><small>圣诞对应：{html.escape(XMAS.get(ln, '—'))}</small></td>{''.join(tds)}</tr>")
    tot = []
    for f in FESTS:
        R = g["fest"][f][tag]; P = R["total"]["payers"]; fr = R["fest"]["rev"]
        rendered[f"{tag}|{f}|节日合计"] = dict(rev=fr, payers=P)
        c = ""
        if f == "黑五" and tag == "d6":   # 用户 11-19：合计也标（只标当期）；全节日三期天数不同不标
            Rp = g["fest"]["万圣"][tag]; d = (fr / P) / (Rp["fest"]["rev"] / Rp["total"]["payers"]) - 1
            c = "up" if d >= 0.05 else ("down" if d <= -0.10 else "")
        tot.append(f"<td class='r'><b>${fr:,.0f}</b></td><td class='r'>{round(100*R['fest']['u']/P,1)}%</td><td class='r {c}'><b>${fr/P:.2f}</b></td><td class='r'>${fr/R['fest']['u']:.0f}</td>")
    den = (" / ".join(f"{f} {g['fest'][f][tag]['total']['payers']:,}" for f in FESTS))
    body.append(f"<tr class='tot'><td><b>节日合计</b><small>分母：{den}</small></td>{''.join(tot)}</tr>")
    return f"<div class='wrap'><table><thead><tr><th rowspan='2'>投放线</th>{hdr}</tr><tr>{sub}</tr></thead><tbody>{''.join(body)}</tbody></table></div>"

def bars():
    rows = [ln for ln in ORDER if any(met("d6", f, ln) for f in FESTS)]
    W, rh = 760, 24
    tot = {f: round(g["fest"][f]["d6"]["fest"]["rev"] / g["fest"][f]["d6"]["total"]["payers"], 2) for f in FESTS}   # 节日合计（用户 11-19 加）
    mx = max([met("d6", f, ln)["arpu"] for ln in rows for f in FESTS if met("d6", f, ln)] + list(tot.values()))
    colr = {"周年": "#7a8fb3", "万圣": "#d08a17", "黑五": "#555"}; y = 4; out = []
    for ln in ["节日合计"] + rows:
        out.append(f"<text x='0' y='{y+14}' class='lb'>{html.escape(ln)}</text>"); y += 20
        for f in FESTS:
            v = {"arpu": tot[f]} if ln == "节日合计" else met("d6", f, ln); a = v["arpu"] if v else 0
            pf = PREVF.get(f); pv = ({"arpu": tot[pf]} if ln == "节日合计" else met("d6", pf, ln)) if pf else None
            pct = ""   # 用户 11-19：对上一个节日的增长 %，没有对比的不写；颜色同表（涨 ≥5% 红、跌 ≥10% 绿）
            if v and pv and pv["arpu"]:
                d = a / pv["arpu"] - 1; cl = ("up" if d >= 0.05 else ("down" if d <= -0.10 else "")) if f == "黑五" else ""   # 颜色只标当期，同表
                pct = f"<tspan class='pc {cl}'>（{'+' if d >= 0 else ''}{100*d:.0f}% vs {pf}）</tspan>"
            w = 0 if not v else max(2, (W - 260) * a / mx)
            out.append(f"<text x='14' y='{y+14}' class='sm'>{f}</text><rect x='60' y='{y+2}' width='{w:.1f}' height='15' rx='3' fill='{colr[f]}'/>"
                       f"<text x='{66+w:.1f}' y='{y+14}' class='sm'>{'$%.2f' % a if v else '无'}{pct}</text>"); y += rh
        y += 8
    return f"<svg viewBox='0 0 {W} {y}' width='100%' role='img' aria-label='前 6 天各线 ARPU'>{''.join(out)}</svg>"

def rcell(tag, f, ln, rb):
    T = gr["fest"][f][tag][rb]; x = T["lines"].get(ln)
    if not x or not x.get("u") and not x.get("rev"): return None
    P = x["own_payers"] if tag == "full" else T["payers"]
    tot = sum(gr["fest"][f][tag][b]["lines"].get(ln, {}).get("rev", 0) for b in RB)
    v = dict(u=x["u"], rev=x["rev"], P=P, pr=round(100 * x["u"] / P, 1) if P else 0, arpu=round(x["rev"] / P, 2) if P else 0, share=round(100 * x["rev"] / tot) if tot else 0)
    rendered[f"r|{tag}|{f}|{ln}|{rb}"] = v
    return v

def rtable(tag, lines):
    rows = []
    for ln in lines:
        fs = [f for f in FESTS if (met(tag, f, ln) if tag == "d6" else (met(tag, f, ln) and not met("d6", f, ln)))]
        for i, f in enumerate(fs):
            m0 = met(tag, f, ln)
            lab = (f"<td rowspan='{len(fs)}'><b>{html.escape(ln)}</b><small>圣诞对应：{html.escape(XMAS.get(ln, '—'))}</small></td>" if i == 0 else "")
            win = f"<small>{m0['win'][0]}~{m0['win'][1]}（{m0['days']} 天）</small>" if tag == "full" else ""
            tds = []
            for rb in RB:
                v = rcell(tag, f, ln, rb)
                if not v: tds.append("<td class='na'>—</td>"); continue
                c = ""
                if tag == "d6" and f == "黑五":   # 同档 黑五 vs 万圣，口径同上
                    p = rcell("d6", "万圣", ln, rb)
                    if p and p["arpu"]: d = v["arpu"] / p["arpu"] - 1; c = "up" if d >= 0.05 else ("down" if d <= -0.10 else "")
                tds.append(f"<td class='r {c}'><b>${v['arpu']:.2f}</b><small>付费率 {v['pr']}% · 占 {v['share']}%</small></td>")
            rows.append(f"<tr>{lab}<td>{f}<small class='what'>{html.escape(WHAT.get(ln, {}).get(f, ''))}</small>{win}</td>{''.join(tds)}</tr>")
    hdr = "".join(f"<th>{rb}</th>" for rb in RB)
    return f"<div class='wrap'><table><thead><tr><th>投放线</th><th>节日</th>{hdr}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>"

def rden(tag):
    return " / ".join(f"{f}：" + "、".join(f"{rb} {gr['fest'][f][tag][rb]['payers']:,}" for rb in RB) for f in FESTS)

T6 = table("d6"); TF = table("full"); BAR = bars()
R6 = rtable("d6", [ln for ln in ORDER if any(met("d6", f, ln) for f in FESTS)])
RF = rtable("full", [ln for ln in ORDER if any(met("full", f, ln) and not met("d6", f, ln) for f in FESTS)])
# ---------- 五、每日充值任务达成率（11-19 用户要：黑五新增第 2 档，单独一个对比点）----------
gc = json.load(open(os.path.join(D, "gt_cum.json"), encoding="utf-8"))
TK = {t["ao"]: t for t in gc["tasks"]}
def crate(t, k, rb):
    a = t["agg"][rb]; v = a[k] / a["payer_days"] if a["payer_days"] else 0
    rendered[f"cum|{t['ao']}|{k}|{rb}"] = dict(n=a[k], den=a["payer_days"], rate=round(v, 4)); return v
def ccol(v, p):
    if not p: return ""
    d = v / p - 1; return "up" if d >= 0.05 else ("down" if d <= -0.10 else "")
def ctable(bf, hw):
    b, h = TK[bf], TK[hw]; rows = []
    for rb in RB + ["合计"]:
        h1, b1, h2, b2 = crate(h, "t1", rb), crate(b, "t1", rb), crate(h, "t2", rb), crate(b, "t2", rb)
        lab = f"<b>{rb}</b>" if rb == "合计" else rb
        trc = " class='tot'" if rb == "合计" else ""
        rows.append(f"<tr{trc}><td>{lab}<small>付费人天 万圣 {h['agg'][rb]['payer_days']:,} / 黑五 {b['agg'][rb]['payer_days']:,}</small></td>"
                    f"<td class='r'>{100*h1:.1f}%</td><td class='r {ccol(b1, h1)}'><b>{100*b1:.1f}%</b></td>"
                    f"<td class='r'>{100*h2:.1f}%<small>{h['agg'][rb]['t2']:,} 人天</small></td><td class='r {ccol(b2, h2)}'><b>{100*b2:.1f}%</b><small>{b['agg'][rb]['t2']:,} 人天</small></td>"
                    f"<td class='r {ccol(b2, h2)}'><b>{(100*(b2/h2-1)) if h2 else 0:+.0f}%</b><small>{100*(b2-h2):+.1f} 个点</small></td></tr>")
    return (f"<div class='wrap'><table><thead><tr><th rowspan='2'>R 级</th><th colspan='2'>第 1 档：当天买 1 个 ≥$4.99 礼包</th>"
            f"<th colspan='2'>第 2 档：当天节日包 ≥${b['t2']//10}（黑五新增）</th><th rowspan='2'>第 2 档增幅<br>（黑五 ÷ 万圣 − 1）</th></tr>"
            f"<tr><th>万圣 {hw}</th><th>黑五 {bf}</th><th>万圣自然达成</th><th>黑五 {bf}</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>")
def _inc(bf, hw, rb):
    b_, h_ = crate(TK[bf], "t2", rb), crate(TK[hw], "t2", rb); return f"{100*(b_/h_-1):+.0f}%" if h_ else "—"
CT1 = ctable("103912", "103907"); CT2 = ctable("103911", "103908")
gv = json.load(open(os.path.join(D, "gt_cum_rev.json"), encoding="utf-8"))
def revtab():
    rows = []
    for ao, lab in (("103912", "随黑五累充 $50/天"), ("103911", "随罗盘累充 $20/天")):
        v = gv[ao]; t = v["tiers"]
        rows.append(f"<tr><td><b>{lab}</b><small>{v['days']} 天窗口</small></td><td class='r'><b>{v['total']['extra_per_day']:g}</b> 人/天<small>"
                    + " · ".join(f"{rb} {t[rb]['extra_per_day']:g}" for rb in RB if t[rb]['extra_per_day']) + "</small></td>"
                    f"<td class='r'>${v['s_hit']:.0f} − ${v['s_near']:.0f}<small>刚过线 {v['n_hit']:,} 人天 / 万圣差一点 {v['n_near_hw']:,} 人天</small></td>"
                    f"<td class='r'><b>${v['total']['rev_mid_per_day']:,.0f}</b>/天</td><td class='r'>${v['total']['rev_hi_per_day']:,.0f}/天</td></tr>")
        rendered[f"cumrev|{ao}"] = v["total"]
    return ("<div class='wrap'><table style='min-width:760px'><thead><tr><th>任务</th><th>多出的达成</th><th>每人增量（刚过线 − 差一点）</th><th>中性估计</th><th>上限</th></tr></thead><tbody>"
            + "".join(rows) + "</tbody></table></div>")
CTR = revtab()
_mid = gv["103912"]["total"]["rev_mid_per_day"] + gv["103911"]["total"]["rev_mid_per_day"]
_fd = g["fest"]["黑五"]["d6"]["fest"]["rev"] / 6
# ---------- 六、节日日复购率（11-19 用户要：分 R 级 + 合计）----------
gp = json.load(open(os.path.join(D, "gt_rep.json"), encoding="utf-8"))
def rp(f, rb):
    x = gp["fest"][f]["tiers"][rb]; h = x["days_hist"]; nb = x["buyers"]
    v = dict(rate=x["rep"] / x["base"] if x["base"] else 0, base=x["base"], rep=x["rep"], buyers=nb,
             ge2=(nb - h.get("1", 0)) / nb if nb else 0, avgd=sum(int(k) * c for k, c in h.items()) / nb if nb else 0)
    rendered[f"rep|{f}|{rb}"] = dict(rep=x["rep"], base=x["base"], buyers=nb); return v
def rtab_rep():
    rows = []
    for rb in RB + ["合计"]:
        tds = []
        for f in FESTS:
            v = rp(f, rb); c = ""
            if f == "黑五":
                pv = rp("万圣", rb); c = ccol(v["rate"], pv["rate"]) if pv["base"] >= 30 else ""
            tds.append(f"<td class='r {c}'><b>{100*v['rate']:.1f}%</b><small>{v['rep']:,}/{v['base']:,}</small></td><td class='r'>{100*v['ge2']:.1f}%</td><td class='r'>{v['avgd']:.2f}<small>{v['buyers']:,} 人</small></td>")
        trc = " class='tot'" if rb == "合计" else ""
        rows.append(f"<tr{trc}><td>{'<b>合计</b>' if rb == '合计' else rb}</td>{''.join(tds)}</tr>")
    hdr = "".join(f"<th colspan='3'>{f}</th>" for f in FESTS); sub = "".join("<th>日复购率</th><th>买 ≥2 天</th><th>人均购买天数</th>" for _ in FESTS)
    day = []
    for f in FESTS:
        bd = gp["fest"][f]["tiers"]["合计"]["by_dn"]
        day.append(f"<tr><td>{f}</td>" + "".join(f"<td class='r'>{100*bd[str(n)][1]/bd[str(n)][0]:.1f}%<small>{bd[str(n)][1]:,}/{bd[str(n)][0]:,}</small></td>" for n in range(1, 6)) + "</tr>")
    return (f"<div class='wrap'><table><thead><tr><th rowspan='2'>R 级</th>{hdr}</tr><tr>{sub}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>",
            "<div class='wrap'><table style='min-width:640px'><thead><tr><th>节日（合计）</th>" + "".join(f"<th>D{n}→D{n+1}</th>" for n in range(1, 6)) + f"</tr></thead><tbody>{''.join(day)}</tbody></table></div>")
RPT, RPD = rtab_rep()
_r = {f: rp(f, "合计") for f in FESTS}
d6 = {f: g["fest"][f]["d6"] for f in FESTS}
a6 = {f: d6[f]["fest"]["rev"] / d6[f]["total"]["payers"] for f in FESTS}
page = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>节日投放线收入</title>
<style>:root{{--bg:#fbfaf7;--fg:#1d1b18;--mut:#6b665e;--line:#e6e1d8;--card:#fff;--up:#d4380d;--down:#2f8f5b}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#16151a;--fg:#ece8e1;--mut:#9a948a;--line:#2c2a31;--card:#1e1d23}}}}
:root[data-theme="dark"]{{--bg:#16151a;--fg:#ece8e1;--mut:#9a948a;--line:#2c2a31;--card:#1e1d23}}
body{{padding:24px 16px;background:var(--bg);color:var(--fg);font:14px/1.6 -apple-system,"Microsoft YaHei",sans-serif;max-width:1200px;margin:auto}}
h1{{font-size:22px;margin:0 0 6px}}h2{{font-size:18px;margin:26px 0 6px}}.note{{color:var(--mut);font-size:12px;margin:4px 0 8px}}
.big{{background:var(--card);border:1px solid var(--line);border-left:4px solid #d08a17;border-radius:10px;padding:10px 16px;margin:12px 0}}
.small{{background:var(--card);border:1px solid var(--line);border-left:4px solid #1c5cab;border-radius:10px;padding:8px 14px;margin:8px 0}}
.wrap{{overflow-x:auto;border:1px solid var(--line);border-radius:10px;background:var(--card)}}table{{border-collapse:collapse;width:100%;min-width:980px}}
th,td{{border-bottom:1px solid var(--line);padding:6px 8px;font-size:13px}}th{{font-weight:600}}td small{{display:block;color:var(--mut);font-size:11px}}small.what{{color:#1c5cab!important}}
td.r{{text-align:right;white-space:nowrap}}td.na{{color:var(--mut);text-align:center;font-size:12px}}tr.tot td{{background:var(--bg)}}
td.up b{{color:var(--up)}}td.down b{{color:var(--down)}}.lb{{font-size:13px;font-weight:700;fill:var(--fg)}}.sm{{font-size:12px;fill:var(--mut)}}.pc.up{{fill:var(--up);font-weight:700}}.pc.down{{fill:var(--down);font-weight:700}}ul{{margin:4px 0;padding-left:20px}}a{{color:#1c5cab}}</style></head><body>
<h1>近三节日 · 外显投放线收入（周年 / 万圣 / 黑五）</h1>
<p class="note">给圣诞投放线排期做依据 · 2026-11-19 · 收入＝ods_user_order sum(pay_price)，pay_status=1 且 actual_charge&gt;0 · 只圈节日付费件，私密累充是奖励不单列 · 服段：周年 96 服 / 万圣 102 服 / 黑五 93 服（各节日日报 SERVER_FILTER），只比比率不比总额 · 蓝色小字＝该节日这条线对应的活动 · <b>ARPU 颜色只标当期（黑五 对 万圣）：涨 ≥5% <span style="color:var(--up)">红</span>、跌 ≥10% <span style="color:var(--down)">绿</span></b></p>
<div class="big"><b>一句话：钱集中在「英雄开箱 + 大富翁」（全窗占节日收入 周年 68%、万圣 61%）。开箱前 6 天人均逐节日走低，但两段原因不同：周年→万圣是买的人花得少了，万圣→黑五是中R、小R 不买了。外显直售、主城、行军几乎只有超R、大R 买；中R 参与最多的是开箱（付费率 21~33%）和大富翁（21~25%），线内收入以中R 为主的是大富翁、货架、集卡册。</b>
<ul><li><a href="#d6">前 6 天</a>开箱 ARPU 周年 $21.35 → 万圣 $17.29 → 黑五 $16.02。周年→万圣：付费率 26.2% → 28.3%（反升），ARPPU $82 → $61；万圣→黑五：付费率 28.3% → 19.0%，ARPPU 回到 $84。<a href="#rtier">分 R 级</a>看，黑五掉的是中R（付费率 32% → 21%）和小R（17% → 7%），超R ARPU 也降 12%（$216 → $190），大R 反升（$55 → $73）。</li>
<li>第二抽奖（周年、万圣都开 7 天，等长可比）ARPU $7.31 → $14.23、ARPPU $43 → $90；涨在头部：超R ARPU $83 → $152，大R $24 → $65。黑五老虎机 W2 才开，暂无数。</li>
<li>大富翁前 6 天 ARPU 三期 $5.81 / $6.24 / $5.77，最大差 8.1%；线内中R 是收入最多的档（35~41%）。按中R 人均金额，开箱更高；按线内占比，集卡册（51%）、货架（42~45%）更高。</li>
<li>外显直售前 6 天 万圣 $0.52 → 黑五 $2.42；收入 68~80% 来自超R + 大R，中R 付费率 ≤3%。主城、行军同样：超R + 大R 占 71~89%，小R 付费率 ≤0.2%（周年主城前 6 天只有 $110，不计）。</li>
<li><a href="#rep">节日日复购率</a>（今天买了节日件、明天又买）黑五 57.3%，万圣 46.9%、周年 49.0%；涨在大R（68.6% → 76.4%）和中R（45.1% → 54.3%）。</li>
<li><a href="#cum">每日充值任务</a>黑五新加的第 2 档（当天节日包 $50 / $20）对比万圣同门槛自然达成，达成率增加 {_inc("103912","103907","合计")}（$50 档，大R {_inc("103912","103907","大R")}）/ {_inc("103911","103908","合计")}（$20 档，大R {_inc("103911","103908","大R")}、超R {_inc("103911","103908","超R")}）；小R 在 $20 档反而 {_inc("103911","103908","小R")}（7.4% → 4.4%）。按天估增量收入约 ${_mid:,.0f}/天（中性，偏高），占节日日收入约 {100*_mid/_fd:.0f}%。</li>
<li>黑五新开的集卡册前 6 天收入 51% 来自中R、小R 付费率 9%；周年挖孔（7 天）小R 付费率 31%、非R 22%，是各档渗透最广的线。</li></ul></div>
<h2 id="d6">一、开场前 6 天（三期同天数，主对比）</h2>
<div class="small">前 6 天每付费玩家节日收入：周年 ${a6['周年']:.2f} / 万圣 ${a6['万圣']:.2f} / 黑五 ${a6['黑五']:.2f}，黑五开局人均最高，多出来的来自集卡册（+$2.29）、外显直售（+$1.90）、行军（+$1.16）、主城（+$0.90）、货架（+$0.89）；开箱是唯一明显下滑的线。</div>
<p class="note">窗口＝各节日开始后 6×24h：周年 09-04 08:00~09-10 08:00，万圣 10-16 08:00~10-22 08:00，黑五 11-13 08:00~11-19 08:00（北京）。ARPU / 付费率分母＝窗口内该服段总付费人数；ARPPU 分母＝该线买家。</p>
{T6}
<h2>前 6 天各线 ARPU 对比图</h2>
<div class="small">节日合计黑五最高（${a6['黑五']:.2f}，对万圣 +{100*(a6['黑五']/a6['万圣']-1):.0f}%）；开箱三期依次变短，大富翁、货架三期基本持平；外显直售、主城黑五高于前两期。</div>
<p class="note">窗口同上表（各节日开场后 6×24h）；ARPU＝该线收入 ÷ 窗口内该服段总付费人数；节日合计＝全部节日付费件收入 ÷ 同一分母（与第一章表合计行一致）。括号＝对上一个节日的 ARPU 增长（万圣对周年、黑五对万圣），上一个节日没有这条线就不写；颜色只标当期（黑五 对 万圣）：涨 ≥5% 红、跌 ≥10% 绿。周年主城前 6 天只有 $110，万圣主城的 +2060% 是低基数，不说明问题。</p>
<div class="wrap" style="padding:10px">{BAR}</div>
<h2 id="full">二、全节日 · 各线自身窗口</h2>
<div class="small">按每条线自己开的那段时间算（小字＝首单~末单和天数），用来看晚开、早关的线。各线天数差很多，ARPU 随天数变大，<b>不同天数之间不比 ARPU、本表不标色</b>；天数相同可比的只有第二抽奖（周年、万圣都 7 天）：$7.31 → $14.23。挖孔（只有周年，7 天）付费率 38.5%，拉宽型。</div>
<p class="note">窗口＝该线在本节日的首单~末单（订单倒推，不是配置开关时间：首单晚于开放的线会略短；外显直售、货架由多个活动拼成，中间可能有空档）。ARPU / 付费率分母＝该窗口内该服段总付费人数；ARPPU 分母＝该线买家。黑五进行中（到 12-06），目前只有 6 天。跨节日比较以第一章前 6 天为准。</p>
{TF}
<h2>三、对圣诞投放线的含义</h2>
<ul><li><b>英雄 A 线（福箱）</b>：黑五开箱掉的是中R、小R 的参与（中R 付费率 32% → 21%、小R 17% → 7%），大R 反而买得更多；圣诞福箱要拉回中R，至尊 A 带换装主要拉头部。</li>
<li><b>英雄 B 线（打飞艇）</b>：第二抽奖挂英雄皮在万圣做到自窗 ARPU $14；打飞艇能否接近，<i>未验证</i>。</li>
<li><b>外显直售</b>：买家几乎只有超R、大R（ARPPU $70~100），返场阶梯 + 至尊装扮直购照做，但它不拉付费率。</li>
<li><b>大富翁 + 异族</b>：前 6 天 ARPU 三期最大差 8.1%，线内中R 是最大收入档，拉长到 01-07 有依据。</li>
<li><b>主城 / 行军</b>：超R、大R 专属的小线（前 6 天每付费玩家 ≤ $2.5），投放靠复用，不新增美术重注。</li></ul>
<h2 id="rtier">四、分 R 级：每条线对哪档有效、贡献多少</h2>
<div class="small">开箱、外显直售、主城、行军的钱主要来自超R + 大R（前 6 天占 68~89%，周年主城 $110 不计），第二抽奖自窗 61~71%；大富翁、货架、集卡册的最大贡献档是中R（35~51%）。黑五对万圣：开箱超R、中R、小R、非R 掉（绿），大R 涨；外显直售、主城的超R、大R、中R 都涨（红）；大富翁 ARPU 降 7.5%（$6.24 → $5.77），掉在中R、小R（$5.52 → $4.62、$1.52 → $1.07），大R 基本没变（$19.86 → $20.06）。</div>
<p class="note">每格＝该档该线 ARPU（大字）· 付费率 · 占该线收入比例。分母＝该档窗口内总付费人数（前 6 天各档人数：{rden("d6")}）。R 级＝各节日开始前一天的官方快照 dl_user_rlevel_all_info（周年 09-03 / 万圣 10-15 / 黑五 11-12），快照里没有的付费玩家按截至该日累充估档（与节日日报同一套）；官方档位区间有重叠，只比同档跨节日。颜色只标黑五 对 万圣 同档：涨 ≥5% 红、跌 ≥10% 绿。各档人数合计 = 总付费人数，已逐期校验。超R 每期只有 67~79 人，几个人的大单就能让超R 格变色，看超R 时结合付费率一起判断。</p>
{R6}
<h2>前 6 天还没开的线 · 自身窗口分 R 级</h2>
<div class="small">第二抽奖两期都开 7 天：万圣比周年涨在超R（ARPU $83 → $152）和大R（$24 → $65），中R 也涨（$5.9 → $8.5），小R 小涨（$0.97 → $1.11）；挖孔是唯一小R、非R 也大量参与的线（付费率 31% / 22%）；猜酒杯各档都有人买，中R 贡献 31%。</div>
<p class="note">窗口＝该线首单~末单（小字带天数）；分母＝该线窗口内该档总付费人数（每行窗口不同，各档人数见 gt_r.json 的 own_payers；5 档合计与第二章该格分母差 ≤2 人，因这里窗口按整分钟取）。天数不同的行之间不比 ARPU，不标色。</p>
{RF}
<h2 id="cum">五、每日充值任务达成率（黑五新增第 2 档）</h2>
<div class="small">黑五给两个每日充值任务各加了一档「当天节日包花到 $X」：随黑五累充的 $50/天、随罗盘累充的 $20/天。和万圣同门槛的自然达成比，<b>$50 档达成率增加 {_inc("103912","103907","合计")}</b>，主要在大R（{_inc("103912","103907","大R")}），超R {_inc("103912","103907","超R")}、中R {_inc("103912","103907","中R")}（小R 人数太少，6 → 8 人天，不看）；<b>$20 档增加 {_inc("103911","103908","合计")}</b>，大R {_inc("103911","103908","大R")}、超R {_inc("103911","103908","超R")}、中R {_inc("103911","103908","中R")}，小R 反而 {_inc("103911","103908","小R")}。第 1 档（买 1 个 ≥$4.99 任意礼包）两期都是付费玩家的 86~88%，几乎是付了费就达成。</div>
<p class="note">达成率＝当天达成的人 ÷ 当天付费人数，按「人天」累加（同一个人每天各算一次）。按订单重算：第 1 档＝当天任一笔 pay_price ≥$4.99（不限节日包，TaskType 901）；第 2 档＝当天节日白名单礼包积分 round(pay_price×10) 累计 ≥500 / ≥200（TaskType 902，白名单＝AO 行 RechargePointPackWhitelist）。<b>万圣没有第 2 档</b>，「万圣自然达成」＝同门槛、按万圣累充白名单（100614 / 100646）算当天有多少人本来就花到了，用作基线；差值不能全算在任务头上（黑五整体人均也比万圣高，见第一章）。窗口＝各任务开启后前 N 个整 UTC 日：$50 档 黑五 11-13~11-18 vs 万圣 10-17~10-22（万圣开场日 10-16 不满一天，跳过；黑五窗口含开场整天 11-13，这一侧可能略偏高）；$20 档 黑五 11-16~11-18 vs 万圣 10-19~10-21。领奖记录（ods_user_activity_result）分不出档，只做总量对账：每天领奖次数约为重算达成的 83~90%（黑五按两档合计、万圣只按第 1 档），两期比例相近。白名单取 dev_festival 当前版（黑五 266 包、万圣 231 包），比窗口当时多了后加的包，两边达成率可能都略偏高。R 级口径同第四章。颜色只标黑五（对万圣），按达成率的相对变化：涨 ≥5% 红、跌 ≥10% 绿（不是百分点；小R 0.47% → 0.53% 也会标红）。</p>
<h2>随黑五累充（103912）：第 2 档 $50/天</h2>
{CT1}
<h2>随罗盘累充（103911）：第 2 档 $20/天</h2>
{CT2}
<h2>第 2 档带来的增量收入（按天估）</h2>
<div class="small">两档合计中性估计约 <b>${_mid:,.0f}/天</b>，约占黑五前 6 天日均节日收入 ${_fd:,.0f} 的 {100*_mid/_fd:.1f}%：$50 档每天多推过线约 {gv["103912"]["total"]["extra_per_day"]:g} 人、约 ${gv["103912"]["total"]["rev_mid_per_day"]:,.0f}；$20 档每天多约 {gv["103911"]["total"]["extra_per_day"]:g} 人、约 ${gv["103911"]["total"]["rev_mid_per_day"]:,.0f}。上限（假设被推的人原本一分不花）合计约 ${gv["103912"]["total"]["rev_hi_per_day"]+gv["103911"]["total"]["rev_hi_per_day"]:,.0f}/天。</div>
<p class="note">估法：多出的达成人天＝（黑五达成率 − 万圣同门槛自然达成率）× 黑五付费人天，分 R 级算再加总（负的按 0，小R 在 $20 档是负的，被略去，所以偏高）；每个被推过线的人增量＝黑五当天积分刚过线（门槛~2 倍门槛）那档的人均节日花费 − 万圣当天差一点没过线（半门槛~门槛）那档的人均节日花费（两档样本都用合计，分 R 太少）；中性估计＝多出人天 × 每人增量 ÷ 天数。只是量级：①黑五整体人均也比万圣高，多出的达成不全是任务拉的，中性估计本身偏高；②11-16~18 两档同时开，一个人被推过 $50 时也过了 $20，两档相加有重复，合计偏高。脚本 compute_cum_rev.py。</p>
{CTR}
<h2 id="rep">六、节日日复购率（分 R 级）</h2>
<div class="small">黑五日复购率 {100*_r['黑五']['rate']:.1f}%，比万圣 {100*_r['万圣']['rate']:.1f}%、周年 {100*_r['周年']['rate']:.1f}% 都高；涨在大R（{100*rp('万圣','大R')['rate']:.1f}% → {100*rp('黑五','大R')['rate']:.1f}%）和中R（{100*rp('万圣','中R')['rate']:.1f}% → {100*rp('黑五','中R')['rate']:.1f}%），小R 也略高（{100*rp('万圣','小R')['rate']:.1f}% → {100*rp('黑五','小R')['rate']:.1f}%）。前 6 天买过节日件的人，人均买 {_r['黑五']['avgd']:.2f} 天（万圣 {_r['万圣']['avgd']:.2f}、周年 {_r['周年']['avgd']:.2f}）。黑五同时多了集卡册每日礼包、每日充值任务第 2 档等「每天来买」的点，这里只看结果，没拆是哪一个拉的。</div>
<p class="note">日复购率＝第 N 天买过节日付费件的人里、第 N+1 天又买节日付费件的比例，N＝1~5；汇总＝Σ 第 N+1 天又买的人 ÷ Σ 第 N 天买的人。「天」＝开场后第 N 个 24 小时（三期各按自己的开场时刻对齐，与第一章同窗口）。买 ≥2 天、人均购买天数的分母＝前 6 天节日付费件买家（合计与第一章该节日节日买家一致，已校验）。节日付费件、服段、R 级口径同第一、四章。颜色只标黑五（对万圣），按复购率的相对变化：涨 ≥5% 红、跌 ≥10% 绿（不是百分点）；非R 样本 &lt;30 人天不标。</p>
{RPT}
<h2>按天看（合计）</h2>
<div class="small">按天波动大：三期都是第 3→4 天最高（61~70%）；黑五前四个转换（D1→D2 到 D4→D5）都高于万圣，差最大的是 D2→D3（+20 个点）和 D4→D5（+15 个点），D1→D2 +11 个点；D5→D6 反而比万圣低约 3 个点（D6 截止 11-19 08:00 北京，跑数时数仓已到 16:59，不是没入齐）。</div>
<p class="note">每格＝第 N 天买家里第 N+1 天又买的比例（又买人数 / 第 N 天买家）；窗口同上。</p>
{RPD}
<h2>口径与来源</h2><ul class="note">
<li>① 历史：周年 / 万圣付费件归模块取两份 FINAL 整体回归 gt.json 的 pack_module；节日合计与 FINAL 一致（周年 $294,183 / 万圣 $221,672）。</li>
<li>② 配置：黑五付费件＝日报 x3_blackfriday_daily.load_festival_packs()（origin/dev_festival 当前）；「其他节日礼包」前 6 天无成交，未归线。模块→线＝日报通用模块 _placement_line.LINE（报告与日报共用）。</li>
<li>③ 数仓：v1090.ods_user_order，SQL 见 compute.py；分 R 级见 compute_r.py（→ gt_r.json），2026-11-19 跑。</li>
<li>周年「寻宝」投主城 ⇒ 归主城线；黑五 3735 专属特惠（英雄 / 海妖 / 船混合）W2 起开，单列。未核：私密累充达档人数；黑五老虎机 / 挖孔 / 3735。</li></ul>
</body></html>"""
open(os.path.join(D, "X3_节日外显投放线收入_20261119.html"), "w", encoding="utf-8").write(page)
json.dump(rendered, open(os.path.join(D, "rendered.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in rendered.items():
    if k.startswith(("r|", "cum|", "rep|", "cumrev|")): continue
    tag, f, ln = k.split("|"); R = g["fest"][f][tag]
    if ln == "节日合计": assert v["rev"] == R["fest"]["rev"]; continue
    row = next(l for l in R["lines"] if l["ln"] == ln); assert v["rev"] == row["rev"] and v["u"] == row["u"], k
for k, v in rendered.items():
    if not k.startswith("r|"): continue
    _, tag, f, ln, rb = k.split("|"); x = gr["fest"][f][tag][rb]["lines"][ln]; assert v["rev"] == x["rev"] and v["u"] == x["u"], k
for k, v in rendered.items():
    if not k.startswith("cum|"): continue
    _, ao, kk, rb = k.split("|"); x = TK[ao]["agg"][rb]; assert v["n"] == x[kk] and v["den"] == x["payer_days"], k
for k, v in rendered.items():
    if k.startswith("rep|"):
        _, f, rb = k.split("|"); x = gp["fest"][f]["tiers"][rb]; assert v["rep"] == x["rep"] and v["base"] == x["base"], k
for f in FESTS: assert gp["fest"][f]["tiers"]["合计"]["buyers"] == g["fest"][f]["d6"]["fest"]["u"], f
for t in gc["tasks"]: assert sum(t["agg"][rb]["payer_days"] for rb in RB) == t["agg"]["合计"]["payer_days"], t["ao"]
print("ok", len(rendered))
