# -*- coding: utf-8 -*-
"""3735 黑五特惠 v5 礼包内容 ROI 对比（2026-11-04，leader linkang-c3 派单，不改 !4997）。
口径（照 reference_x3_roi_valuation / ROI表.md，别另编）：
  - 成交口径 1 USD = 500 钻；ROI = 固定奖励折钻 ÷ (售价×500)；VIP(2022) 按工具历史锚 200 钻/份，另列不含 VIP 的敏感性。
  - 单价锚：钻石1；52003=1000（派单成交口径）；1142=0.03；1008=0.01；1015=0.01；55100=50（纯直购10个/$）；
    1143=1000（海妖转盘道具包：钻石+VIP 已凑满 3x，秘币按 0.5 个/$ 卖 ⇒ $2/个，与 Item 参考价 1000 一致）；
    19003=500（纯包 10139 $4.99→5 本 =1 本/$）；Item 参考价 1000 作为高位敏感性。
    55015 同舟共济碎片：无任何付费包、无发放来源 ⇒ 三档敏感性 低250(=触发包 2个/$) / 中500(=技能商店 1个/$，55022/55000 常规档) / 高1000(=$2/个，同秘币这类节日稀缺物)。
  - 「额外%（原价值口径A）」：现行 Tag 1670/1600/1640% 是从周特惠继承的面值文案，配置推不出来；
    这里按「原 Tag 对应原内容」等比换算：新额外% = (1+原Tag)×(新内容折钻 ÷ 原内容折钻) − 1。原内容不变时=原 Tag。
  - 往期对比（用户口径 feedback_festival_vs_normal_pack_compare）：同价位 $19.99/49.99/99.99、IsOn=1、现金价、
    名称含 万圣/周年/黑五 的节日包 + 周特惠 2810xxx；剔除通行证/BP/皮肤本体/英雄本体（无钻锚外显）。每道具算「个每美元」取中位数，
    本包 ÷ 中位 = 倍数；本包有而基准没有的=独占物单列。
用法: python -X utf8 roi_compare_v5.py  → ../ROI对比_v5_20261104.html
"""
import csv, io, os, re, statistics, html, json, collections

WT = r"C:\x3p-wt-bf-special-cfg-20261104\gdconfig\tsv"  # !4997 tip 8918d4fe8ce（含 df11@4a4524a）
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ROI对比_v5_20261104.html")
GPU = 500
import sys as _sys
_sys.path.insert(0, "C:/ADHD_agent/KB/方法论/tools")
import x3_pack_rate_compare as _prc  # 共用单价锚（141 项，§九 纯直购反推）；本案补锚覆盖在上面
UNIT = {k: v for k, v in _prc.UNIT.items() if v}
UNIT.update({"1002": 1, "2022": 200, "52003": 1000, "1142": 0.03, "1008": 0.01, "1015": 0.01, "55100": 50,
             "1143": 1000, "19003": 500, "55015": 500})
SENS_55015 = {"低 250": 250, "中 500": 500, "高 1000": 1000}
SENS_19003 = {"纯包 500": 500, "参考价 1000": 1000}
NAMES = {"1002": "钻石", "2022": "100 VIP点数", "52003": "万能传奇信物", "1142": "驯养经验", "1008": "冒险阅历", "1015": "硬木板",
         "55100": "高级木板", "1143": "渊海秘币", "19003": "传奇技能书", "55015": "同舟共济碎片", "55014": "集结号碎片"}
PRICES = [19.99, 49.99, 99.99]
OLD = {  # 现配置（!4997 tip）
    "海妖": [{"1142": 560000, "1002": 10000, "2022": 100}, {"1142": 1400000, "1002": 25000, "2022": 250}, {"1142": 2800000, "1002": 50000, "2022": 500}],
    "英雄": [{"52003": 9, "1008": 12000, "1002": 10000, "2022": 100}, {"52003": 23, "1008": 30000, "1002": 25000, "2022": 250}, {"52003": 47, "1008": 60000, "1002": 50000, "2022": 500}],
    "船只": [{"1015": 20600, "55100": 210, "1002": 10000, "2022": 100}, {"1015": 51400, "55100": 510, "1002": 25000, "2022": 250}, {"1015": 103000, "55100": 1000, "1002": 50000, "2022": 500}],
}
TAG = {"海妖": 16.70, "英雄": 16.00, "船只": 16.40}
# v5 方案（数量=建议，交用户拍板）：海妖+秘币 5/12/25（用户已定）；英雄+技能书 2/5/10，冒险阅历给「保留/去掉」两列；船只=同舟共济 10/25/50+高级木板，去硬木板
NEW = {
    "海妖": [dict(OLD["海妖"][i], **{"1143": n}) for i, n in enumerate([5, 12, 25])],
    "英雄": [dict(OLD["英雄"][i], **{"19003": n}) for i, n in enumerate([2, 5, 10])],
    "船只": [{"55015": n, "55100": OLD["船只"][i]["55100"], "1002": OLD["船只"][i]["1002"], "2022": OLD["船只"][i]["2022"]} for i, n in enumerate([10, 25, 50])],
}
NEW_HERO_NOEXP = [{k: v for k, v in d.items() if k != "1008"} for d in NEW["英雄"]]


def val(d, unit=UNIT, vip=True):
    return sum(unit.get(k, 0) * n for k, n in d.items() if vip or k != "2022")


def roi(d, p, **kw):
    return val(d, **kw) / (p * GPU)


SRC_REV = "8918d4fe8ce"  # !4997 推送 tip；本人稀疏 WT 11-04 被外部移除，改从主仓对象库按提交只读
_CACHE = {}


def load(f):
    if f not in _CACHE:
        if os.path.exists(os.path.join(WT, f)):
            txt = io.open(os.path.join(WT, f), encoding="utf-8", newline="").read()
        else:
            import subprocess
            txt = subprocess.run(["git", "-C", "C:/x3-project", "show", f"{SRC_REV}:gdconfig/tsv/{f}"], capture_output=True, check=True).stdout.decode("utf-8")
        _CACHE[f] = list(csv.reader(io.StringIO(txt, newline=""), delimiter="\t"))
    r = _CACHE[f]; return r[5], r[6:]


def baselines():
    PH, P = load("Pack__Pack.tsv"); pi = {h: i for i, h in enumerate(PH)}
    _, PP = load("Pack__PackPrice.tsv"); price = {r[0]: int(r[1]) / 100 for r in PP if r and r[1].isdigit()}
    RH, R = load("Reward__Reward.tsv"); ri = {h: i for i, h in enumerate(RH)}
    grp = collections.defaultdict(lambda: collections.Counter())
    for r in R:
        if len(r) > ri["MinNum"] and r[ri["MinNum"]].isdigit():
            grp[r[ri["RewardID"]]][r[ri["ItemID"]]] += int(r[ri["MinNum"]])
    out = []
    skip = re.compile(r"通行证|BP|战令|本体|信物·|皮肤|至尊轨|轨解锁|头像框|免费|0\.99")
    for r in P:
        if len(r) <= pi["Content"] or r[pi["IsOn"]] != "1": continue
        p = price.get(r[pi["Price"]])
        if p not in PRICES: continue
        note = r[2]
        if r[0].startswith("37350"): continue
        g = "万圣" if "万圣" in note else "周年" if "周年" in note else "黑五" if "黑五" in note else "周特惠" if r[0].startswith("2810") else None
        if not g or skip.search(note): continue
        items = dict(grp.get(r[pi["Content"]], {}))
        if not items or set(items) <= {"1002", "2022"}: continue
        unknown = [k for k in items if k not in UNIT]
        out.append(dict(id=r[0], note=note, group=g, price=p, items=items, roi=roi(items, p), unknown=unknown))
    return out


def per_dollar(base, item, price=None):
    xs = [b["items"][item] / b["price"] for b in base if item in b["items"] and (price is None or b["price"] == price)]
    return (statistics.median(xs), len(xs)) if xs else (None, 0)


def main():
    base = baselines()
    rows = []
    for th, lst in NEW.items():
        for i, d in enumerate(lst):
            p = PRICES[i]; o = OLD[th][i]
            rows.append(dict(th=th, p=p, old=o, new=d, old_roi=roi(o, p), new_roi=roi(d, p), new_roi_novip=roi(d, p, vip=False),
                             tag_new=(1 + TAG[th]) * val(d) / val(o) - 1))
    # 敏感性
    sens = {"55015": [], "19003": []}
    for i, d in enumerate(NEW["船只"]):
        sens["55015"].append([roi(d, PRICES[i], unit=dict(UNIT, **{"55015": v})) for v in SENS_55015.values()])
    for i, d in enumerate(NEW["英雄"]):
        sens["19003"].append([roi(d, PRICES[i], unit=dict(UNIT, **{"19003": v})) for v in SENS_19003.values()])
    hero_noexp = [roi(d, PRICES[i]) for i, d in enumerate(NEW_HERO_NOEXP)]
    # 往期 ROI 中位（按组×价位；含未锚道具的包另计数，ROI 视为低估）
    roi_tab = {}
    for g in ["黑五", "万圣", "周年", "周特惠"]:
        for p in PRICES:
            xs = [b["roi"] for b in base if b["group"] == g and b["price"] == p and not b["unknown"]]
            nx = len([b for b in base if b["group"] == g and b["price"] == p and b["unknown"]])
            roi_tab[(g, p)] = (statistics.median(xs) if xs else None, len(xs), nx)
    # 每美元中位 vs 本包（共有道具）
    items = ["1002", "2022", "52003", "19003", "1142", "1143", "55100", "1008"]
    pd = {it: per_dollar(base, it) for it in items}
    render(rows, sens, hero_noexp, roi_tab, pd, base)


def fmt(x, n=2):
    return "—" if x is None else f"{x:.{n}f}"


def render(rows, sens, hero_noexp, roi_tab, pd, base):
    def items_s(d):
        return "、".join(f"{NAMES.get(k, k)}×{v:,}" for k, v in d.items())
    t1 = "".join(
        f"<tr><td>{r['th']}</td><td>${r['p']}</td><td class=l>{html.escape(items_s(r['new']))}</td><td>{fmt(r['old_roi'])}</td><td><b>{fmt(r['new_roi'])}</b></td>"
        f"<td>{fmt(r['new_roi_novip'])}</td><td>{(r['new_roi'] / r['old_roi'] - 1) * 100:+.1f}%</td><td>{TAG[r['th']] * 100:.0f}%</td><td><b>{r['tag_new'] * 100:.0f}%</b></td></tr>" for r in rows)
    s55 = "".join(f"<tr><td>${PRICES[i]}</td>" + "".join(f"<td>{fmt(x)}</td>" for x in v) + "</tr>" for i, v in enumerate(sens["55015"]))
    s19 = "".join(f"<tr><td>${PRICES[i]}</td>" + "".join(f"<td>{fmt(x)}</td>" for x in v) + f"<td>{fmt(hero_noexp[i])}</td></tr>" for i, v in enumerate(sens["19003"]))
    rt = "".join(f"<tr><td>{g}</td>" + "".join(f"<td>{fmt(roi_tab[(g, p)][0])}<small>（{roi_tab[(g, p)][1]}包{('+' + str(roi_tab[(g, p)][2]) + '含未锚') if roi_tab[(g, p)][2] else ''}）</small></td>" for p in PRICES) + "</tr>"
                 for g in ["黑五", "万圣", "周年", "周特惠"])
    ours = {th: [r for r in rows if r["th"] == th] for th in NEW}
    rt += "".join(f"<tr class=hl><td>3735 {th}（v5 方案）</td>" + "".join(f"<td><b>{fmt(r['new_roi'])}</b></td>" for r in ours[th]) + "</tr>" for th in NEW)
    pdr = []
    for it, (m, n) in pd.items():
        mine = []
        for r in rows:
            if it in r["new"]:
                mine.append(r["new"][it] / r["p"])
        mm = statistics.median(mine) if mine else None
        pdr.append(f"<tr><td>{NAMES[it]}（{it}）</td><td>{fmt(m, 3) if m is not None and m < 100 else (f'{m:,.0f}' if m else '—')}<small>（{n}包）</small></td>"
                   f"<td>{fmt(mm, 3) if mm is not None and mm < 100 else (f'{mm:,.0f}' if mm else '—')}</td><td>{fmt(mm / m) + '×' if (mm and m) else ('仅本包有（往期节日包无）' if mm else '本包无')}</td></tr>")
    excl = "<li><b>同舟共济碎片 55015</b>：全游戏没有任何付费包和发放来源，是本包独占；按低/中/高估值见敏感性表。</li>" \
           "<li><b>渊海秘币 1143</b>：节日包里只有本包和海妖转盘道具获取包在卖（转盘包 0.5 个/$），本包 5/12/25 = 0.25 个/$，是转盘包的一半。</li>"
    def rng(th):
        rs = ours[th]; return f"{th} {min(r['old_roi'] for r in rs):.2f}→{min(r['new_roi'] for r in rs):.2f}~{max(r['new_roi'] for r in rs):.2f}（{(sum(r['new_roi'] for r in rs) / sum(r['old_roi'] for r in rs) - 1) * 100:+.0f}%）"
    fest = [v[0] for (g, p), v in roi_tab.items() if v[0] is not None and g != "周特惠"]
    concl = "v5 方案 ROI：" + "；".join(rng(th) for th in NEW) + "。" + (f"往期同价节日包（可算出的）ROI 中位在 {min(fest):.2f}~{max(fest):.2f}，" if fest else "") +         f"周特惠同价中位 {roi_tab[('周特惠', 99.99)][0]:.2f}。船只期结果高度依赖同舟共济估值（见②）。"
    page = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>3735 ROI 对比</title><style>
:root{{--bg:#fbfaf7;--fg:#222;--mut:#666;--line:#ddd;--hl:#fff3d6}}
body{{margin:0;background:var(--bg);color:var(--fg);font:14px/1.6 "Microsoft YaHei",sans-serif}} main{{max-width:1180px;margin:0 auto;padding:22px 16px}}
h1{{font-size:22px;margin:0 0 6px}} h2{{font-size:17px;margin:22px 0 8px}} .sub{{color:var(--mut)}}
.wrap{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;min-width:720px;background:#fff}} th,td{{border:1px solid var(--line);padding:5px 8px;text-align:right;white-space:nowrap}}
th{{background:#f1eee6;text-align:center}} td.l{{text-align:left;white-space:normal;min-width:300px}} td:first-child{{text-align:left}} tr.hl td{{background:var(--hl)}} small{{color:var(--mut)}}
.box{{background:#fff;border:1px solid var(--line);border-radius:8px;padding:10px 14px}} li{{margin:4px 0}}
</style></head><body><main>
<h1>3735 黑五特惠 v5 礼包内容 · ROI 对比（数量待定，不改配置）</h1>
<p class="sub">配置快照：!4997 tip 8918d4fe8ce（已含 dev_festival_11@4a4524a）。成交口径 1 USD = 500 钻。数量是建议值，你定了再改配置。</p>
<div class=box><b>一句话结论</b>：{concl}</div>
<h2>① 九个包：v5 方案的 ROI 和「额外 %」</h2><div class=wrap><table>
<tr><th>主题</th><th>价位</th><th>v5 内容（建议数量）</th><th>原 ROI</th><th>v5 ROI</th><th>v5 不含VIP</th><th>变化</th><th>原额外%</th><th>v5 额外%（原价值口径A）</th></tr>{t1}</table></div>
<p class=sub>「额外%（原价值口径A）」= 原标签 ×（新内容折钻 ÷ 原内容折钻）等比换算；1670/1600/1640% 本身是周特惠继承的面值文案，配置推不出来，所以只能等比。船只用 55015 中位估值 500。</p>
<h2>② 估值不确定的两样：敏感性</h2>
<div class=wrap><table><tr><th>船只期（同舟共济 55015）</th>{''.join(f'<th>{k}</th>' for k in SENS_55015)}</tr>{s55}</table></div>
<p class=sub>低 250＝按触发礼包 2 个/$；中 500＝技能商店常规 1 个/$（55022 宝山龟克星、55000 通用碎片都是这个价）；高 1000＝按 $2/个的节日稀缺物（同渊海秘币）。</p>
<div class=wrap><table><tr><th>英雄期（传奇技能书 19003）</th>{''.join(f'<th>{k}</th>' for k in SENS_19003)}<th>纯包 500 + 去掉冒险阅历</th></tr>{s19}</table></div>
<h2>③ 和往期同价节日包比（ROI 中位，成交口径）</h2><div class=wrap><table><tr><th>对比组</th>{''.join(f'<th>${p}</th>' for p in PRICES)}</tr>{rt}</table></div>
<p class=sub>基准：同价位、IsOn=1、现金价、名称含 黑五/万圣/周年 的节日包 + 周特惠 2810xxx；剔除通行证/BP/皮肤或英雄本体（外显无钻锚）。「含未锚」= 包里有没定单价的道具，ROI 会被低估，不计入中位。</p>
<h2>④ 每美元给多少（共有道具，全价位中位）</h2><div class=wrap><table><tr><th>道具</th><th>往期节日包 个/$ 中位</th><th>3735 v5 个/$ 中位</th><th>倍数</th></tr>{''.join(pdr)}</table></div>
<h2>⑤ 本包独占</h2><ul>{excl}</ul>
<h2>需要你定</h2><ol><li>技能书 2/5/10、同舟共济 10/25/50 这组数要不要。注意：往期节日包里传奇技能书给到约 1.8 本/$，本方案 2/5/10 只有 0.1 本/$（往期的约 6%），如果想对齐往期，技能书要加到 30~40 / 90 / 180 本量级，ROI 会相应升高，届时需要扣信物或钻石守住总价值；同舟共济按中位估值 10/25/50 时船只 ROI 已从 4.0 升到约 4.5，低于黑五同价中位 5.5。</li>
<li>英雄期冒险阅历留不留（对 ROI 影响 &lt;0.1）。</li><li>额外% 按上表 A 口径显示的数字。</li></ol>
</main></body></html>"""
    open(OUT, "w", encoding="utf-8").write(page)
    json.dump({"rows": [{k: v for k, v in r.items() if k not in ("old", "new")} | {"new": r["new"]} for r in rows], "roi_tab": {f"{g}|{p}": v for (g, p), v in roi_tab.items()},
               "base_n": len(base)}, open(OUT.replace(".html", ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(OUT)
    for r in rows: print(r["th"], r["p"], round(r["old_roi"], 2), "->", round(r["new_roi"], 2), "tag", round(r["tag_new"] * 100))
    for k, v in roi_tab.items(): print(k, v)


if __name__ == "__main__":
    main()
