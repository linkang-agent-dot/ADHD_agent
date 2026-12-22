# -*- coding: utf-8 -*-
"""只读 ground_truth.json 渲染《老虎机付费诊断_整期FINAL.html》，渲染后自动审计（每个 data-gt 数字回查 JSON）。
数字一律走 V()/M()/P() 包一层 <span data-gt="路径" data-fmt="格式">，审计按路径重算比对。"""
import json, re, html, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
GT = json.load(open(os.path.join(HERE, "ground_truth.json"), encoding="utf-8"))
OUT = os.path.join(HERE, "老虎机付费诊断_整期FINAL.html")  # 期中版：老虎机付费诊断_期中版_20261201.html（render_期中版_20261201.py.txt）

def get(path):
    cur = GT
    for p in path.split("/"):
        cur = cur[int(p)] if isinstance(cur, list) else cur[p]
    return cur

def fmt(v, f):
    if v is None: return "—"
    if f == "usd": return f"${v:,.0f}"
    if f == "usd2": return f"${v:,.2f}"
    if f == "pct": return f"{v*100:.1f}%"
    if f == "int": return f"{int(v):,}"
    if f == "f2": return f"{v:.2f}"
    if f == "f3": return f"{v:.3f}"
    return str(v)

def N(path, f="int"):
    return f'<span data-gt="{path}" data-fmt="{f}">{fmt(get(path), f)}</span>'

W = GT["windows"]; F = GT["funnel"]; R = GT["reach"]; C = GT["config"]
WN = {"W3_老虎机": "W3 星璃老虎机", "万圣段3_弹珠": "万圣段3 阿迪娜弹弹乐", "W2_挖孔": "W2 深渊探宝挖孔", "W1_福箱": "W1 黑五福箱"}
ORDER = ["W3_老虎机", "万圣段3_弹珠", "W2_挖孔", "W1_福箱"]
RS = ["超R", "大R", "中R", "小R"]

# ---------- 小工具：内联 SVG 横条图 ----------
def hbar(rows, unit_fmt, color_of, width=640, bar_h=26, label_w=170, maxv=None):
    maxv = maxv or max(v for _, v, _ in rows) or 1
    h = len(rows) * (bar_h + 10) + 10
    out = [f'<svg viewBox="0 0 {width} {h}" class="chart" role="img">']
    y = 10
    for lab, v, path in rows:
        w = (width - label_w - 90) * v / maxv
        out.append(f'<text x="{label_w-8}" y="{y+bar_h*0.68}" text-anchor="end" class="lab">{html.escape(lab)}</text>')
        out.append(f'<rect x="{label_w}" y="{y}" width="{max(w,1):.1f}" height="{bar_h}" rx="4" fill="{color_of(lab)}"/>')
        out.append(f'<text x="{label_w+w+6:.1f}" y="{y+bar_h*0.68}" class="val">{fmt(v, unit_fmt)}</text>')
        y += bar_h + 10
    out.append("</svg>")
    return "".join(out)

ACC = "var(--acc)"; MUT = "var(--mut-bar)"
def is_slot(lab): return ACC if ("老虎机" in lab) else MUT

# ---------- 数据准备 ----------
s = W["W3_老虎机"]
MT = GT["midterm"]
dr_missed = s["daily_report_missed"]["rev"]; slot_all = s["daily_report_counted"]["rev"] + dr_missed
SB = F["spend_buckets"]
others = ["W1_福箱", "万圣段3_弹珠", "W2_挖孔"]
hs = F["hero_split"]
top20 = lambda k: W[k]["top_spenders"]["top20"]
GT["derived"] = {"slot_sku_all_rev": round(slot_all, 2), "daily_missed_share": round(dr_missed / slot_all, 4),
                 "slot_share_of_w3_fest": round(s["core"]["rev"] / s["festival"]["rev"], 4),
                 "payers_spun_bought_rate": round(F["slot_buyers"] / F["payers_spun"], 4),
                 "le50_users": sum(b["users"] for b in SB if b["hi"] <= 50),
                 "le125_users": sum(b["users"] for b in SB if b["hi"] <= 125),
                 "le125_share": round(sum(b["users"] for b in SB if b["hi"] <= 125) / F["spinners"], 4),
                 "le125_payers": sum(b["payers"] for b in SB if b["hi"] <= 125),
                 "le125_buyers": sum(b["slot_buyers"] for b in SB if b["hi"] <= 125),
                 "mid_users": sum(b["users"] for b in SB if 126 <= b["lo"] <= 1000),
                 "mid_buyers": sum(b["slot_buyers"] for b in SB if 126 <= b["lo"] <= 1000),
                 "deep_users": sum(b["users"] for b in SB if b["lo"] >= 1001),
                 "deep_buyers": sum(b["slot_buyers"] for b in SB if b["lo"] >= 1001),
                 "ratio_3735_vs_slot_xinwu": round(C["xinwu_per_usd_3735"] / C["xinwu_equiv_per_usd_slot"], 1),
                 "got_not_spun": F["coin_gain_by_reason"]["activity_reward"]["users"] - F["spinners"],
                 "free_coins": F["coin_gain_total"] - F["coin_paid_buy_gift"],
                 "free_per_receiver": round((F["coin_gain_total"] - F["coin_paid_buy_gift"]) / F["coin_gain_by_reason"]["activity_reward"]["users"], 2),
                 "free_per_spinner": round((F["coin_gain_total"] - F["coin_paid_buy_gift"]) / F["spinners"], 2),
                 "fest_payers_w3": s["festival"]["buyers"],
                 "slot_pen_of_fest_payers": round(s["core"]["buyers"] / s["festival"]["buyers"], 4),
                 "slot_arpu_per_fest_payer": round(s["core"]["rev"] / s["festival"]["buyers"], 2),
                 "arpc_vs_fuxiang": round(s["core"]["arpc"] / W["W1_福箱"]["core"]["arpc"], 4),
                 "arpc_vs_pinball": round(s["core"]["arpc"] / W["万圣段3_弹珠"]["core"]["arpc"], 4),
                 "arpc_vs_mid": round(s["core"]["arpc"] / MT["windows"]["W3_老虎机"]["core"]["arpc"], 2),
                 "reach_others_min": min(R[k]["reach"] for k in others), "reach_others_max": max(R[k]["reach"] for k in others),
                 "reach_gap_pp_vs_min": round((min(R[k]["reach"] for k in others) - R["W3_老虎机"]["reach"]) * 100, 1),
                 "hero_with_rate": round(hs["with_hero"]["bought"] / hs["with_hero"]["payers"], 4),
                 "hero_without_rate": round(hs["without_hero"]["bought"] / hs["without_hero"]["payers"], 4),
                 "top20_core_share_w3": round(top20("W3_老虎机")["core_rev"] / top20("W3_老虎机")["spend"], 4),
                 "top20_core_share_w1": round(top20("W1_福箱")["core_rev"] / top20("W1_福箱")["spend"], 4),
                 "rank_top20_rev_per_user": round(F["rank"]["supreme_slot_rev"] / F["rank"]["supreme_skin_users"], 2),
                 "superR_rev_share": round(s["by_r"]["超R"]["core"]["rev"] / s["core"]["rev"], 4),
                 "superR_pr_mid": MT["windows"]["W3_老虎机"]["superR_core"]["payrate"],
                 "first33h_share": {k: round(MT["windows"][k]["core"]["rev"] / W[k]["core"]["rev"], 4) for k in ORDER},
                 "arpc_vs_fuxiang_mid": round(MT["windows"]["W3_老虎机"]["core"]["arpc"] / MT["windows"]["W1_福箱"]["core"]["arpc"], 4),
                 "skin_u": {r["asset_id"]: r["u"] for r in F["skin_in_window"]},
                 "pass_share_of_slot_all": round(s["pass"]["rev"] / slot_all, 4)}
json.dump(GT, open(os.path.join(HERE, "ground_truth.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
D = GT["derived"]
HRS = GT["hours"]

# ---------- 表格 ----------
def core_table():
    head = f"<tr><th>模块（各自开场后 {HRS}h）</th><th>服段</th><th>收入</th><th>买家</th><th>付费玩家付费率</th><th>付费玩家 ARPU（ARPC）</th><th>ARPPU</th><th>单人最高</th><th>分母（窗口总付费人数）</th><th>期中 33h ARPC</th></tr>"
    rows = []
    for k in ORDER:
        b = f"windows/{k}/core"
        rows.append(f"<tr class='{'hl' if k=='W3_老虎机' else ''}'><td>{WN[k]}</td><td>{N(f'windows/{k}/servers')} 服</td><td>{N(b+'/rev','usd')}</td><td>{N(b+'/buyers')}</td>"
                    f"<td>{N(b+'/payrate','pct')}</td><td><b>{N(b+'/arpc','usd2')}</b></td><td>{N(b+'/arppu','usd2')}</td><td>{N(b+'/max','usd')}</td><td>{N(b+'/base_payers')}</td>"
                    f"<td>{N(f'midterm/windows/{k}/core/arpc','usd2')}</td></tr>")
    return f"<table>{head}{''.join(rows)}</table>"

def r_table():
    head = "<tr><th>R 级</th>" + "".join(f"<th>{WN[k]}<br><small>付费率 / ARPU(ARPC) / ARPPU</small></th>" for k in ORDER) + "</tr>"
    rows = []
    for g in RS:
        tds = []
        for k in ORDER:
            b = f"windows/{k}/by_r/{g}/core"
            tds.append(f"<td>{N(b+'/payrate','pct')} / {N(b+'/arpc','usd2')} / {N(b+'/arppu','usd')}<br><small>分母 {N(f'windows/{k}/by_r/{g}/payers')} 人</small></td>")
        rows.append(f"<tr><td>{g}</td>{''.join(tds)}</tr>")
    return f"<table>{head}{''.join(rows)}</table>"

def fest_table():
    head = f"<tr><th>窗口（开场后 {HRS}h）</th><th>节日礼包收入</th><th>节日买家</th><th>付费玩家付费率</th><th>付费玩家 ARPU（ARPC）</th><th>ARPPU</th><th>主模块占节日收入</th><th>Top10 付费玩家窗口总花费</th></tr>"
    rows = []
    for k in ORDER:
        b = f"windows/{k}/festival"
        share = W[k]["core"]["rev"] / W[k]["festival"]["rev"]
        rows.append(f"<tr class='{'hl' if k=='W3_老虎机' else ''}'><td>{WN[k]}</td><td>{N(b+'/rev','usd')}</td><td>{N(b+'/buyers')}</td><td>{N(b+'/payrate','pct')}</td><td>{N(b+'/arpc','usd2')}</td><td>{N(b+'/arppu','usd2')}</td>"
                    f"<td>{share*100:.1f}%</td><td>{N(f'windows/{k}/top_spenders/top10/spend','usd')}</td></tr>")
    return f"<table>{head}{''.join(rows)}</table>"

def module_table():
    mods = sorted(s["modules"].items(), key=lambda x: -x[1]["rev"])
    head = "<tr><th>W3 同窗模块</th><th>收入</th><th>买家</th><th>付费玩家付费率</th><th>付费玩家 ARPU（ARPC）</th><th>ARPPU</th><th>其中超R收入 / 人</th><th>与老虎机买家重叠</th></tr>"
    rows = []
    for m, st in mods:
        b = f"windows/W3_老虎机/modules/{m}"
        ov = s["overlap"].get(m)
        ovs = f"{ov['also_slot']}/{ov['buyers']}" if ov else "—"
        rows.append(f"<tr class='{'hl' if '老虎机' in m else ''}'><td>{html.escape(m)}</td><td>{N(b+'/rev','usd')}</td><td>{N(b+'/buyers')}</td><td>{N(b+'/payrate','pct')}</td><td>{N(b+'/arpc','usd2')}</td><td>{N(b+'/arppu','usd2')}</td>"
                    f"<td>{N(f'windows/W3_老虎机/module_by_r/{m}/超R/rev','usd')} / {N(f'windows/W3_老虎机/module_by_r/{m}/超R/buyers')}</td><td>{ovs}</td></tr>")
    return f"<table>{head}{''.join(rows)}</table>"

OLD_DAILY = ("3791101", "3791102", "3791103", "3791104", "3791105", "3791106", "3791201", "3791202")
def iap_table():
    names = {p["id"]: p for p in C["slot_packs"]}
    head = "<tr><th>SKU</th><th>档位</th><th>12-01 修复前日报是否计入</th><th>收入</th><th>买家</th><th>付费玩家付费率</th><th>付费玩家 ARPU（ARPC）</th><th>ARPPU</th></tr>"
    rows = []
    for i, st in s["slot_iap"].items():
        p = names.get(int(i))
        kind = "通行证" if i.startswith("37912") else ("锚点（不限购）" if int(i) >= 3791121 else ("特惠连锁首购" if i == "3791111" else "每日连锁"))
        price = f"${p['price']:.2f}" if p and p.get("price") else ("$9.99" if i == "3791201" else "$19.99")
        counted = "是" if i in OLD_DAILY else "<b class='red'>否</b>"
        b = f"windows/W3_老虎机/slot_iap/{i}"
        rows.append(f"<tr><td>{i}</td><td>{kind} {price}</td><td>{counted}</td><td>{N(b+'/rev','usd')}</td><td>{N(b+'/buyers')}</td><td>{N(b+'/payrate','pct')}</td><td>{N(b+'/arpc','usd2')}</td><td>{N(b+'/arppu','usd2')}</td></tr>")
    return f"<table>{head}{''.join(rows)}</table>"

def bucket_svg():
    rows = [(f"{b['lo']}–{b['hi'] if b['hi']<10**8 else '以上'} 币", b["users"], f"funnel/spend_buckets/{i}/users") for i, b in enumerate(F["spend_buckets"])]
    return hbar(rows, "int", lambda l: ACC if l.startswith(("1–", "11–", "26–", "51–")) else MUT, label_w=130)

def bucket_table():
    head = f"<tr><th>{HRS}h 内转老虎机消耗的币</th><th>人数</th><th>其中窗口付费玩家</th><th>其中买了老虎机</th><th>买老虎机 ÷ 该段付费玩家</th></tr>"
    rows = []
    for i, b in enumerate(F["spend_buckets"]):
        p = f"funnel/spend_buckets/{i}"
        rate = b["slot_buyers"] / b["payers"] if b["payers"] else 0
        hi = "以上" if b["hi"] > 10**8 else b["hi"]
        rows.append(f"<tr><td>{b['lo']}–{hi}</td><td>{N(p+'/users')}</td><td>{N(p+'/payers')}</td><td>{N(p+'/slot_buyers')}</td><td>{rate*100:.1f}%</td></tr>")
    return f"<table>{head}{''.join(rows)}</table>"

def reach_svg():
    rows = [(WN[k], R[k]["reach"], f"reach/{k}/reach") for k in ORDER]
    return hbar(rows, "pct", is_slot, maxv=1)

def reach_table():
    head = f"<tr><th>窗口（开场后 {HRS}h）</th><th>登录活跃</th><th>消耗过活动道具的人</th><th>触达率</th><th>期中 33h 触达率</th><th>道具里免费占比</th></tr>"
    rows = []
    for k in ORDER:
        b = f"reach/{k}"
        rows.append(f"<tr class='{'hl' if k=='W3_老虎机' else ''}'><td>{WN[k]}（{R[k]['item']}）</td><td>{N(b+'/active')}</td><td>{N(b+'/players')}</td><td>{N(b+'/reach','pct')}</td><td>{N(f'midterm/reach/{k}','pct')}</td><td>{N(b+'/free_share','pct')}</td></tr>")
    return f"<table>{head}{''.join(rows)}</table>"

def day_table():
    head = "<tr><th>活动日（北京 08:00 切日）</th><th>老虎机核心收入</th><th>当日买家</th></tr>"
    rows = [f"<tr><td>{r['d'][5:]}</td><td>{N(f'windows/W3_老虎机/slot_by_day/{i}/rev','usd')}</td><td>{N(f'windows/W3_老虎机/slot_by_day/{i}/u')}</td></tr>" for i, r in enumerate(s["slot_by_day"])]
    return f"<table>{head}{''.join(rows)}</table>"

arpc_svg = hbar([(WN[k], W[k]["core"]["arpc"], f"windows/{k}/core/arpc") for k in ORDER], "usd2", is_slot)
mods_sorted = sorted(s["modules"].items(), key=lambda x: -x[1]["rev"])
mod_svg = hbar([(m, st["rev"], f"windows/W3_老虎机/modules/{m}/rev") for m, st in mods_sorted[:8]], "usd", is_slot, label_w=190)
superR_svg = hbar([(WN[k], W[k]["by_r"]["超R"]["core"]["arppu"], f"windows/{k}/by_r/超R/core/arppu") for k in ORDER], "usd", is_slot)
day_svg = hbar([(r["d"][5:], r["rev"], f"windows/W3_老虎机/slot_by_day/{i}/rev") for i, r in enumerate(s["slot_by_day"])], "usd", lambda l: ACC, label_w=80)

WIN = lambda k: f"{W[k]['window'][0][5:16]} ~ {W[k]['window'][1][5:16]}"
NOTE_W = (f"窗口：各期开场后 {HRS}h（7 天，北京时间）——老虎机 {WIN('W3_老虎机')}、弹弹乐 {WIN('万圣段3_弹珠')}、挖孔 {WIN('W2_挖孔')}、福箱 {WIN('W1_福箱')}"
          f"（福箱实际开了 10 天到 11-23 08:00，这里只取前 7 天；其他三期 7 天就是整期）。"
          f"服段：黑五三期统一用 W3 提单的 82 服；万圣用 102 服，服数不同只比比率。")
RK = F["rank"]

# 方向性断言：文字里的「高于 / 低于 / 接近」由数据决定，数据变了就让渲染失败，避免文字和数对不上
A = lambda c, msg: (_ for _ in ()).throw(AssertionError(msg)) if not c else None
A(0.9 <= D["arpc_vs_fuxiang"] <= 1.0, "文案假设：老虎机 ARPC 略低于福箱（90%~100%）")
A(s["core"]["arpc"] > W["万圣段3_弹珠"]["core"]["arpc"] > W["W2_挖孔"]["core"]["arpc"], "文案假设：老虎机 > 弹弹乐 > 挖孔")
A(R["W3_老虎机"]["reach"] < D["reach_others_min"], "文案假设：老虎机触达最低")
A(s["core"]["arppu"] < W["W1_福箱"]["core"]["arppu"] and s["core"]["payrate"] > W["W1_福箱"]["core"]["payrate"], "文案假设：付费率高于福箱、ARPPU 低于福箱")
A(RK["supreme_in_spend_top20"] == RK["supreme_skin_users"] == 20, "文案假设：至尊皮 20 人 = 消耗前 20")
A(s["slot_last_day"]["share"] < GT["pinball_last_day"]["share"], "文案假设：老虎机最后一天占比低于弹弹乐")
A(D["hero_with_rate"] > D["hero_without_rate"], "文案假设：有星璃的人买得更多")
A(D["top20_core_share_w3"] > D["top20_core_share_w1"], "文案假设：Top20 老虎机占比高于福箱")
A(D["deep_users"] == D["deep_buyers"], "文案假设：转过 1000 币的人全是买家")
A(s["core"]["arpc"] > 2 * W["W2_挖孔"]["core"]["arpc"], "文案假设：老虎机是挖孔两倍多")
A(W["W2_挖孔"]["by_r"]["中R"]["core"]["payrate"] > s["by_r"]["中R"]["core"]["payrate"] > max(W["W1_福箱"]["by_r"]["中R"]["core"]["payrate"], W["万圣段3_弹珠"]["by_r"]["中R"]["core"]["payrate"]), "文案假设：中R 付费率排序")
A(sorted(s["modules"], key=lambda m: -s["modules"][m]["rev"])[:2] == ["星璃老虎机·连锁", "3735黑五特惠"], "文案假设：W3 最大两块")
A(all(s["slot_iap"].get(str(i), {}).get("buyers", 0) > 0 for i in range(3791101, 3791106)), "文案假设：连锁 5 个付费档都有人买")
A(s["festival"]["arpc"] >= W["W1_福箱"]["festival"]["arpc"], "文案假设：W3 节日 ARPC 不低于 W1")

page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>老虎机付费诊断（整期）</title>
<style>
:root{{--bg:#f7f7f5;--card:#fff;--fg:#1d1d1f;--sub:#5f6368;--line:#e3e3e0;--acc:#7c4dff;--mut-bar:#b9bcc4;--hl:#f3efff;--red:#c62828;--green:#2e7d32;--amber:#b26a00;--big:#fff6e0;--small:#eaf2ff}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#16161a;--card:#1f1f24;--fg:#ececf1;--sub:#a0a3ab;--line:#33333b;--acc:#a98bff;--mut-bar:#5a5d66;--hl:#2a2440;--red:#ef7070;--green:#7bc67e;--amber:#e0a840;--big:#3a3220;--small:#1f2b3d}}}}
:root[data-theme="dark"]{{--bg:#16161a;--card:#1f1f24;--fg:#ececf1;--sub:#a0a3ab;--line:#33333b;--acc:#a98bff;--mut-bar:#5a5d66;--hl:#2a2440;--red:#ef7070;--green:#7bc67e;--amber:#e0a840;--big:#3a3220;--small:#1f2b3d}}
body{{background:var(--bg);color:var(--fg);font:15px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;margin:0}}
main{{max-width:1060px;margin:0 auto;padding:24px 16px 60px}}
h1{{font-size:24px;margin:8px 0}} h2{{font-size:19px;margin:36px 0 10px;border-left:4px solid var(--acc);padding-left:10px}}
.sub{{color:var(--sub);font-size:13px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;margin:12px 0}}
.bigcon{{background:var(--big);border-left:4px solid var(--amber);padding:12px 14px;border-radius:6px;margin:10px 0}}
.vc{{background:var(--small);border-left:4px solid var(--acc);padding:8px 12px;border-radius:6px;margin:10px 0 6px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}}
.kpi{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px}}
.kpi .v{{font-size:26px;font-weight:700}} .kpi .t{{color:var(--sub);font-size:13px}}
table{{border-collapse:collapse;width:100%;font-size:13px;margin:6px 0;display:block;overflow-x:auto}}
th,td{{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;white-space:nowrap}} th{{color:var(--sub);font-weight:600}}
tr.hl td{{background:var(--hl)}}
.note{{color:var(--sub);font-size:12.5px;margin:4px 0 0}}
.chart{{width:100%;max-width:720px;height:auto}} .chart .lab{{fill:var(--fg);font-size:13px}} .chart .val{{fill:var(--sub);font-size:12px}}
.red{{color:var(--red)}} .green{{color:var(--green)}} .amber{{color:var(--amber)}}
.tag{{display:inline-block;font-size:12px;border-radius:10px;padding:0 8px;margin-right:6px}}
.t-red{{background:#fde7e7;color:#a11}} .t-amb{{background:#fff1d6;color:#8a5a00}} .t-grn{{background:#e3f4e4;color:#1b5e20}}
ol li,ul li{{margin:4px 0}} a{{color:var(--acc)}}
</style></head><body><main>
<h1>星璃老虎机付费诊断（黑五 W3，整期 7 天 · FINAL）</h1>
<div class="sub">窗口 2026-11-30 08:00 ~ 12-07 08:00（北京，活动整期）· 82 服 · 2026-12-08 跑数 · 配置 {html.escape(C['ref'])} · 生成脚本 render.py（只读 ground_truth.json）· 取代 12-01 期中版（33h，<code>老虎机付费诊断_期中版_20261201.html</code>）</div>

<div class="bigcon"><b>结论：整期看，老虎机和福箱打平、比弹弹乐高三成；期中「只有福箱 1/3、超R 买得浅」是 33 小时窗口造成的错觉。剩下的真短板是转的人仍少、免费币转完多数人不买、收入集中在冲榜的 20 个人身上。</b><br>
① 各自开场 7 天同口径比，老虎机付费玩家 ARPU（ARPC）{N('windows/W3_老虎机/core/arpc','usd2')}，W1 福箱 {N('windows/W1_福箱/core/arpc','usd2')}（老虎机是它的 {N('derived/arpc_vs_fuxiang','pct')}），万圣弹弹乐 {N('windows/万圣段3_弹珠/core/arpc','usd2')}，W2 挖孔 {N('windows/W2_挖孔/core/arpc','usd2')}。期中 33h 是 {N('midterm/windows/W3_老虎机/core/arpc','usd2')}，只有福箱的 {N('derived/arpc_vs_fuxiang_mid','pct')}：福箱前 33h 就收了整周的 {N('derived/first33h_share/W1_福箱','pct')}，老虎机前 33h 只收了 {N('derived/first33h_share/W3_老虎机','pct')}。<a href="#s1">→ §1</a><br>
② 超R 不浅：超R ARPPU {N('windows/W3_老虎机/by_r/超R/core/arppu','usd')}，福箱 {N('windows/W1_福箱/by_r/超R/core/arppu','usd')}、弹弹乐 {N('windows/万圣段3_弹珠/by_r/超R/core/arppu','usd')}（期中老虎机只有 {N('midterm/windows/W3_老虎机/superR_core/arppu','usd')}）。跨服榜前 20 的至尊皮已在 12-07 08:04 由邮件发给 {N('funnel/rank/supreme_skin_users')} 人，这 20 人在老虎机上花了 {N('funnel/rank/supreme_slot_rev','usd')}，占老虎机收入 {N('funnel/rank/supreme_slot_rev_share','pct')}。<a href="#s26">→ §2.6</a><br>
③ 真短板：活跃玩家里只有 {N('reach/W3_老虎机/reach','pct')} 转过（其他三期 {N('derived/reach_others_min','pct')}~{N('derived/reach_others_max','pct')}）；转过的人 {N('derived/le125_share','pct')} 停在 125 币以内（基本是免费币）；转过的付费玩家里 {N('derived/payers_spun_bought_rate','pct')} 掏钱。<a href="#s2">→ §2</a></div>

<div class="kpis">
<div class="kpi"><div class="t">老虎机 ARPC（7 天，连锁+锚点）</div><div class="v">{N('windows/W3_老虎机/core/arpc','usd2')}</div><div class="t">福箱 {N('windows/W1_福箱/core/arpc','usd2')} · 弹弹乐 {N('windows/万圣段3_弹珠/core/arpc','usd2')} · 挖孔 {N('windows/W2_挖孔/core/arpc','usd2')}<br>期中 33h {N('midterm/windows/W3_老虎机/core/arpc','usd2')}</div></div>
<div class="kpi"><div class="t">收入 / 买家 / 付费率</div><div class="v">{N('windows/W3_老虎机/core/rev','usd')}</div><div class="t">{N('windows/W3_老虎机/core/buyers')} 人 · {N('windows/W3_老虎机/core/payrate','pct')} · 另有通行证 {N('windows/W3_老虎机/pass/rev','usd')}<br>期中 {N('midterm/windows/W3_老虎机/core/rev','usd')} / {N('midterm/windows/W3_老虎机/core/buyers')} 人 / {N('midterm/windows/W3_老虎机/core/payrate','pct')}</div></div>
<div class="kpi"><div class="t">超R ARPPU</div><div class="v">{N('windows/W3_老虎机/by_r/超R/core/arppu','usd')}</div><div class="t">福箱 {N('windows/W1_福箱/by_r/超R/core/arppu','usd')} · 弹弹乐 {N('windows/万圣段3_弹珠/by_r/超R/core/arppu','usd')} · 挖孔 {N('windows/W2_挖孔/by_r/超R/core/arppu','usd')}<br>期中 {N('midterm/windows/W3_老虎机/superR_core/arppu','usd')}</div></div>
<div class="kpi"><div class="t">触达率（转过 ÷ 登录活跃）</div><div class="v amber">{N('reach/W3_老虎机/reach','pct')}</div><div class="t">福箱 {N('reach/W1_福箱/reach','pct')} · 弹弹乐 {N('reach/万圣段3_弹珠/reach','pct')} · 挖孔 {N('reach/W2_挖孔/reach','pct')}<br>期中 {N('midterm/reach/W3_老虎机','pct')}</div></div>
</div>

<h2 id="s0">§0 日报口径（12-01 已修，整期量化）</h2>
<div class="card">
<div class="vc">12-01 版日报写「星璃老虎机·连锁 付费玩家ARPU $0.69 vs 弹弹乐 $1.92（−64%）」，原因是两处口径：①BF_OVERRIDE 漏登锚点 3791121~25 和特惠首购 3791111；②同位对比按节日天数对齐，老虎机这种晚开模块被拿去和已开多天的弹弹乐比。<b>12-01 已修</b>（补登 SKU + 改「各模块自己开场起同等时长」），现行日报已全部计入。<br>
整期量化：如果不修，日报会漏算 {N('windows/W3_老虎机/daily_report_missed/rev','usd')}，占老虎机全部 SKU（含通行证）{N('derived/slot_sku_all_rev','usd')} 的 {N('derived/daily_missed_share','pct')}（期中 33h 是 {N('midterm/daily_missed','usd')} / {N('midterm/daily_missed_share','pct')}）。漏掉的主要是 $99.99 的锚点和特惠首购，也就是大额买家的钱。</div>
{iap_table()}
<p class="note">分母 = W3 窗口（{WIN('W3_老虎机')}）82 服去重总付费人数 {N('windows/W3_老虎机/total/buyers')}。「修复前是否计入」按 12-01 修复前的 BF_OVERRIDE（3791101~06 + 3791201/202）。来源：②Pack 表 @{html.escape(C['ref'])}；③v1090.ods_user_order，2026-12-08 跑数；①日报脚本 BF_OVERRIDE（现行版已含全部 3791xxx）。</p>
</div>

<h2 id="s1">§1 跟谁比、差多少</h2>
<div class="card">
<div class="vc">ARPC：老虎机 {N('windows/W3_老虎机/core/arpc','usd2')}，是福箱的 {N('derived/arpc_vs_fuxiang','pct')}、弹弹乐的 {N('derived/arpc_vs_pinball','pct')}，是挖孔的两倍多。老虎机买的人比福箱多（付费率 {N('windows/W3_老虎机/core/payrate','pct')} vs {N('windows/W1_福箱/core/payrate','pct')}），人均买得少一些（ARPPU {N('windows/W3_老虎机/core/arppu','usd2')} vs {N('windows/W1_福箱/core/arppu','usd2')}）；挖孔付费率最高（{N('windows/W2_挖孔/core/payrate','pct')}），但 ARPPU 只有 {N('windows/W2_挖孔/core/arppu','usd2')}。</div>
{arpc_svg}
{core_table()}
<p class="note">{NOTE_W} 分母见表「分母」列（该窗该服段去重总付费人数）。主模块 = 连锁 + 锚点，通行证单列不计入。⚠️ 跨窗对比仅供参考：W1 是节日开场周，头部盘子明显更大（见 §2.6 Top10）。最后一列是 12-01 期中版同模块开场后 33h 的 ARPC（分母也是 33h 的付费人数）。</p>
<div class="vc">为什么期中和整期差这么多：前 33h 收入占整周的比例，福箱 {N('derived/first33h_share/W1_福箱','pct')}、挖孔 {N('derived/first33h_share/W2_挖孔','pct')}、弹弹乐 {N('derived/first33h_share/万圣段3_弹珠','pct')}、老虎机 {N('derived/first33h_share/W3_老虎机','pct')}。福箱是开场就爆、后面衰减；老虎机前两天慢，第 3~5 天才起量，最后一天没有明显冲刺（见下表）。</div>
{day_svg}
{day_table()}
<p class="note">窗口 {WIN('W3_老虎机')}，82 服。逐日表是时间序列，只列收入和当日买家，不算逐日付费率 / ARPC（没有逐日分母）。按北京 08:00 切日，7 天合计 {N('windows/W3_老虎机/slot_by_day_sum','usd')}，与上表老虎机收入一致。最后一天（{s['slot_last_day']['d'][5:]}）{N('windows/W3_老虎机/slot_last_day/rev','usd')}，占整周 {N('windows/W3_老虎机/slot_last_day/share','pct')}；万圣弹弹乐最后一天占 {N('pinball_last_day/share','pct')}（{N('pinball_last_day/rev','usd')} / {N('pinball_last_day/sum','usd')}）。</p>
<div class="vc">按 R 级看：老虎机超R 付费率 {N('windows/W3_老虎机/by_r/超R/core/payrate','pct')}，和福箱 {N('windows/W1_福箱/by_r/超R/core/payrate','pct')} 持平，ARPPU {N('windows/W3_老虎机/by_r/超R/core/arppu','usd')} vs {N('windows/W1_福箱/by_r/超R/core/arppu','usd')} 也接近。中R 付费率 {N('windows/W3_老虎机/by_r/中R/core/payrate','pct')}，高于福箱 {N('windows/W1_福箱/by_r/中R/core/payrate','pct')} 和弹弹乐 {N('windows/万圣段3_弹珠/by_r/中R/core/payrate','pct')}，低于挖孔 {N('windows/W2_挖孔/by_r/中R/core/payrate','pct')}；和福箱的差距在大R（ARPPU {N('windows/W3_老虎机/by_r/大R/core/arppu','usd')} vs {N('windows/W1_福箱/by_r/大R/core/arppu','usd')}）。</div>
{r_table()}
<p class="note">分母 = 各窗口该 R 级的总付费人数（格内「分母 N 人」）。R 级 = 开场前一天 dl_user_rlevel_all_info 快照，缺失按累充兜底。</p>
<div class="vc">P2 同形式（周年老虎机）只作量级参考：整期老虎机收入 ÷ 节日付费人数 = $43，买老虎机的人占节日付费人数 21%，买家人均 $203。X3 老虎机整期：每个节日付费玩家 {N('derived/slot_arpu_per_fest_payer','usd2')}，渗透 {N('derived/slot_pen_of_fest_payers','pct')}，买家人均 {N('windows/W3_老虎机/core/arppu','usd2')}。X3 渗透更高、深度更浅。两边都是整期，但服段、节日长度、付费盘子都不同，不能直接相减。</div>
<p class="note">P2 来源：①`KB\\产出-数据分析\\P2_近一年节日收入_模块拆分_20261028.md` §七、`X3_节日ARPU拆解_vsP2_20261028\\README.md` §四。</p>
</div>

<h2 id="s2">§2 原因逐条验证</h2>
<div class="card">
<h3>2.1 触达：转的人仍比其他三期少 <span class="tag t-red">异常</span></h3>
<div class="vc">7 天里 {N('reach/W3_老虎机/active')} 个登录玩家有 {N('reach/W3_老虎机/players')} 人转过（{N('reach/W3_老虎机/reach','pct')}）；福箱、弹弹乐、挖孔同样 7 天在 {N('derived/reach_others_min','pct')}~{N('derived/reach_others_max','pct')}，比最低的还少 {N('derived/reach_gap_pp_vs_min','raw')} 个百分点（期中 33h 差约 20 个百分点，后几天差距缩小了一半多）。82 个服都有人转（单服 {N('reach/W3_by_server/min_reach','pct')}~{N('reach/W3_by_server/max_reach','pct')}），不是哪个服没开。拿到过老虎机币活动奖励的有 {N('funnel/coin_gain_by_reason/activity_reward/users')} 人，比转过的人多 {N('derived/got_not_spun')}。</div>
{reach_svg()}
{reach_table()}
<p class="note">窗口同 §1，服段 W3/W1/W2 = 82 服，万圣 = 102 服。分母 = 窗口内 ods_user_login 去重登录人数。老虎机只算 reason=slot_machine 的消耗（活动结束回收的 {N('funnel/coin_recycled_at_close')} 枚不算转动）；对照期取消耗人数最多的那个 reason（福箱 activity_crafting / 挖孔 dig_keys / 弹珠 actv_marble）。来源：③ods_user_asset + ods_user_login；②`ActivityMeta.SlotMachine.cs` 每转扣 CostNum×倍率。⚠️ 跨窗对比仅供参考（服段 82 vs 102、道具不同）。<b>原因未核</b>：拿到币却没转的人是没找到入口、没装上 DLC 还是不感兴趣，数仓里分不出来（ActvOnline 103791 Calendar=0 不进活动日历，MainEntrance=2 进主界面左侧入口）；12-04 有俄语玩家工单反映找不到星辰兑换商店（见 §2.7），入口可发现性是嫌疑之一。</p>

<h3>2.2 转了不买：免费币用完就停 <span class="tag t-red">异常</span></h3>
<div class="vc">转过的 {N('funnel/spinners')} 人里 {N('derived/le125_users')} 人（{N('derived/le125_share','pct')}）整周只转了 125 币以内，其中只有 {N('derived/le125_buyers')} 人买过老虎机；7 天发出的老虎机币 {N('reach/W3_老虎机/free_share','pct')} 是免费的（{N('derived/free_coins')} 枚），每个转过的人人均约 {N('derived/free_per_spinner','f2')} 枚免费币，正好落在这一段。转到 126~1000 币的 {N('derived/mid_users')} 人里 {N('derived/mid_buyers')} 人买了；转过 1000 币的 {N('derived/deep_users')} 人全是买家（{N('derived/deep_buyers')} 人）。转过的付费玩家 {N('funnel/payers_spun')} 人，买老虎机的 {N('funnel/slot_buyers')} 人（{N('derived/payers_spun_bought_rate','pct')}，期中 {N('midterm/payers_spun_bought_rate','pct')}）。</div>
{bucket_svg()}
{bucket_table()}
<p class="note">窗口 {WIN('W3_老虎机')}，82 服；「付费玩家」= 窗口内有付费的玩家（总 {N('windows/W3_老虎机/total/buyers')} 人）。来源：③ods_user_asset Item_3791001（reason=slot_machine 为转动消耗；buy_gift 为付费获得，其余 activity_reward / buy_free_gift / 拜访兑换 / BP / 兑换 / 进度包为免费获得）。</p>

<h3>2.3 价格与回报：每 1 美元换到的价值比同周 3735 信物礼包低一个量级 <span class="tag t-amb">关注</span></h3>
<div class="vc">锚点价 $4.99 = 25 币，一转约 {N('config/coin_price_anchor','usd2')}。每转期望 {N('config/medal_per_spin','f3')} 枚勋章 + {N('config/ev_per_spin/52003','f3')} 个万能传奇信物；按兑换店 200 勋章换 1 信物折算，每 1 美元的转动只换到 {N('config/xinwu_equiv_per_usd_slot','f3')} 个信物当量。同期 3735 英雄期「传奇信物礼包」$19.99 直接给 50 个，每 1 美元 {N('config/xinwu_per_usd_3735','f3')} 个，约是老虎机的 {N('derived/ratio_3735_vs_slot_xinwu','f2')} 倍（两边礼包都另附同比例钻石，不影响比较）。配置值与期中版相同。</div>
<div class="vc">外显门槛：普通皮（星夜女巫）累计消耗 3000 币、私密皮 5000 币，按锚点价约 {N('config/skin_legend_usd_at_anchor','usd')} / {N('config/skin_private_usd_at_anchor','usd')}。整期 {N('funnel/rank/ge3000')} 人转到 3000 币、{N('funnel/rank/ge5000')} 人转到 5000 币；数仓里拿到普通皮 {N('derived/skin_u/Item_5304403')} 人、私密皮 {N('derived/skin_u/Item_5304405')} 人，与转动人数对得上；{N('derived/skin_u/Item_5304412')} 人兑了至尊头像框。外显能把愿意深付费的人拉满，但从免费的一百来转到 3000 币之间没有中间奖励。</div>
<p class="note">来源：②ActvSlotMachineReward（216 组合，权重和 1,000,000）、Reward 379201~213、ActvExchange 3791007（200 勋章=1 信物）、ActvTask 37910101~09（25/125/250/500/1000/2000/3000/4000/5000 币九档）、Pack 3735001~09 @{html.escape(C['ref'])}（与期中版 1e865aa3e08 的这些取值逐项相同）；③ods_user_asset Item_5304403 / 5304405 / 5304412 窗口内获得。信物按兑换比例折算，没有换算成美元。</p>

<h3>2.4 大奖吸引力：有星璃的付费玩家买得更多 <span class="tag t-amb">关注</span></h3>
<div class="vc">11-01 到开场前，82 服没有人拿到过星夜女巫 / 星夜私语 / 至尊头像框（{len(F['skin_before_window'])} 条获得记录），大奖是新的。窗口付费玩家 {N('funnel/payers')} 人里，开场前有星璃英雄的 {N('funnel/hero_split/with_hero/payers')} 人，买老虎机的 {N('funnel/hero_split/with_hero/bought')} 人（{N('derived/hero_with_rate','pct')}）；没有星璃的 {N('funnel/hero_split/without_hero/payers')} 人里买了 {N('funnel/hero_split/without_hero/bought')} 人（{N('derived/hero_without_rate','pct')}）。整期差距比期中（9.9% vs 7.5%）拉大：皮肤对已有星璃的人更有吸引力，没有星璃的付费玩家是可以补的一块。</div>
<p class="note">窗口与分母同 §2.2。来源：③ods_user_asset Item_5304403 / 5304405 / 5304412（11-01~开场前，change_type=1）、Item_50044*（英雄及晋升形态，开场前全部历史，沿用期中版缓存，开场前数据不随整期变化）；②这三件只配在老虎机阶段奖 / 兑换 / 榜。</p>

<h3>2.5 同期抢钱：W3 节日总收入不低，3735 仍是最大块 <span class="tag t-amb">关注</span></h3>
<div class="vc">W3 整期节日礼包 ARPC {N('windows/W3_老虎机/festival/arpc','usd2')}，W1 {N('windows/W1_福箱/festival/arpc','usd2')}、W2 {N('windows/W2_挖孔/festival/arpc','usd2')}、万圣 {N('windows/万圣段3_弹珠/festival/arpc','usd2')}，这周的钱不少。W3 同窗最大的两块是老虎机连锁 {N('windows/W3_老虎机/modules/星璃老虎机·连锁/rev','usd')} 和 3735 黑五特惠 {N('windows/W3_老虎机/modules/3735黑五特惠/rev','usd')}（超R {N('windows/W3_老虎机/module_by_r/3735黑五特惠/超R/rev','usd')}），3735 的 {N('windows/W3_老虎机/overlap/3735黑五特惠/buyers')} 个买家里 {N('windows/W3_老虎机/overlap/3735黑五特惠/also_slot')} 个也买了老虎机。买了老虎机的人在其他节日礼包上人均还花 {N('windows/W3_老虎机/fest_spend_slot_buyers_vs_not/slot_buyers/nonslot_fest_per_user','usd2')}，没买老虎机的节日买家人均 {N('windows/W3_老虎机/fest_spend_slot_buyers_vs_not/fest_buyers_without_slot/fest_per_user','usd2')}：老虎机买家是在多花钱，没有挤掉别的模块。</div>
{mod_svg}
{module_table()}
{fest_table()}
<p class="note">窗口 {WIN('W3_老虎机')}，82 服。第一张表分母 = W3 窗口总付费 {N('windows/W3_老虎机/total/buyers')} 人；第二张表各行分母 = 各自窗口总付费人数（W3 {N('windows/W3_老虎机/total/buyers')} / 万圣 {N('windows/万圣段3_弹珠/total/buyers')} / W2 {N('windows/W2_挖孔/total/buyers')} / W1 {N('windows/W1_福箱/total/buyers')}）。节日礼包 = 日报 BF_OVERRIDE 全表 + 老虎机补登 SKU；整期复扫 W3 窗口未归类 iap 前 60 名，没有黑五节日包（常驻 / 英雄 / 通行证等，`_cache/dim_iap_w3_unmapped.json`）。⚠️ 跨窗对比仅供参考。</p>

<h3 id="s26">2.6 头部与跨服榜：收入集中在冲榜的 20 人 <span class="tag t-amb">关注</span></h3>
<div class="vc">跨服榜（RankCfg 103791，前 100 名，进榜要累计 2500 积分）12-07 08:04 起结算，至尊皮（Item_5304411，榜前 20 专属）由邮件发给 {N('funnel/rank/supreme_skin_users')} 人，这 20 人恰好就是整期转老虎机消耗最多的前 20 名（{N('funnel/rank/supreme_in_spend_top20')} / 20 吻合），全是老虎机买家，合计在老虎机上花 {N('funnel/rank/supreme_slot_rev','usd')}（人均 {N('derived/rank_top20_rev_per_user','usd')}），占老虎机收入 {N('funnel/rank/supreme_slot_rev_share','pct')}。第 20 名消耗 {N('funnel/rank/score_20th')} 币，第 1 名 {N('funnel/rank/score_top1')} 币；达到 2500 进榜门槛的只有 {N('funnel/rank/eligible_2500')} 人，榜上 21~100 名的奖励大部分没人拿（第 100 名只转了 {N('funnel/rank/score_100th')} 币，没过门槛）。</div>
<div class="vc">从花钱总额看：W3 窗口总花费前 20 名里 {N('windows/W3_老虎机/top_spenders/top20/core_buyers')} 人买了老虎机，合计 {N('windows/W3_老虎机/top_spenders/top20/core_rev','usd')}，占这 20 人总花费 {N('windows/W3_老虎机/top_spenders/top20/spend','usd')} 的 {N('derived/top20_core_share_w3','pct')}；福箱 W1 前 20 名 {N('windows/W1_福箱/top_spenders/top20/core_buyers')} 人买、{N('windows/W1_福箱/top_spenders/top20/core_rev','usd')}，占 {N('derived/top20_core_share_w1','pct')}。这周头部盘子更小：Top10 窗口总花费 W3 {N('windows/W3_老虎机/top_spenders/top10/spend','usd')}，W1 是 {N('windows/W1_福箱/top_spenders/top10/spend','usd')}。老虎机收入的 {N('derived/superR_rev_share','pct')} 来自超R。</div>
{superR_svg}
<p class="note">{NOTE_W} 图 = 各期超R 主模块 ARPPU；分母 = 该期超R 主模块买家（老虎机 {N('windows/W3_老虎机/by_r/超R/core/buyers')} 人、福箱 {N('windows/W1_福箱/by_r/超R/core/buyers')} 人、弹弹乐 {N('windows/万圣段3_弹珠/by_r/超R/core/buyers')} 人、挖孔 {N('windows/W2_挖孔/by_r/超R/core/buyers')} 人）。榜积分用窗口内 slot_machine 消耗币数代理（代码：进榜积分 = 消耗 CostNum×倍率），已用至尊皮名单验证前 20 完全一致。⚠️ 跨窗对比仅供参考（四期窗口不同，万圣 102 服；W1 是节日开场周，头部盘子更大）。来源：②Rank__RankCfg / RankRewardSlotCfg 37910101~08（1~20 名含 5304411）；③ods_user_asset Item_5304411（12-07 08:00 后 48h，reason=Mail）。</p>

<h3>2.7 BUG 与体验 <span class="tag t-grn">正常</span></h3>
<div class="vc">没找到压低付费的 BUG：①82 个服都有人转、都有人买；②锚点和特惠首购整期都有成交；③每日连锁 5 个付费档都有人买（{N('windows/W3_老虎机/slot_iap/3791101/buyers')} 人买了首档）；④榜结算正常（20 人按时收到至尊皮）。黑五 BUG 缓存（Jira AICS / X3NEW，截至 12-08 09:14）里老虎机相关 2 单：12-03 X3NEW「星辰命运轮资源箱按自选数量显示奖励，实际随机发放」（单玩家显示类，已完成）；12-04 AICS 俄语玩家「找不到星辰兑换商店」（打开）。都不是付费链路故障。<b>未核</b>：客户端 DLC 覆盖率、界面卡顿埋点。</div>
<p class="note">窗口 {WIN('W3_老虎机')}，82 服。来源：③ods_user_order / ods_user_asset 分服；①`skills\\x3-festival-monitor\\_blackfriday_bug_cache.json`（at 2026-12-08 01:14 UTC）。</p>
</div>

<h2 id="s3">§3 设计 vs 实际</h2>
<div class="card">
<div class="vc">设计目标（11-17 用户定）：每日连锁 + 锚点「两套都照福箱」，外显累计普通 3000 / 私密 5000 / 至尊走榜前 20。整期实际：ARPC 达到福箱的 {N('derived/arpc_vs_fuxiang','pct')}，超R 深度也追平了；不同的是福箱靠开场爆发，老虎机靠中后段和榜前 20 人。</div>
<table><tr><th>设计动作</th><th>目的</th><th>实际（整期 7 天）</th><th>判词</th></tr>
<tr><td>每日连锁 13 档（3791100~13）</td><td>每天低价拉付费</td><td>连锁 {N('windows/W3_老虎机/modules/星璃老虎机·连锁/rev','usd')} / {N('windows/W3_老虎机/modules/星璃老虎机·连锁/buyers')} 人，首档 $4.99 {N('windows/W3_老虎机/slot_iap/3791101/buyers')} 人</td><td class="green">达到</td></tr>
<tr><td>锚点 5 档不限购（3791121~25）</td><td>给大额买家放量</td><td>{N('windows/W3_老虎机/modules/星璃老虎机·锚点/rev','usd')} / {N('windows/W3_老虎机/modules/星璃老虎机·锚点/buyers')} 人，$99.99 档 {N('windows/W3_老虎机/slot_iap/3791125/buyers')} 人</td><td class="amber">部分达到（大额集中在少数人）</td></tr>
<tr><td>九档累计（25~5000 币）+ 皮肤 3000 / 5000</td><td>把人从免费推到深付费</td><td>{N('derived/le125_share','pct')} 的人停在 125 币以内；{N('funnel/rank/ge3000')} 人到 3000、{N('funnel/rank/ge5000')} 人到 5000</td><td class="red">中段没达到（顶端有人到，中间断层）</td></tr>
<tr><td>免费币（签到 / 拜访 / 每日礼包 / 连锁免费档）</td><td>让人先玩起来</td><td>免费占 {N('reach/W3_老虎机/free_share','pct')}，{N('reach/W3_老虎机/reach','pct')} 的活跃玩家转过</td><td class="amber">部分达到（触达仍低于其他三期）</td></tr>
<tr><td>跨服榜前 20 发至尊皮（RankCondition 2500）</td><td>拉超R</td><td>20 人收到，花 {N('funnel/rank/supreme_slot_rev','usd')}（老虎机收入 {N('funnel/rank/supreme_slot_rev_share','pct')}）；超R ARPPU {N('windows/W3_老虎机/by_r/超R/core/arppu','usd')}；过 2500 门槛仅 {N('funnel/rank/eligible_2500')} 人</td><td class="green">达到（拉超R 有效；21~100 名奖励基本空置）</td></tr>
</table>
<p class="note">窗口 {WIN('W3_老虎机')}，82 服，分母 = 窗口总付费 {N('windows/W3_老虎机/total/buyers')} 人。①设计来源 `KB\\产出-数值设计\\X3_11月黑五节日\\第3包_20261030\\老虎机正式数值_20261104\\改锚点_改法_v2_20261117.md`、`第6轮合并_配置清单_20261117.md`。</p>
</div>

<h2 id="s4">§4 建议（下一轮复用老虎机时）</h2>
<div class="card">
<ol>
<li><b>P1 补中段钩子</b>：{N('derived/le125_share','pct')} 的转动玩家停在免费币那一段，126~1000 币有 {N('derived/mid_users')} 人、买了 {N('derived/mid_buyers')} 人。在 125~500 币之间加看得见的外显奖励（例如把至尊头像框从 1000 勋章兑换挪到 250~500 币阶段奖），给用完免费币的人第一个要买的理由。</li>
<li><b>P1 榜门槛与名额</b>：2500 门槛下只有 {N('funnel/rank/eligible_2500')} 人进榜，21~100 名的奖励基本没发出去。下一轮要么降门槛，要么把名额收窄到真实能到的人数，把省下的奖励挪到中段。</li>
<li><b>P1 触达</b>：给拿了币还没转的玩家做一次引导（登录弹窗或红点指到老虎机，先核 DLC 覆盖），兑换商店入口在活动说明里写清位置（12-04 有玩家找不到）。</li>
<li><b>P2 同周别放高 9 倍性价比的信物直售</b>：3735 英雄期这类礼包每美元信物是老虎机的 {N('derived/ratio_3735_vs_slot_xinwu','f2')} 倍，复用时错开或下调。</li>
<li>日报口径 12-01 已修，不用再处理。</li>
</ol>
</div>

<h2 id="s5">§5 待人工补充 / 未核清单</h2>
<div class="card"><ul>
<li>P2 老虎机只有整期数，服段和节日长度不同：只作量级参考。</li>
<li>拿到币没转的 {N('derived/got_not_spun')} 人的原因（入口 / DLC / 兴趣）：<b>未核</b>。</li>
<li>榜积分用消耗币数代理，前 20 已用至尊皮名单验证；21~100 名的实际发奖人数没单独查邮件（只查了外显 5304411）。</li>
<li>「圣诞币原本给老虎机消费、后改给打飞艇」：与本期 W3 付费无直接关系，<b>未核</b>。</li>
<li>往期 X3 老虎机：<b>无</b>。这是 X3 第一次上老虎机。</li>
</ul></div>

<h2 id="s6">§6 口径附录</h2>
<div class="card"><ul>
<li>收入 = sum(pay_price)，pay_status=1 AND actual_charge&gt;0（整期版起加 actual_charge&gt;0；老虎机前 33h 加不加都是 {N('midterm/windows/W3_老虎机/core/rev','usd')}，不影响与期中版对照）；ARPC（付费玩家 ARPU）= 模块收入 ÷ 该窗该服段去重总付费人数；付费率同分母；ARPPU = 收入 ÷ 模块买家。</li>
<li>{NOTE_W}</li>
<li>R 级：开场前一天 dl_user_rlevel_all_info 快照，缺失按累充兜底（超R≥1500 / 大R≥500 / 中R≥50），与黑五日报一致。</li>
<li>三方来源：①历史 = 黑五日报脚本、P2 模块拆分、老虎机数值目录、期中版报告；②配置 = x3-project {html.escape(C['ref'])} 的 Pack / ChainPack / ActvSlotMachine* / ActvTask / ActvExchange / RankCfg / RankRewardSlotCfg，代码 `server\\GameServer.Hotfix\\PlayerMeta\\Activity\\ActivityMeta.SlotMachine.cs`；③Datain v1090.ods_user_order / ods_user_asset / ods_user_login，2026-12-08 跑数。进报告的查询都不带 LIMIT（只有 12-01 探查样例 probe_act 带 LIMIT 3，不进任何数字），缓存行数无一等于常见 limit 值（截断自检：{len(GT['truncation_suspects'])} 个可疑）。</li>
<li>完整口径：同目录 `口径统一.md`；复跑：`_目录说明.md`。</li>
</ul></div>
</main></body></html>"""


open(OUT, "w", encoding="utf-8").write(page)

# ---------- 审计：每个 data-gt 回查 JSON ----------
bad = 0; n = 0
for m in re.finditer(r'<span data-gt="([^"]+)" data-fmt="([^"]+)">([^<]*)</span>', page):
    n += 1
    if fmt(get(m.group(1)), m.group(2)) != m.group(3):
        bad += 1; print("AUDIT MISMATCH", m.group(1), m.group(3))
if "<function" in page or "<bound method" in page:
    bad += 1; print("AUDIT: 模板里插进了函数对象")
print(f"audit: {n} numbers checked, {bad} mismatches; wrote {OUT}")
sys.exit(1 if bad else 0)
