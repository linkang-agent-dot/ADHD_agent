# -*- coding: utf-8 -*-
"""3735 黑五特惠礼包内容对比 v7（2026-11-04，用户两次收紧口径后）。
用户原话：「钻石合VIP点数不要算ROI，就算玩家高频买的纯礼包的价格对比」；技能书：「目前礼包设计多少刀1本，实际生命周期多少刀一本，
生命周期里面那个礼包有没有额外送东西」。
口径：
- 钻石 1002、VIP 点数 2022 不计价值（出现在任何包里都忽略）。
- 每种养成资源的基准价 = 「高频纯包」的 $/单位：近 30 天（Datain，2026-10-05~11-03，全服，pay_status=1）有订单、
  除钻石/VIP 外只含这一种资源的现金礼包里，订单数最高的那个；$/单位 = 售价 ÷ 数量（钻石/VIP 白送，不分摊）。
- 船只技能碎片（55001~55022）同族共用一个基准：取族内订单最高的纯碎片包；同舟共济 55015 没有付费纯包，用这个族基准。
- 包价值 = Σ 数量 × 基准 $/单位；ROI = 包价值 ÷ 售价；额外% = ROI − 1。
- 混装包（如 2009001 破冰阶梯）不作基准，只在技能书表里说明。
用法: python -X utf8 roi_compare_v7.py → ../ROI对比_v7_高频纯包口径_20261104.html
"""
import os, json, html, collections
import roi_compare_v5 as V

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "ROI对比_v7_高频纯包口径_20261104.html")
ORD = os.path.join(ROOT, "data", "orders30_iap_20261005_1103.json")
FREE = {"1002", "2022"}
SHIP_FRAG = {str(i) for i in range(55001, 55023)}
RES = [("19003", "传奇技能书"), ("52003", "万能传奇信物"), ("1008", "冒险阅历"), ("1142", "驯养经验"), ("1143", "渊海秘币"),
       ("55100", "高级木板"), ("1015", "硬木板"), ("SHIP_FRAG", "船只技能碎片（同族）")]
NAMES = dict(V.NAMES, **{"55004": "航海屏障碎片", "220002": "提亚马特碎片", "1144": "渊虹咒缚"})
PRICES = V.PRICES


def load_packs():
    od = {x["iap_id"]: x for x in json.load(open(ORD, encoding="utf-8"))["data"]}
    PH, P = V.load("Pack__Pack.tsv"); pi = {h: i for i, h in enumerate(PH)}
    _, PP = V.load("Pack__PackPrice.tsv"); price = {r[0]: int(r[1]) / 100 for r in PP if r and r[1].isdigit()}
    RH, R = V.load("Reward__Reward.tsv"); ri = {h: i for i, h in enumerate(RH)}
    grp = collections.defaultdict(collections.Counter)
    for r in R:
        if len(r) > ri["MinNum"] and r[ri["MinNum"]].isdigit():
            grp[r[ri["RewardID"]]][r[ri["ItemID"]]] += int(r[ri["MinNum"]])
    # 周卡：Pack.ContentID → WeeklyCard（有效期 Validity 天 × 每日奖励 DailyRewards），买下当场给 Content，之后每天再给（11-04 checker 指出 30009 漏算）
    WH, WC = V.load("Pack__WeeklyCard.tsv"); wi = {h: i for i, h in enumerate(WH)}
    weekly = {r[0]: (int(r[wi["Validity"]]), r[wi["DailyRewards"]]) for r in WC if r and r[0] and r[wi["Validity"]].isdigit()}
    packs = {}
    for r in P:
        if len(r) <= pi["Content"]: continue
        p = price.get(r[pi["Price"]])
        if not p: continue
        o = od.get(r[0], {})
        items = collections.Counter(grp.get(r[pi["Content"]], {}))
        wk = ""
        if r[pi["PackType"]] == "4" and r[pi["ContentID"]] in weekly:
            days, rid = weekly[r[pi["ContentID"]]]
            for k, v in grp.get(rid, {}).items(): items[k] += v * days
            wk = f"周卡：当场+每日×{days}天"
        # 实际成交价：优先用近30天订单单价中位（覆盖 PackWeek 等优惠价，11-04 checker 指出 310120 实付 $4.99）
        eff = o.get("p50") or p
        packs[r[0]] = dict(id=r[0], note=r[2], price=eff, cfg_price=p, items=dict(items), orders=o.get("orders", 0), buyers=o.get("buyers", 0),
                           buycount=r[pi["BuyCount"]], ison=r[pi["IsOn"]], weekly=wk)
    return packs


def benchmarks(packs):
    out = {}
    for key, nm in RES:
        cands = []
        for x in packs.values():
            if not x["orders"] or x["id"].startswith("37350"): continue
            rest = {k: v for k, v in x["items"].items() if k not in FREE and v > 0}
            if key == "SHIP_FRAG":
                if len(rest) == 1 and next(iter(rest)) in SHIP_FRAG:
                    k = next(iter(rest)); cands.append((x, k, rest[k]))
            elif set(rest) == {key}:
                cands.append((x, key, rest[key]))
        cands.sort(key=lambda t: -t[0]["orders"])
        if cands:
            x, k, q = cands[0]
            pool = [t for t in cands if t[0]["orders"] >= 10] or cands  # 保守口径：近30天≥10单的纯包里最低单价（排除1~2单的冷门包）
            cheapest = min(pool, key=lambda t: t[0]["price"] / t[2])
            out[key] = dict(name=nm, pack=x, item=k, qty=q, usd=x["price"] / q, top=cands[:4],
                            min_usd=cheapest[0]["price"] / cheapest[2], min_pack=cheapest[0], min_qty=cheapest[2], min_item=cheapest[1])
        else:
            out[key] = None
    return out


def bench_of(bm, item):
    if item in FREE: return 0.0
    if item in SHIP_FRAG or item == "55015": b = bm.get("SHIP_FRAG")
    else: b = bm.get(item)
    return b["usd"] if b else None


def value(bm, d):
    v = 0.0; miss = []
    for k, n in d.items():
        u = bench_of(bm, k)
        if u is None: miss.append(k); continue
        v += u * n
    return v, miss


# —— 方案 ——
SHIP_WOOD = [300, 800, 1700]          # 多送高级木板，按档递增（原 210/510/1000）
SHIP_FRAG_OPTS = {"S1 不加生命周期碎片": [0, 0, 0], "S2 + 航海屏障碎片 10/25/50": [10, 25, 50], "S3 + 航海屏障碎片 18/45/90": [18, 45, 90]}
HERO_OPTS = {"A 2/5/10": [2, 5, 10], "B 5/12/25": [5, 12, 25], "C 20/50/100": [20, 50, 100]}


def ship_pack(i, frag):
    d = {"55015": [24, 60, 120][i], "55100": SHIP_WOOD[i], "1002": V.OLD["船只"][i]["1002"], "2022": V.OLD["船只"][i]["2022"]}
    if frag: d["55004"] = frag
    return d


def fmt(x, n=2):
    return "—" if x is None else (f"{x:,.0f}" if abs(x) >= 1000 else f"{x:,.{n}f}")


def main():
    packs = load_packs(); bm = benchmarks(packs)
    # ① 基准表
    brow = ""
    for key, nm in RES:
        b = bm[key]
        if not b:
            brow += f"<tr><td>{nm}</td><td colspan=6>没有近 30 天有订单的纯包</td></tr>"; continue
        x = b["pack"]
        others = "；".join(f"{t[0]['id']} ${t[0]['price']} {NAMES.get(t[1], t[1])}×{t[2]:,} {t[0]['orders']}单" for t in b["top"][1:])
        brow += (f"<tr><td>{nm}</td><td>{x['id']}</td><td class=l>{html.escape(x['note'][:30])}</td><td>${x['price']}</td><td>{NAMES.get(b['item'], b['item'])}×{b['qty']:,}</td>"
                 f"<td><b>${b['usd']:.4f}</b><br><small>{1 / b['usd']:,.2f} 个/$</small></td><td>{x['orders']:,}单 / {x['buyers']:,}人</td><td class=l><small>{others}</small></td></tr>")
    # ② 九个包（v7 方案）
    plans = {"海妖": [V.NEW["海妖"][i] for i in range(3)],
             "英雄": [V.NEW["英雄"][i] for i in range(3)],     # 技能书暂按 A 2/5/10，见选项表
             "船只": [ship_pack(i, 0) for i in range(3)]}       # 船只按用户定：55015 24/60/120 + 木板递增；碎片见选项表
    def pack_rows(th, lst, label):
        h = ""
        for i, d in enumerate(lst):
            p = PRICES[i]; v, miss = value(bm, d); vo, _ = value(bm, V.OLD[th][i])
            cells = "<br>".join(f"{NAMES.get(k, k)}×{n:,} × ${bench_of(bm, k) or 0:.4f} = ${(bench_of(bm, k) or 0) * n:,.2f}" for k, n in d.items() if k not in FREE)
            h += (f"<tr><td>{th}</td><td>${p}</td><td class=l><small>{cells}</small><br><small style='color:#999'>钻石×{d.get('1002', 0):,}、VIP×{d.get('2022', 0)}（不计）</small></td>"
                  f"<td>${vo:,.2f}<br><small>ROI {vo / p:.2f}</small></td><td><b>${v:,.2f}</b></td><td><b>{v / p:.2f}</b></td><td><b>{(v / p - 1) * 100:+.0f}%</b></td>"
                  f"<td><small>{'缺基准：' + '、'.join(miss) if miss else ''}</small></td></tr>")
        return h
    t9 = "".join(pack_rows(th, lst, "") for th, lst in plans.items())
    # ③ 技能书多少钱一本
    def book_line(name, price, books, d, buycount, note):
        v, miss = value(bm, d); bv = (bench_of(bm, "19003") or 0) * books
        split = price * (bv / v) / books if v else None
        others = "、".join(f"{NAMES.get(k, k)}×{n:,}" for k, n in d.items() if k != "19003")
        return (f"<tr><td class=l>{html.escape(name)}</td><td>${price}</td><td>{books}</td><td><b>${price / books:.2f}</b></td><td><b>{('$' + format(split, '.2f')) if split else '—'}</b>"
                f"{('<br><small>未计：' + '、'.join(NAMES.get(m, m) for m in miss) + '（无纯包基准）→ 实际更低</small>') if miss else ''}</td>"
                f"<td class=l><small>{html.escape(others) or '无'}</small></td><td>{buycount}</td><td class=l><small>{note}</small></td></tr>")
    bt = ""
    for i in range(3):
        d = V.NEW["英雄"][i]
        bt += book_line(f"3735 英雄期 ${PRICES[i]}（现方案 A）", PRICES[i], d["19003"], d, "1（本期限购）", "节日特惠")
    x = packs.get("2009001")
    if x: bt += book_line("2009001 海妖-提亚马特破冰阶梯礼包", x["price"], x["items"].get("19003", 0), x["items"], x["buycount"], f"混装破冰包，技能书是添头；近30天 {x['orders']} 单。<b>不作基准</b>")
    x = packs.get("10139")
    if x: bt += book_line("10139 传奇技能书-常规礼包", x["price"], x["items"].get("19003", 0), x["items"], (x["buycount"] if x["buycount"] not in ("", "0") else "不限"), f"纯技能书包；近30天 {x['orders']} 单")
    # ④ 技能书选项
    def opt_rows(th, opts, build):
        h = ""
        for name, ns in opts.items():
            cells = ""
            for i, n in enumerate(ns):
                d = build(i, n); p = PRICES[i]; v, _ = value(bm, d)
                extra = ""
                if th == "英雄":
                    extra = f"<br><small>名义 ${p / n:.2f}/本</small>"
                cells += f"<td><b>{v / p:.2f}</b><br><small>额外 {(v / p - 1) * 100:+.0f}%</small>{extra}</td>"
            h += f"<tr><td class=l>{html.escape(name)}</td>{cells}</tr>"
        return h
    hero_opt = opt_rows("英雄", HERO_OPTS, lambda i, n: dict(V.NEW["英雄"][i], **{"19003": n}))
    ship_opt = opt_rows("船只", SHIP_FRAG_OPTS, lambda i, n: ship_pack(i, n))
    b19 = bm.get("19003"); bsf = bm.get("SHIP_FRAG")
    ship_note = (f"同舟共济 55015 没有付费纯包（只在万圣弹弹乐高级兑换商店用 30 张高级兑换券 1218 换 1 个，Shop 1722014），按同族「{NAMES.get(bsf['item'], bsf['item'])}」高频纯包 {bsf['pack']['id']}（${bsf['pack']['price']}={bsf['qty']} 个）的 ${bsf['usd']:.2f}/个 计。") if bsf else ""
    # 结论
    def roi_of(d, p): v, _ = value(bm, d); return v / p
    r9 = {th: [roi_of(d, PRICES[i]) for i, d in enumerate(lst)] for th, lst in plans.items()}
    concl = "；".join(f"{th} {min(v):.2f}~{max(v):.2f}" for th, v in r9.items())
    page = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>3735 高频纯包对比</title><style>
:root{{--bg:#fbfaf7;--fg:#222;--mut:#666;--line:#ddd}}
body{{margin:0;background:var(--bg);color:var(--fg);font:14px/1.6 "Microsoft YaHei",sans-serif}} main{{max-width:1200px;margin:0 auto;padding:22px 16px}}
h1{{font-size:22px;margin:0 0 6px}} h2{{font-size:17px;margin:22px 0 8px}} .sub{{color:var(--mut)}}
.wrap{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;min-width:760px;background:#fff}} th,td{{border:1px solid var(--line);padding:5px 8px;text-align:right;vertical-align:top}}
th{{background:#f1eee6;text-align:center}} td.l{{text-align:left;min-width:200px}} td:first-child{{text-align:left}} small{{color:var(--mut)}}
.box{{background:#fff;border:1px solid var(--line);border-radius:8px;padding:10px 14px;margin:10px 0}}
</style></head><body><main>
<h1>3735 黑五特惠 · 礼包内容对比（v7：只算养成资源，对标玩家高频买的纯礼包）</h1>
<div class=box><b>口径</b>：钻石和 VIP 点数<b>不计价值</b>。每种养成资源的价格 = 玩家近 30 天买得最多的「纯礼包」（除钻石/VIP 外只有这一种资源）的 售价 ÷ 数量。
包价值 = Σ 数量 × 该价格；<b>ROI = 包价值 ÷ 售价</b>；额外% = ROI − 1。订单：Datain v1090.ods_user_order，2026-10-05~11-03，全服，pay_status=1。配置快照 !4997 tip 8918d4fe8ce。<br>
<b>v7 方案 ROI</b>：{concl}（英雄期技能书按 A 2/5/10、船只期不含加卖碎片；其他选项见下）。</div>
<h2>① 多少钱一本技能书（用户问）</h2><div class=wrap><table><tr><th>礼包</th><th>价格</th><th>技能书</th><th>名义 $/本<br><small>价格÷本数</small></th><th>拆分后 $/本<br><small>价格×技能书价值占比÷本数</small></th><th>包里其他内容</th><th>限购</th><th>说明</th></tr>{bt}</table></div>
<p class=sub>「拆分后」只按有纯包基准的资源分价值（钻石/VIP 不计）。2009001 里的提亚马特碎片、渊虹咒缚没有纯包基准没算进去，所以它的拆分后 $/本 实际还要更低。<b>纯技能书的真实价位看 10139：$4.99 = 5 本 = $1/本，什么都不送。</b></p>
<h2>② 英雄期技能书选项（对标 10139 纯包 $1/本）</h2><div class=wrap><table><tr><th>选项</th>{''.join(f'<th>${p}</th>' for p in PRICES)}</tr>{hero_opt}</table></div>
<h2>③ 船只期（用户已定：同舟共济 1.2 个/$ = 24/60/120；高级木板多送 {'/'.join(map(str, SHIP_WOOD))}，原 210/510/1000）</h2>
<div class=wrap><table><tr><th>加卖生命周期碎片</th>{''.join(f'<th>${p}</th>' for p in PRICES)}</tr>{ship_opt}</table></div>
<p class=sub>{ship_note} 航海屏障碎片 55004 是生命周期里卖得最多的船只技能碎片（功能开启包 600002，近30天 203 单）。</p>
<h2>④ 九个包明细（v7 方案；ROI 对比原内容）</h2><div class=wrap><table><tr><th>期</th><th>价位</th><th>养成资源 × 高频纯包单价</th><th>原内容价值</th><th>v7 价值</th><th>v7 ROI</th><th>额外%</th><th></th></tr>{t9}</table></div>
<h2>⑤ 高频纯包基准价</h2><div class=wrap><table><tr><th>资源</th><th>基准包</th><th>名称</th><th>售价</th><th>内容</th><th>$/单位</th><th>近30天</th><th>其他纯包（备查）</th></tr>{brow}</table></div>
<p class=sub><b>注意两项</b>：冒险阅历订单最高的是 $0.99 限购小包 10997（4000 点，$0.00025/点），常规大包 11000~11005 是 5 万点/$（$0.00002/点），按规则取了前者，阅历价值被抬高约 12 倍——英雄期整包里阅历只占 $1~3，影响有限；
高级木板订单最高的是 $2.99 限购包 204901（25 个/$），常规直购 12601~12605 是 10 个/$。驯养经验取的是海妖经验周卡 30009。</p>
<p class=sub>挑法：近 30 天有订单、除钻石/VIP 外只含该资源的现金礼包，按订单数取第一。混装包（如 2009001 破冰阶梯：技能书×5 + 万能信物×2 + 提亚马特碎片×20 + 渊虹咒缚×1 + 钻石 + VIP）不作基准。</p>
</main></body></html>"""
    open(OUT, "w", encoding="utf-8").write(page)
    print(OUT)
    for key, nm in RES:
        b = bm[key]; print(nm, (b["pack"]["id"], b["pack"]["price"], b["item"], b["qty"], round(b["usd"], 4), b["pack"]["orders"]) if b else None)
    print(concl)


if __name__ == "__main__":
    main()
