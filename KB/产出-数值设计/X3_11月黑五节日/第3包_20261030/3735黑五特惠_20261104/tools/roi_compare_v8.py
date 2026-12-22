# -*- coding: utf-8 -*-
"""3735 黑五特惠 v8：玩家买黑五包，比平时买同样东西「明显更赚」吗？（2026-11-04 用户：
「核心要看的就是，玩家实际买黑五的礼包，他能不能比他正常的时候买，更赚」「而且要明显的赚」）
口径：
- 每样核心投放（钻石、VIP 不算）× 平时单价 = 平时买齐要花多少钱。
- 平时单价两套：
  · 高频纯包口径（v7）：近30天订单最高的纯包 售价÷数量；
  · 保守口径：每样资源取平时能买到的最低单价（目前只影响冒险阅历：常规大包 11000~11005 5万点/$，比限购小包 10997 便宜 12 倍；
    高级木板的限购小包 204901（25个/$）本来就比常规直购 12601~12605（10个/$）便宜，两口径同为 $0.04）。
- 倍数 = 平时价 ÷ 黑五售价；几折 = 黑五售价 ÷ 平时价。「明显赚」目标线（待用户确认）= 倍数 ≥ 2.0（五折及以下），不达标标红。
- 档位：倍数应随档位不降（高档至少不倒挂）。
用法: python -X utf8 roi_compare_v8.py → ../ROI对比_v8_比平时更赚_20261104.html
"""
import os, html
import roi_compare_v5 as V
import roi_compare_v7 as V7

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "ROI对比_v8_比平时更赚_20261104.html")
TARGET = 2.0
PRICES = V.PRICES
FREE = {"1002", "2022"}
NAMES = V7.NAMES
CONS_OVERRIDE = {"1008": 1 / 50000}   # 保守口径：冒险阅历按常规大包 5 万点/$

packs = V7.load_packs(); bm = V7.benchmarks(packs)


def _b(item):
    return bm.get("SHIP_FRAG") if (item in V7.SHIP_FRAG or item == "55015") else bm.get(item)


def unit(item, cons=False):
    if item in FREE: return 0.0
    b = _b(item)
    if not b: return None
    return b["min_usd"] if cons else b["usd"]


def normal_cost(d, cons=False):
    return sum((unit(k, cons) or 0) * n for k, n in d.items() if k not in FREE)


def hero(tok, book):
    return [dict(V.NEW["英雄"][i], **{"52003": tok[i], "19003": book[i]}) for i in range(3)]


def ship(frag):
    return [V7.ship_pack(i, frag[i]) for i in range(3)]


SIREN = [V.NEW["海妖"][i] for i in range(3)]


def siren(coin, expk=1.0):
    return [dict(V.NEW["海妖"][i], **{"1143": coin[i], "1142": int(V.NEW["海妖"][i]["1142"] * expk)}) for i in range(3)]


SIREN_OPTS = {
    "Y0 现方案：驯养经验 56万/140万/280万 + 渊海秘币 5/12/25（已定）": siren([5, 12, 25]),
    "Y1 推荐：渊海秘币加到 14/35/70（秘币纯包是全表最常买的，401 单）": siren([14, 35, 70]),
    "Y2 秘币不动，驯养经验 ×1.9（106万/266万/532万；$49.99 档略低于两侧）": siren([5, 12, 25], 1.9),
}
HERO_OPTS = {
    "H-A 现方案：信物 9/23/47 + 技能书 2/5/10": hero([9, 23, 47], [2, 5, 10]),
    "H-B 只加技能书：信物 9/23/47 + 技能书 20/50/100": hero([9, 23, 47], [20, 50, 100]),
    "H-D 信物 20/50/100 + 技能书 20/50/100": hero([20, 50, 100], [20, 50, 100]),
    "H-E 信物 40/100/200 + 技能书 20/50/100（新增价值里技能书多于信物）": hero([40, 100, 200], [20, 50, 100]),
    "H-F 推荐：信物 56/140/280 + 技能书 12/30/60（主要加信物）": hero([56, 140, 280], [12, 30, 60]),
}
SHIP_OPTS = {
    "S1 同舟共济 24/60/120 + 高级木板 300/800/1700": ship([0, 0, 0]),
    "S2 S1 + 航海屏障碎片 10/25/50": ship([10, 25, 50]),
    "S3 S1 + 航海屏障碎片 18/45/90": ship([18, 45, 90]),
    "S4 推荐：S1 + 航海屏障碎片 33/83/166": ship([33, 83, 166]),
}
REC = {"海妖": ("Y1 秘币 14/35/70（需改已定的 5/12/25）", SIREN_OPTS["Y1 推荐：渊海秘币加到 14/35/70（秘币纯包是全表最常买的，401 单）"]),
       "英雄": ("H-F", HERO_OPTS["H-F 推荐：信物 56/140/280 + 技能书 12/30/60（主要加信物）"]),
       "船只": ("S4", SHIP_OPTS["S4 推荐：S1 + 航海屏障碎片 33/83/166"])}
CUR = {"海妖": SIREN, "英雄": HERO_OPTS["H-A 现方案：信物 9/23/47 + 技能书 2/5/10"], "船只": SHIP_OPTS["S1 同舟共济 24/60/120 + 高级木板 300/800/1700"]}


def mult_cell(m):
    cls = "ok" if m >= TARGET else "bad"
    return f"<td class={cls}><b>{m:.2f}×</b><br><small>{1 / m * 10:.1f} 折</small></td>"


def mono(ms):
    return "✅ 不倒挂" if all(ms[i + 1] >= ms[i] - 0.005 for i in range(len(ms) - 1)) else "🔴 高档反而更不划算"


def detail(d):
    return "<br>".join(f"{NAMES.get(k, k)} ×{n:,} × ${unit(k):.4g} = <b>${unit(k) * n:,.2f}</b>" + (f" <small>（保守 ${unit(k, True) * n:,.2f}）</small>" if unit(k, True) != unit(k) else "")
                       for k, n in d.items() if k not in FREE)


def main_rows(plan):
    h = ""
    for th, (tag, lst) in plan.items():
        ms = []; msc = []
        for i, d in enumerate(lst):
            p = PRICES[i]; nc = normal_cost(d); ncc = normal_cost(d, True); ms.append(nc / p); msc.append(ncc / p)
            h += (f"<tr><td>{th}</td><td>${p}</td><td class=l><small>{detail(d)}</small><br><small class=mut>另送钻石×{d.get('1002', 0):,}、VIP×{d.get('2022', 0)}（不算）</small></td>"
                  f"<td>${nc:,.2f}</td>{mult_cell(nc / p)}<td>${ncc:,.2f}</td>{mult_cell(ncc / p)}</tr>")
        h += f"<tr class=sum><td colspan=3>{th}（{html.escape(tag)}）三档：{mono(ms)}（高频口径） / {mono(msc)}（保守口径）</td><td colspan=4></td></tr>"
    return h


def opt_rows(opts):
    h = ""
    for name, lst in opts.items():
        cells = ""
        for i, d in enumerate(lst):
            p = PRICES[i]; m = normal_cost(d) / p; mc = normal_cost(d, True) / p
            cells += f"<td class={'ok' if mc >= TARGET else 'bad'}><b>{m:.2f}×</b> / {mc:.2f}×<br><small>平时 ${normal_cost(d):,.0f} / ${normal_cost(d, True):,.0f}</small></td>"
        ms = [normal_cost(d) / PRICES[i] for i, d in enumerate(lst)]
        h += f"<tr><td class=l>{html.escape(name)}</td>{cells}<td>{mono(ms)}</td></tr>"
    return h


def bench_rows():
    h = ""
    for key, nm in V7.RES:
        b = bm[key]
        if not b: continue
        x = b["pack"]; m = b["min_pack"]
        note = (f"（实付 ${x['price']}，配置价 ${x['cfg_price']}）" if abs(x['price'] - x['cfg_price']) > 0.01 else "") + (f"（{x['weekly']}）" if x.get("weekly") else "")
        same = m["id"] == x["id"]
        h += (f"<tr><td>{nm}</td><td class=l>{x['id']} {html.escape(x['note'][:18])} ${x['price']} = {NAMES.get(b['item'], b['item'])}×{b['qty']:,}{note}，近30天 {x['orders']} 单</td><td>${b['usd']:.4g}</td>"
              f"<td class=l>{'同左' if same else f'${b[chr(109)+chr(105)+chr(110)+chr(95)+chr(117)+chr(115)+chr(100)]:.4g}：' + m['id'] + ' ' + html.escape(m['note'][:18]) + ' $' + str(m['price']) + ' = ' + format(b['min_qty'], ',') + '，' + str(m['orders']) + ' 单'}</td></tr>")
    return h


def main():
    cur_rows = main_rows({th: ("现方案", CUR[th]) for th in CUR})
    rec_rows = main_rows(REC)
    def worst(lst): return min(normal_cost(d, True) / PRICES[i] for i, d in enumerate(lst))
    concl = "；".join(f"{th} 现方案最低 {worst(CUR[th]):.3f}× → 推荐方案最低 {worst(REC[th][1]):.3f}×" for th in CUR) + "（保守口径，取三档最低）"
    page = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>3735 比平时更赚吗</title><style>
:root{{--bg:#fbfaf7;--fg:#222;--mut:#777;--line:#ddd}}
body{{margin:0;background:var(--bg);color:var(--fg);font:14px/1.6 "Microsoft YaHei",sans-serif}} main{{max-width:1200px;margin:0 auto;padding:22px 16px}}
h1{{font-size:22px;margin:0 0 6px}} h2{{font-size:17px;margin:22px 0 8px}} .sub,.mut{{color:var(--mut)}}
.wrap{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;min-width:780px;background:#fff}} th,td{{border:1px solid var(--line);padding:5px 8px;text-align:right;vertical-align:top}}
th{{background:#f1eee6;text-align:center}} td.l{{text-align:left;min-width:300px}} td:first-child{{text-align:left}}
td.ok{{background:#e8f6e8}} td.bad{{background:#fde4e1;color:#a1150b}} tr.sum td{{background:#f7f3e8;text-align:left}}
.box{{background:#fff;border:1px solid var(--line);border-radius:8px;padding:10px 14px;margin:10px 0}}
</style></head><body><main>
<h1>3735 黑五特惠：玩家买黑五包，比平时买同样东西更赚多少？（v8）</h1>
<div class=box><b>怎么算</b>：把每个包里的核心投放（<b>钻石、VIP 不算</b>）按「平时能买到的单价」折成钱 = <b>平时买齐要花多少</b>。
<b>倍数 = 平时价 ÷ 黑五售价</b>（几折 = 反过来）。「明显赚」目标线先按 <b>≥ 2 倍（五折及以下）</b>，<b>待你确认</b>；绿 = 达标，红 = 不达标。
平时单价两套：高频纯包口径（玩家近 30 天买得最多的纯包）/ 保守口径（近 30 天 ≥10 单的纯包里单价最低的那个）。售价一律按订单实付中位（含周礼包优惠价）；周卡把 7 天每日奖励算进总量。表格里「A / B」= 高频口径 / 保守口径。<br>
<b>结论</b>：{concl}。</div>
<h2>① 推荐方案（每个包一行）</h2><div class=wrap><table><tr><th>期</th><th>黑五售价</th><th>核心投放 × 平时单价</th><th>平时价（高频）</th><th>倍数（高频）</th><th>平时价（保守）</th><th>倍数（保守）</th></tr>{rec_rows}</table></div>
<h2>② 现方案（对照：哪里不达标）</h2><div class=wrap><table><tr><th>期</th><th>黑五售价</th><th>核心投放 × 平时单价</th><th>平时价（高频）</th><th>倍数（高频）</th><th>平时价（保守）</th><th>倍数（保守）</th></tr>{cur_rows}</table></div>
<h2>③-0 海妖期选项</h2><div class=wrap><table><tr><th>选项（表内：高频口径 / 保守口径）</th>{''.join(f'<th>${p}</th>' for p in PRICES)}<th>档位</th></tr>{opt_rows(SIREN_OPTS)}</table></div>
<h2>③ 英雄期选项（现方案倍数不到 1：买黑五包比平时买还亏，必须修）</h2>
<p class=sub>优先加玩家最常买的核心资源：万能信物的高频纯包（周礼包 310120，实付 $4.99=10 个，近30天 90 单）比技能书纯包（10140，17 单）买得多得多，所以推荐 H-F 主要加信物。冒险阅历按保守口径只值 $0.24~1.20，保留但不靠它凑数。达标以保守口径为准（高频口径里阅历用的是 $0.99 限购小包，单价偏高约 12 倍）。</p>
<div class=wrap><table><tr><th>选项</th>{''.join(f'<th>${p}</th>' for p in PRICES)}<th>档位</th></tr>{opt_rows(HERO_OPTS)}</table></div>
<h2>④ 船只期选项（同舟共济 1.2 个/$ 已定；木板多送 300/800/1700）</h2>
<p class=sub>航海屏障碎片 55004 = 生命周期里卖得最多的船只技能碎片（600002，近30天 203 单）；同舟共济 55015 没有付费纯包，按同族这个包的 $1.11/个算。</p>
<div class=wrap><table><tr><th>选项</th>{''.join(f'<th>${p}</th>' for p in PRICES)}<th>档位</th></tr>{opt_rows(SHIP_OPTS)}</table></div>
<h2>⑤ 平时单价从哪来</h2><div class=wrap><table><tr><th>资源</th><th>高频纯包</th><th>高频口径单价</th><th>保守口径单价</th></tr>{bench_rows()}</table></div>
<p class=sub>订单：Datain v1090.ods_user_order，2026-10-05~11-03，全服，pay_status=1。配置快照 !4997 tip 8918d4fe8ce（git show）。数量都是建议值，用户定了再改配置。</p>
</main></body></html>"""
    open(OUT, "w", encoding="utf-8").write(page)
    print(OUT); print(concl)
    for th, (tag, lst) in REC.items():
        print(th, tag, [round(normal_cost(d) / PRICES[i], 2) for i, d in enumerate(lst)], [round(normal_cost(d, True) / PRICES[i], 2) for i, d in enumerate(lst)])
    for name, lst in {**SIREN_OPTS, **HERO_OPTS, **SHIP_OPTS}.items():
        print(name, [round(normal_cost(d, True) / PRICES[i], 2) for i, d in enumerate(lst)])


if __name__ == "__main__":
    main()
