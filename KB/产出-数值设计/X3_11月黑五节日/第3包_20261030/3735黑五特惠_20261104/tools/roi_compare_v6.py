# -*- coding: utf-8 -*-
"""3735 黑五特惠礼包内容 · 对比生命周期礼包（v6，2026-11-04 用户纠正口径后）。
用户原话：「你得对比一下生命周期的礼包，而且之前节日包一般不纯投养成线」。
- 主基准 = 生命周期礼包：Pack.TriggerType ∈ 养成进度触发（2 玩家等级/8 功能开启/9 获得英雄/10 英雄升星/12 任务计数/
  20~22 海妖等级·技能·经验耗尽/25 觉醒/28 缚饰/100~103 船只等级·装备·改造·技能等级），IsOn=1、现金价。
- 购买频次：Datain v1090.ods_user_order，pay_status=1，2026-10-05~11-03，全服（data/orders30_iap_20261005_1103.json）。
- 按资源线对齐：英雄（万能信物52003/传奇技能书19003/专属信物510xx）、船只（技能碎片550xx/高级木板55100/硬木板1015）、
  海妖（驯养经验1142/渊海秘币1143），各算「个/$」中位 + 订单加权均值 + 高频档。
- 往期节日包是混投，只留总 ROI 区间作参考，不再按单项资源对齐（撤回「技能书对齐节日 1.8 本/$」）。
- 估值、额外%（原价值口径A=原Tag等比）沿用 roi_compare_v5.py。
用法: python -X utf8 roi_compare_v6.py → ../ROI对比_v6_生命周期_20261104.html
"""
import os, re, json, html, statistics, collections
import roi_compare_v5 as V

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ROI对比_v6_生命周期_20261104.html")
ORD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "orders30_iap_20261005_1103.json")
LT = {"2", "8", "9", "10", "12", "20", "21", "22", "25", "28", "100", "101", "102", "103"}
TT_NAME = {"2": "玩家等级", "8": "功能开启", "9": "获得英雄/天赋升星", "10": "英雄升星", "12": "任务计数", "20": "海妖升级", "21": "海妖技能", "22": "海妖经验耗尽",
           "25": "海妖觉醒", "28": "缚饰", "100": "船只等级", "101": "船只装备", "102": "船只改造", "103": "船只技能等级"}
SHIP_FRAG = {str(i) for i in range(55001, 55023)}
FAM = {
    "英雄": [("52003", "万能传奇信物"), ("19003", "传奇技能书"), ("HERO_SPEC", "专属英雄信物(510xx)")],
    "船只": [("SHIP_FRAG", "船只技能碎片(55001~55022)"), ("55100", "高级木板"), ("1015", "硬木板")],
    "海妖": [("1142", "驯养经验"), ("1143", "渊海秘币")],
}
MINE_KEY = {"英雄": {"52003": "52003", "19003": "19003"}, "船只": {"SHIP_FRAG": "55015", "55100": "55100"}, "海妖": {"1142": "1142", "1143": "1143"}}


def qty(items, key):
    if key == "SHIP_FRAG":
        return sum(v for k, v in items.items() if k in SHIP_FRAG)
    if key == "HERO_SPEC":
        return sum(v for k, v in items.items() if k.startswith("510") and len(k) == 5)
    return items.get(key, 0)


def lifecycle():
    od = {x["iap_id"]: x for x in json.load(open(ORD, encoding="utf-8"))["data"]}
    PH, P = V.load("Pack__Pack.tsv"); pi = {h: i for i, h in enumerate(PH)}
    _, PP = V.load("Pack__PackPrice.tsv"); price = {r[0]: int(r[1]) / 100 for r in PP if r and r[1].isdigit()}
    RH, R = V.load("Reward__Reward.tsv"); ri = {h: i for i, h in enumerate(RH)}
    grp = collections.defaultdict(collections.Counter)
    for r in R:
        if len(r) > ri["MinNum"] and r[ri["MinNum"]].isdigit():
            grp[r[ri["RewardID"]]][r[ri["ItemID"]]] += int(r[ri["MinNum"]])
    out = []
    for r in P:
        if len(r) <= pi["Content"] or r[pi["IsOn"]] != "1" or r[pi["TriggerType"]] not in LT: continue
        p = price.get(r[pi["Price"]])
        if not p or p < 0.99: continue
        items = dict(grp.get(r[pi["Content"]], {}))
        if not items: continue
        o = od.get(r[0], {})
        unknown = [k for k in items if k not in V.UNIT]
        out.append(dict(id=r[0], note=r[2], tt=r[pi["TriggerType"]], price=p, items=items, orders=o.get("orders", 0), buyers=o.get("buyers", 0),
                        roi=V.roi(items, p), unknown=unknown))
    return out


def stat(lc, key):
    xs = [(qty(x["items"], key) / x["price"], x["orders"], x) for x in lc if qty(x["items"], key) > 0]
    if not xs: return None
    med = statistics.median(v for v, _, _ in xs)
    w = sum(o for _, o, _ in xs)
    wavg = sum(v * o for v, o, _ in xs) / w if w else None
    hot = sorted(xs, key=lambda t: -t[1])[:3]
    return dict(n=len(xs), med=med, wavg=wavg, orders=w, hot=hot)


def mine_per_dollar(th, key):
    vs = [V.NEW[th][i].get(key, 0) / V.PRICES[i] for i in range(3)]
    return statistics.median(vs) if any(vs) else None


def opts():
    """调数选项，参照物=生命周期包。直接加（不扣），给 ROI 与额外%。"""
    def build(th, item, ns):
        rs = []
        for i, n in enumerate(ns):
            d = dict(V.NEW[th][i]); d[item] = n
            o = V.OLD[th][i]; p = V.PRICES[i]
            rs.append(dict(roi=V.roi(d, p), tag=(1 + V.TAG[th]) * V.val(d) / V.val(o) - 1, n=n))
        return rs
    hero = [("A 2/5/10（现方案，0.10 本/$）", build("英雄", "19003", [2, 5, 10])),
            ("B 5/12/25（0.25 本/$ = 生命周期高频破冰阶梯包 2009001）", build("英雄", "19003", [5, 12, 25])),
            ("C 8/20/40（0.40 本/$ = 生命周期英雄升星皮肤包上沿）", build("英雄", "19003", [8, 20, 40]))]
    ship = [("A 10/25/50（现方案，0.50 个/$）", build("船只", "55015", [10, 25, 50])),
            ("B 18/45/90（0.90 个/$ = 生命周期最高频的船只技能功能开启包 600002）", build("船只", "55015", [18, 45, 90])),
            ("C 32/80/160（1.6 个/$ = 生命周期船只技能等级触发包）", build("船只", "55015", [32, 80, 160]))]
    return hero, ship


def fmt(x, n=2):
    return "—" if x is None else (f"{x:,.0f}" if abs(x) >= 100 else f"{x:.{n}f}")


def main():
    lc = lifecycle()
    fam_rows = ""
    for th, lst in FAM.items():
        for key, nm in lst:
            s = stat(lc, key)
            mk = MINE_KEY[th].get(key)
            mine = mine_per_dollar(th, mk) if mk else None
            ratio = (mine / s["wavg"]) if (s and mine and s["wavg"]) else None
            ratio_m = (mine / s["med"]) if (s and mine and s["med"]) else None
            hot = "；".join(f"{x['id']} {html.escape(x['note'][:16])} ${x['price']} {v:,.2f}/$ ×{o}单" for v, o, x in s["hot"]) if s else "—"
            mine_lbl = (f"{fmt(mine)}" + (f"<small>（{V.NAMES.get(mk, mk)}）</small>" if mk and mk != key else "")) if mine else "本包无"
            fam_rows += (f"<tr><td>{th}</td><td class=l>{nm}</td><td>{fmt(s['med']) if s else '—'}</td><td>{fmt(s['wavg']) if s else '—'}</td>"
                         f"<td>{s['n'] if s else 0}包 / {s['orders'] if s else 0}单</td><td><b>{mine_lbl}</b></td>"
                         f"<td><b>{(f'{ratio_m:.2f}×') if ratio_m else '—'}</b></td><td>{(f'{ratio:.2f}×') if ratio else '—'}</td><td class=l><small>{hot}</small></td></tr>")
    # 整包 ROI 位置：生命周期按价位（只计全有锚的包）
    prices = V.PRICES
    lc_roi = {}
    for p in prices:
        xs = [x for x in lc if abs(x["price"] - p) < 0.01 and not x["unknown"]]
        xs_all = [x for x in lc if abs(x["price"] - p) < 0.01]
        w = sum(x["orders"] for x in xs)
        lc_roi[p] = (statistics.median([x["roi"] for x in xs]) if xs else None,
                     (sum(x["roi"] * x["orders"] for x in xs) / w) if w else None, len(xs), len(xs_all) - len(xs))
    base = V.baselines()
    fest = {}
    for p in prices:
        xs = [b["roi"] for b in base if b["price"] == p and not b["unknown"] and b["group"] != "周特惠"]
        fest[p] = (min(xs), max(xs), statistics.median(xs)) if xs else None
    rows9 = []
    for th in V.NEW:
        for i in range(3):
            p = prices[i]; d = V.NEW[th][i]; o = V.OLD[th][i]
            rows9.append(dict(th=th, p=p, d=d, roi=V.roi(d, p), old=V.roi(o, p), novip=V.roi(d, p, vip=False), tag=(1 + V.TAG[th]) * V.val(d) / V.val(o) - 1))
    pos = ""
    for r in rows9:
        m, wa, n, nx = lc_roi[r["p"]]; f = fest[r["p"]]
        pos += (f"<tr><td>{r['th']}</td><td>${r['p']}</td><td><b>{fmt(r['roi'])}</b></td><td>{fmt(m)}<small>（{n}包{('+' + str(nx) + '含未锚') if nx else ''}）</small></td><td>{fmt(wa)}</td>"
                f"<td>{(f'{r['roi'] / m:.2f}×') if m else '—'}</td><td>{(f'{f[0]:.2f}~{f[1]:.2f}（中位 {f[2]:.2f}）') if f else '—'}</td></tr>")
    t9 = "".join(f"<tr><td>{r['th']}</td><td>${r['p']}</td><td class=l>{html.escape('、'.join(f'{V.NAMES.get(k, k)}×{v:,}' for k, v in r['d'].items()))}</td>"
                 f"<td>{fmt(r['old'])}</td><td><b>{fmt(r['roi'])}</b></td><td>{fmt(r['novip'])}</td><td>{V.TAG[r['th']] * 100:.0f}%</td><td><b>{r['tag'] * 100:.0f}%</b></td></tr>" for r in rows9)
    sens = "".join(f"<tr><td>${prices[i]}</td>" + "".join(f"<td>{fmt(V.roi(V.NEW['船只'][i], prices[i], unit=dict(V.UNIT, **{'55015': v})))}</td>" for v in V.SENS_55015.values()) + "</tr>" for i in range(3))
    hero_o, ship_o = opts()
    def opt_table(title, lst):
        return (f"<div class=wrap><table><tr><th>{title}</th>" + "".join(f"<th>${p}</th>" for p in prices) + "</tr>" +
                "".join(f"<tr><td class=l>{html.escape(n)}</td>" + "".join(f"<td>{fmt(r['roi'])}<br><small>额外 {r['tag'] * 100:.0f}%</small></td>" for r in rs) + "</tr>" for n, rs in lst) + "</table></div>")
    hot_tt = collections.Counter()
    for x in lc: hot_tt[x["tt"]] += x["orders"]
    tt_s = "、".join(f"{TT_NAME.get(k, k)} {v}单" for k, v in hot_tt.most_common(8))
    # 一句话结论（数据驱动）
    def ratio_of(th, key):
        s = stat(lc, key); mk = MINE_KEY[th].get(key); mine = mine_per_dollar(th, mk) if mk else None
        return ((mine / s["med"]) if s["med"] else None, (mine / s["wavg"]) if s["wavg"] else None) if (s and mine) else None
    rr = {"海妖驯养经验": ratio_of("海妖", "1142"), "英雄技能书": ratio_of("英雄", "19003"), "船只技能碎片": ratio_of("船只", "SHIP_FRAG"), "船只高级木板": ratio_of("船只", "55100")}
    rr_s = "；".join(f"{k} 中位 {v[0]:.2f}× / 加权 {v[1]:.2f}×" for k, v in rr.items() if v)
    lc_vs = [r["roi"] / lc_roi[r["p"]][0] for r in rows9 if lc_roi[r["p"]][0]]
    concl = (f"① 养成资源每美元给量 ÷ 生命周期包：{rr_s}——海妖经验比生命周期多，英雄技能书、船只碎片和木板都比生命周期少。"
             f"英雄万能信物生命周期包几乎不投（只有 1 个破冰阶梯包 0.1 个/$），没法直接对齐；生命周期英雄包投的是专属信物（见下表）。"
             f"② 整包 ROI：九个包是同价生命周期包中位的 {min(lc_vs):.2f}~{max(lc_vs):.2f} 倍；往期节日包同价 ROI 区间见表，3735 在区间内。") if lc_vs else ""
    page = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>3735 生命周期对比</title><style>
:root{{--bg:#fbfaf7;--fg:#222;--mut:#666;--line:#ddd;--hl:#fff3d6}}
body{{margin:0;background:var(--bg);color:var(--fg);font:14px/1.6 "Microsoft YaHei",sans-serif}} main{{max-width:1200px;margin:0 auto;padding:22px 16px}}
h1{{font-size:22px;margin:0 0 6px}} h2{{font-size:17px;margin:22px 0 8px}} .sub{{color:var(--mut)}}
.wrap{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;min-width:760px;background:#fff}} th,td{{border:1px solid var(--line);padding:5px 8px;text-align:right;white-space:nowrap}}
th{{background:#f1eee6;text-align:center}} td.l{{text-align:left;white-space:normal;min-width:240px}} td:first-child{{text-align:left}} small{{color:var(--mut)}}
.box{{background:#fff;border:1px solid var(--line);border-radius:8px;padding:10px 14px;margin:10px 0}} li{{margin:4px 0}}
</style></head><body><main>
<h1>3735 黑五特惠 · 礼包内容对比生命周期礼包（v6，数量待定，不改配置）</h1>
<p class=sub>配置快照：!4997 tip 8918d4fe8ce。成交口径 1 USD = 500 钻。购买频次：Datain 近 30 天订单（2026-10-05~11-03，全服，pay_status=1）。往期节日包是混投，只留总 ROI 区间作参考。</p>
<div class=box><b>结论</b>：{concl}</div>
<div class=box style="border-color:#e0a800"><b>给你拍板的问题</b>（参照物＝生命周期礼包；表内是 ROI 和额外%）
<ol><li><b>英雄期传奇技能书给多少？</b>{opt_table('技能书选项', hero_o)}</li>
<li><b>船只期同舟共济碎片给多少？</b>（碎片估值按中位 500 钻/个）{opt_table('同舟共济选项', ship_o)}</li>
<li><b>英雄期冒险阅历留不留？</b>对 ROI 影响 &lt;0.1。</li></ol></div>
<h2>① 每期养成资源：每美元给多少 vs 生命周期包</h2><div class=wrap><table>
<tr><th>期</th><th>资源</th><th>生命周期 个/$ 中位</th><th>生命周期 订单加权</th><th>样本</th><th>3735 v5 个/$</th><th>3735 ÷ 生命周期中位</th><th>3735 ÷ 订单加权</th><th>生命周期高频档（前3）</th></tr>{fam_rows}</table></div>
<p class=sub>生命周期包 = Pack.TriggerType 为养成进度触发（{'、'.join(f'{k}={v}' for k, v in TT_NAME.items())}），IsOn=1、现金价 ≥$0.99。近 30 天订单最多的触发类型：{tt_s}。
船只期 3735 用同舟共济（55015）对生命周期的各船只技能碎片。</p>
<h2>② 整包 ROI 位置</h2><div class=wrap><table><tr><th>期</th><th>价位</th><th>3735 v5 ROI</th><th>生命周期同价 ROI 中位</th><th>生命周期 订单加权</th><th>3735 ÷ 生命周期中位</th><th>往期节日包同价 ROI 区间（参考）</th></tr>{pos}</table></div>
<p class=sub>生命周期 ROI 只计所有道具都有单价锚的包；含专属信物等未定价道具的包另计数（ROI 是下限，不进中位）。</p>
<h2>③ 九个包 v5 方案明细</h2><div class=wrap><table><tr><th>期</th><th>价位</th><th>内容（建议数量）</th><th>原 ROI</th><th>v5 ROI</th><th>不含VIP</th><th>原额外%</th><th>v5 额外%（原价值口径A）</th></tr>{t9}</table></div>
<p class=sub>额外%（A）= (1+原Tag) × 新内容折钻 ÷ 原内容折钻 − 1；1670/1600/1640% 是周特惠继承的面值文案。</p>
<h2>④ 同舟共济估值敏感性（船只期）</h2><div class=wrap><table><tr><th>价位</th>{''.join(f'<th>{k}</th>' for k in V.SENS_55015)}</tr>{sens}</table></div>
<p class=sub>55015 全游戏无发放来源。低 250＝生命周期技能等级触发包 2 个/$；中 500＝技能商店常规 1 个/$；高 1000＝$2/个（同渊海秘币）。</p>
</main></body></html>"""
    open(OUT, "w", encoding="utf-8").write(page)
    print(OUT); print(concl)
    for p, v in lc_roi.items(): print("lc", p, v)


if __name__ == "__main__":
    main()
