# -*- coding: utf-8 -*-
"""圣诞小额随机转盘 数值草案计算（只算不改配置）。
口径：1 USD = 500 钻；道具单价 = KB/方法论/tools/x3_pack_rate_compare.py UNIT 表（锚）+ 本案补锚（见 README §1）。
用法：python calc_wheel.py  → 写 result.json 并打印摘要。
"""
import json, os, math

# 11-25 用户：「要不把1.99砍掉吧，感觉你没法平衡ROI」→ 全部页签砍 $1.99，每页 5 档（leader 定口径：各页签界面一致）
PRICES = [4.99, 9.99, 14.99, 19.99, 24.99]
PRICES_V6 = [1.99, 4.99, 9.99, 14.99, 19.99, 24.99]   # 11-24/11-25 早上的 6 档版，只做对照
DIA = {1.99: 1000, 4.99: 2500, 9.99: 5000, 14.99: 7500, 19.99: 10000, 24.99: 12500}   # X3 货架惯例 500钻/$
VIP = {1.99: 10, 4.99: 25, 9.99: 50, 14.99: 75, 19.99: 100, 24.99: 125}               # 100VIP点数×(5/$)，单价 200 钻
VIP_UNIT = 200

# 页签：id, 名, 单价(钻), 货架中位 个/$, 参考货架包(名, 价, ROI 同口径), 倍率族
TABS = [
    dict(key="hero", tab="英雄", item=52003, name="万能传奇信物", unit=1000, shelf=0.53,
         ref=("酒馆特供-每月·传奇信物 $19.99（11个+阅历1.4万+1万钻+VIP×100）", 19.99, 4.12), fam="std",
         dia_override={1.99: 0},   # [11-25 砍 $1.99 后只在 6 档对照版生效] 基数取整到 1 已让主材料 2.4 倍货架，拿掉 1000 钻把该档 ROI 拉回 4.5（复查 block：多档 ROI 线性）
         p2_base=[1, 2, 4, 6, 8, 10]),
    dict(key="ship", tab="船只改造", item=55101, name="神秘金属", unit=125, shelf=2.6,
         ref=("酒馆特供-每周·船只养成 $19.99（52个+木板210+1万钻+VIP×100）", 19.99, 4.70), fam="std",
         p2_base=[5, 12, 24, 36, 48, 60]),
    # 11-25 用户：「海妖可以换成海妖的抽奖道具，注意看ROI对比即可」→ 1143 渊海秘币（海妖转盘 ActvMechaWheel 6002.Consume，常驻周循环、无 ItemRecycle）
    # 单价 1000 = Item 表 idx35 参考价；货架=海妖转盘-道具获取 2014001~5 恒 0.5 个/$（按此价 ROI 4.0~4.2），黑五 3735 甜档 0.6 个/$
    dict(key="siren", tab="海妖", item=1143, name="渊海秘币（海妖转盘抽奖币，替换 220005）", unit=1000, shelf=0.5,
         ref=("海妖转盘-道具获取 $9.99（5个+5000钻+VIP×50）", 9.99, 4.00), fam="std",
         dia_override={1.99: 0},   # [只在 6 档对照版生效] 同英雄：基数取整到 1 使主材料 2.5 倍货架，拿掉 1000 钻拉回 ROI 区间
         shelf_max=(60, "3735黑五海妖期-自由切档 $99.99（甜档 0.6/$）"), shelf_max_regular=(50, "海妖转盘-道具获取 $99.99（2014005）"),
         p2_base=[3, 7, 14, 21, 28, 35]),
    dict(key="soldier", tab="士兵装备", item=1127, name="金海银元", unit=100, shelf=7.5,
         ref=("酒馆特供-每月·金海补给 $9.99（72个+凭证5+5000钻+VIP×50）", 9.99, 4.44), fam="std",
         p2_base=[2, 5, 10, 15, 20, 25]),
    dict(key="equip", tab="英雄装备", item=165905, name="英雄装备材料袋", unit=170, shelf=2.5,
         ref=("酒馆特供-每月·英雄装备 $19.99（50袋+宝箱+1万钻+VIP×100）", 19.99, 3.85), fam="equip",
         p2_base=[8, 18, 36, 54, 72, 90]),
]

# 对照列：海妖页签上一版（11-24）用 1142 驯养经验，只做 ROI 对比，不进 R 级/大R 合计
CMP_TABS = [
    dict(key="siren_1142", tab="海妖（对照：1142）", item=1142, name="驯养经验（11-24 版）", unit=0.03, shelf=24000,
         ref=("酒馆特供-每日·海妖驯养 $4.99（12.6万+2500钻+VIP×25）", 4.99, 4.52), fam="std",
         p2_base=[3, 7, 14, 21, 28, 35]),
]

# 海妖页签压顶档选项：顶档单次不超过现役最大单包 60 个（$24.99 基数 6 → 到手 6×(1+m) ≤ 60 ⇒ m ≤ 9）
SIREN_CAP = ([1, 2, 3, 5, 9], [76, 12, 7, 4, 1])

FAMS = {
    "A_P2": {"std": ([1, 5, 10, 50, 100], [95, 2.99, 1.5, 0.5, 0.01]),
             "equip": ([1, 2, 3, 4, 5], [20, 40, 30, 7, 3])},
    "B_X3": {"std": ([1, 2, 5, 10, 30], [85, 9, 4, 1.7, 0.3]),
             "equip": ([1, 2, 3, 4, 5], [20, 40, 30, 7, 3])},
}


def ev(mults, probs):
    return sum(m * p / 100 for m, p in zip(mults, probs))


def nice(x, item):
    if item == 1142:
        return int(round(x / 6000.0)) * 6000 or 6000
    return max(1, int(round(x)))


def base_for(t, price, e_rand):
    # 定基数：期望主材料 = 货架中位 × 价 × 1.25（节日溢价，对齐 X3 节日包 ROI≈货架×1.2~1.3）
    target = t["shelf"] * price * 1.25
    return nice(target / (1 + e_rand), t["item"])


def calc_tab(t, mults, probs, base_e_rand=None, prices=None):
    """base_e_rand：定基数用的随机期望（压顶档选项沿用原方案基数，只换倍率）。"""
    e_rand = ev(mults, probs)
    rows = []
    for p in (prices or PRICES):
        B = base_for(t, p, e_rand if base_e_rand is None else base_e_rand)
        e_main = B * (1 + e_rand)
        worst = B * (1 + mults[0])
        top = B * (1 + mults[-1])
        second = B * (1 + mults[-2])
        dia = t.get("dia_override", {}).get(p, DIA[p])
        fixed_val = dia + VIP[p] * VIP_UNIT
        roi_exp = (fixed_val + e_main * t["unit"]) / (p * 500)
        roi_worst = (fixed_val + worst * t["unit"]) / (p * 500)
        rows.append(dict(price=p, base=B, e_main=round(e_main, 2),
                         per_usd=round(e_main / p, 4), x_shelf=round(e_main / p / t["shelf"], 2),
                         worst=worst, second=second, top=top,
                         top_usd=round(top * t["unit"] / 500, 1), second_usd=round(second * t["unit"] / 500, 1),
                         roi_exp=round(roi_exp, 2), roi_worst=round(roi_worst, 2),
                         roi_main_only=round(e_main * t["unit"] / (p * 500), 2),
                         dia=dia, vip=VIP[p]))
    return dict(t, mults=mults, probs=probs, e_rand=round(e_rand, 4), rows=rows)


def scheme(fam, prices):
    tabs = [calc_tab(t, *fam[t["fam"]], prices=prices) for t in TABS]
    n = len(prices)
    total_price = round(sum(prices) * len(TABS), 2)
    # 按 R 级敞口：小R=英雄页签前3档；中R=买满英雄页签；大R=5 个页签全买满
    p_top2_std = (fam["std"][1][-1] + fam["std"][1][-2]) / 100
    p_top_std = fam["std"][1][-1] / 100
    n_std_tabs = sum(1 for t in TABS if t["fam"] == "std")
    rlev = []
    for name, idx, tabs_use, n_std in [
            ("小R：1 个页签买前 3 档", [0, 1, 2], tabs[:1], 3),
            ("中R：买满 1 个页签（%d 档）" % n, list(range(n)), tabs[:1], n),
            ("大R：5 个页签全买满（%d 档）" % (n * len(TABS)), list(range(n)), tabs, n * n_std_tabs)]:
        spend = sum(prices[i] for i in idx) * len(tabs_use)
        e_val = sum(sum((r["dia"] + r["vip"] * VIP_UNIT + r["e_main"] * t["unit"]) for r in [t["rows"][i] for i in idx]) for t in tabs_use)
        m_val = sum(sum((r["dia"] + r["vip"] * VIP_UNIT + r["top"] * t["unit"]) for r in [t["rows"][i] for i in idx]) for t in tabs_use)
        rlev.append(dict(level=name, spend=round(spend, 2), exp_usd=round(e_val / 500), max_usd=round(m_val / 500),
                         p_any_top2=round(1 - (1 - p_top2_std) ** n_std, 4),
                         p_any_top=round(1 - (1 - p_top_std) ** n_std, 5)))
    exp_total = sum(sum(r["dia"] + r["vip"] * VIP_UNIT + r["e_main"] * t["unit"] for r in t["rows"]) for t in tabs)
    max_total = sum(sum(r["dia"] + r["vip"] * VIP_UNIT + r["top"] * t["unit"] for r in t["rows"]) for t in tabs)
    all_roi = [r["roi_exp"] for t in tabs for r in t["rows"]]
    return dict(tabs=tabs, rlevels=rlev, n_tiers=n, total_price=total_price,
                whale_exp_usd=round(exp_total / 500), whale_exp_roi=round(exp_total / (total_price * 500), 2),
                whale_max_roi=round(max_total / (total_price * 500), 2), whale_max_usd=round(max_total / 500),
                roi_exp_range=[min(all_roi), max(all_roi)])


def run():
    out = {"prices": PRICES, "schemes": {}}
    # 海妖页签对照：1143 方案 B / 1143 压顶档 / 1142 方案 B
    siren = [t for t in TABS if t["key"] == "siren"][0]
    b_std = FAMS["B_X3"]["std"]
    out["siren_compare"] = dict(
        item_1143_B=calc_tab(siren, *b_std),
        item_1143_cap=calc_tab(siren, *SIREN_CAP, base_e_rand=ev(*b_std)),
        item_1142_B=calc_tab(CMP_TABS[0], *b_std),
        shelf=dict(median_per_usd=0.5, median_ref="海妖转盘-道具获取 2014001~2014005（$4.99 0.60/$，$9.99~$99.99 0.50/$）",
                   median_ref_roi=round((5 * 1000 + 5000 + 50 * VIP_UNIT) / (9.99 * 500), 2),
                   max_pack=60, max_pack_ref="3735003 黑五海妖期-自由切档 $99.99：渊海秘币×60+驯养经验×280万+5万钻+VIP×500",
                   max_pack_roi=round((60 * 1000 + 2800000 * 0.03 + 50000 + 500 * VIP_UNIT) / (99.99 * 500), 2),
                   max_regular=50, max_regular_ref="2014005 海妖转盘-道具获取 $99.99：渊海秘币×50+5万钻+VIP×500",
                   max_regular_roi=round((50 * 1000 + 50000 + 500 * VIP_UNIT) / (99.99 * 500), 2)),
    )
    for sk, fam in FAMS.items():
        out["schemes"][sk] = scheme(fam, PRICES)
    # 6 档版对照（含 $1.99；海妖 1143，英雄/海妖 $1.99 不附赠钻石）
    out["v6_compare"] = {sk: {k: v for k, v in scheme(fam, PRICES_V6).items() if k != "tabs"} for sk, fam in FAMS.items()}
    return out


if __name__ == "__main__":
    res = run()
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(res, open(os.path.join(here, "result.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for sk, s in res["schemes"].items():
        print("=====", sk, s["n_tiers"], "档 全买满$", s["total_price"], "期望$", s["whale_exp_usd"], "期望ROI", s["whale_exp_roi"], "理论最大ROI", s["whale_max_roi"], "最大$", s["whale_max_usd"], "期望ROI区间", s["roi_exp_range"])
        for t in s["tabs"]:
            print("--", t["tab"], t["item"], "E随机", t["e_rand"])
            for r in t["rows"]:
                print("  $%-6s B=%-7s E=%-9s %.3f/$ x%.2f 货架 | 最差 %s 次大 %s($%s) 最大 %s($%s) | ROI 期望 %.2f 最差 %.2f 主材 %.2f" % (
                    r["price"], r["base"], r["e_main"], r["per_usd"], r["x_shelf"], r["worst"], r["second"], r["second_usd"], r["top"], r["top_usd"], r["roi_exp"], r["roi_worst"], r["roi_main_only"]))
        for r in s["rlevels"]:
            print("  ", r)
    for sk, s in res["v6_compare"].items():
        print("===== 6档对照", sk, s)
    print("===== 海妖页签对照")
    for k, t in res["siren_compare"].items():
        if k == "shelf":
            print("  货架", t)
            continue
        print("--", k, t["item"], "倍率", t["mults"], t["probs"], "E随机", t["e_rand"])
        for r in t["rows"]:
            print("  $%-6s B=%-7s E=%-9s %.3f/$ x%.2f 货架 | 最差 %s 最大 %s($%s) | ROI 期望 %.2f 最差 %.2f" % (
                r["price"], r["base"], r["e_main"], r["per_usd"], r["x_shelf"], r["worst"], r["top"], r["top_usd"], r["roi_exp"], r["roi_worst"]))
