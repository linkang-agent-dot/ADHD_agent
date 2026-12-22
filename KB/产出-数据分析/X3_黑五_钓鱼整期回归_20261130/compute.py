# -*- coding: utf-8 -*-
"""黑五钓鱼整期(D1-D5)回归：把 sql/*.json 汇成 ground_truth.json（一个数只算一次）。
重跑：先在 sql/ 下 `python q.py <name>` 刷各 SQL（改窗口见 README），再 `python realized_roi_5d.py`，最后本脚本。
"""
import json, collections
from pathlib import Path

H = Path(__file__).resolve().parent
S = H / "sql"
def jl(n): return json.loads((S / f"{n}.json").read_text(encoding="utf-8"))

FAM = {
    "rod":   ("鱼竿链（特权）", ["4903086", "4903087", "4903088", "4903089"]),
    "bp":    ("通行证", ["4903130", "4903131"]),
    "achv":  ("等级成就礼包", ["4903063", "4903064", "4903065", "4903066", "4903067", "4903068", "4903069", "4903070", "4903123", "4903124"]),
    "piggy": ("存钱罐", ["4903120", "4903121", "4903122"]),
    "bait":  ("鱼饵礼包", ["4903077", "4903078", "4903079", "4903080", "4903081", "4903082", "4903083", "4903084"]),
}
SKU = {"4903086": ("×5 竿", 4.99), "4903087": ("×10 竿", 19.99), "4903088": ("跳过动画竿（顶档）", 49.99), "4903089": ("一键全购", 49.99),
       "4903130": ("高级通行证", 9.99), "4903131": ("至尊通行证", 19.99),
       "4903063": ("成就 Lv1", 1.99), "4903064": ("成就 Lv2", 4.99), "4903065": ("成就 Lv3", 9.99), "4903066": ("成就 Lv4", 19.99),
       "4903067": ("成就 Lv5", 29.99), "4903068": ("成就 Lv6", 49.99), "4903069": ("成就 Lv7", 99.99), "4903070": ("成就 Lv8", 99.99),
       "4903123": ("成就 Lv8 刺豚", 99.99), "4903124": ("成就 Lv8 蝠鲼", 99.99),
       "4903120": ("存钱罐 低", 19.99), "4903121": ("存钱罐 中", 49.99), "4903122": ("存钱罐 高", 99.99),
       "4903077": ("鱼饵 $4.99", 4.99), "4903078": ("鱼饵 $9.99", 9.99), "4903079": ("鱼饵 $19.99", 19.99), "4903082": ("鱼饵 $19.99b", 19.99),
       "4903080": ("鱼饵 $49.99", 49.99), "4903083": ("鱼饵 $49.99b", 49.99), "4903081": ("鱼饵 $99.99(限10)", 99.99), "4903084": ("鱼饵 $99.99b", 99.99)}
inv = {i: f for f, (_, l) in FAM.items() for i in l}

gt = {"meta": {"window": "北京 2026-11-25 08:00 → 11-30 08:00（D1–D5，左闭右开）；活动实际到 12-02 07:59:59，D6/D7 未含",
               "servers": 82, "data_cutoff": "ods_user_order max(created_at)=2026-11-30 10:59:59（11-30 跑数）",
               "config": "origin/dev_festival@ace1f73382b（ActvOnline/Pack/Rank/Reward/ActvFishingGame*）"}}

# ---- 逐日 ----
daily = []
for r in jl("kpi_daily"):
    r = dict(r)
    r["payrate"] = r["buyers"] / r["all_payers"]; r["arpu"] = r["rev"] / r["all_payers"]; r["arppu"] = r["rev"] / r["buyers"]
    r["rev_per_dau"] = r["rev"] / r["dau"]; r["share"] = r["rev"] / r["all_rev"]
    daily.append(r)
for i, r in enumerate(daily):
    r["dod"] = None if i == 0 else r["rev"] / daily[i - 1]["rev"] - 1
    r["vs_d1"] = r["rev"] / daily[0]["rev"]
part = {r["d"]: r for r in jl("part_daily")}
for r in daily:
    p = part[r["d"]]; r["fishers"] = p["fishers"]; r["bait_used"] = p["bait_used"]; r["bait_per_fisher"] = p["bait_used"] / p["fishers"]
    r["fisher_rate"] = p["fishers"] / r["dau"]
gt["daily"] = daily

# ---- 整期 + R 级 ----
per = {r["rl"] or "total": r for r in jl("kpi_period")}
t = per["total"]
gt["period"] = dict(rev=t["fish_rev"], buyers=t["buyers"], all_payers=t["payers"], all_rev=t["all_rev"], orders=t["orders"],
                    payrate=t["buyers"] / t["payers"], arpu=t["fish_rev"] / t["payers"], arppu=t["fish_rev"] / t["buyers"],
                    multi_day=t["multi_day"], multi_day_rate=t["multi_day"] / t["buyers"], multi_order=t["multi_order"],
                    max=t["max_fish"], median=t["med"], b100=t["b100"], rev100=t["rev100"], rev100_share=t["rev100"] / t["fish_rev"],
                    b300=t["b300"], rev300=t["rev300"], share=t["fish_rev"] / t["all_rev"])
RL = [("chaoR", "超R"), ("daR", "大R"), ("zhongR", "中R"), ("xiaoR", "小R"), ("none", "未分级")]
gt["rtier"] = [dict(code=c, name=n, payers=per[c]["payers"], buyers=per[c]["buyers"], rev=per[c]["fish_rev"],
                    payrate=per[c]["buyers"] / per[c]["payers"], arpu=per[c]["fish_rev"] / per[c]["payers"],
                    arppu=per[c]["fish_rev"] / per[c]["buyers"], rev_share=per[c]["fish_rev"] / t["fish_rev"],
                    multi_day=per[c]["multi_day"], max=per[c]["max_fish"]) for c, n in RL]

# ---- SKU / 族 ----
sk = collections.defaultdict(lambda: {"orders": 0, "rev": 0.0, "byday": [0.0] * 5, "buyers_byday": [0] * 5})
for r in jl("sku_daily"):
    s = sk[r["iap_id"]]; s["orders"] += r["orders"]; s["rev"] += r["rev"]; s["byday"][r["d"] - 1] += r["rev"]; s["buyers_byday"][r["d"] - 1] += r["buyers"]
skus = []
for i, (nm, pr) in SKU.items():
    s = sk.get(i, {"orders": 0, "rev": 0.0, "byday": [0.0] * 5})
    skus.append(dict(iap=i, name=nm, price=pr, fam=inv[i], orders=s["orders"], rev=round(s["rev"], 2), byday=[round(x, 2) for x in s["byday"]]))
gt["sku"] = skus
fams = []
for f, (nm, ids) in FAM.items():
    by = [round(sum(sk[i]["byday"][d] for i in ids if i in sk), 2) for d in range(5)]
    rev = round(sum(by), 2)
    fams.append(dict(code=f, name=nm, rev=rev, share=rev / t["fish_rev"], byday=by, d5_vs_d1=by[4] / by[0] if by[0] else None,
                     zero_skus=[i for i in ids if i not in sk]))
sb = {(r["lvl"], r["k"]): r["buyers"] for r in jl("sku_buyers")}
for f in fams:
    f["buyers"] = sb[("fam", f["code"])]; f["payrate"] = f["buyers"] / t["payers"]; f["arppu"] = f["rev"] / f["buyers"]
for s_ in skus:
    s_["buyers"] = sb.get(("sku", s_["iap"]), 0); s_["payrate"] = s_["buyers"] / t["payers"]; s_["arpu"] = s_["rev"] / t["payers"]
gt["family"] = fams

# ---- 等级 / 集饵 ----
lv = jl("level_dist")
SEG = {"0free": "未付费", "1lt20": "<$20", "2lt100": "$20–99", "3ge100": "≥$100"}
grid = collections.defaultdict(dict)
for r in lv: grid[r["seg"]][r["lv"]] = r
gt["level"] = dict(thresholds={1: 0, 2: 20, 3: 70, 4: 170, 5: 320, 6: 520, 7: 820, 8: 1320},
                   rows=[dict(seg=SEG[r["seg"]], seg_code=r["seg"], lv=r["lv"], users=r["users"], avg_used=r["avg_used"], med_bal=r["med_bal"],
                              bal_lt10=r["bal_lt10"], stopped=r["stopped_before_d5"], avg_fdays=r["avg_fdays"], fish=r["fish"]) for r in lv])
fishers = sum(r["users"] for r in lv)
free = [r for r in lv if r["seg"] == "0free"]
reach = {k: sum(r["users"] for r in lv if r["lv"] >= k) for k in range(1, 9)}
gt["level"].update(fishers=fishers, free_fishers=sum(r["users"] for r in free), free_lv3=grid["0free"][3]["users"],
                   free_lv3_bal_lt10=grid["0free"][3]["bal_lt10"], free_max_lv=max(r["lv"] for r in free), reach=reach)
# 成就礼包按「到达该等级的人」算转化
ach = {1: ["4903063"], 2: ["4903064"], 3: ["4903065"], 4: ["4903066"], 5: ["4903067"], 6: ["4903068"], 7: ["4903069"], 8: ["4903070", "4903123", "4903124"]}
gt["achv_conv"] = [dict(lv=k, reach=reach[k], orders=[sk[i]["orders"] if i in sk else 0 for i in ids], ids=ids,
                        conv=max((sk[i]["orders"] if i in sk else 0) for i in ids) / reach[k]) for k, ids in ach.items()]

# ---- 入饵来源 ----
src = {r["cfg"]: r for r in jl("bait_src_cfg")}
flow = jl("bait_flow")
fg_in = sum(r["qty"] for r in flow if r["reason_id"] == "FishingGame" and r["change_type"] == "1")
gift = sum(r["qty"] for r in flow if r["reason_id"] == "buy_gift")
used = sum(r["qty"] for r in flow if r["reason_id"] == "FishingGame" and r["change_type"] == "2")
gt["bait_sources"] = dict(used=used, bp=src["10072107"]["qty"], puzzle=src["10072111"]["qty"], daily_supply=src["10072109"]["qty"],
                          fishinggame_in=fg_in, buy_gift_rod=gift,
                          note="FishingGame 增加含钓鱼首获返饵与部分礼包发货（首日核过同 reason 混记），未逐笔拆")

# ---- 榜 ----
rd = jl("rank_daily")
days = []
for d in range(1, 6):
    rr = [r for r in rd if r["d"] == d]
    days.append(dict(d=d, n_ge1200=rr[0]["n_ge1200"], s1=rr[0]["score"], s10=rr[9]["score"], s20=rr[19]["score"],
                     top10_fish=round(sum(r["fish5d"] for r in rr[:10]), 2), top10_med_fish=sorted(r["fish5d"] for r in rr[:10])[5]))
t10 = collections.Counter((r["server_id"], r["user_id"]) for r in rd if r["rn"] <= 10)
# 指纹核对：重建名次 1/2/3 的人是否领过对应数量（514/429/343）
fp_ok = fp_n = 0
want = {1: "514", 2: "429", 3: "343"}
for r in rd:
    if r["rn"] in want and r["d"] <= 4:
        fp_n += 1; fp_ok += int(bool(r["claims"]) and want[r["rn"]] in r["claims"].split(","))
gt["rank_daily"] = dict(days=days, unique_top10=len(t10), top10_slots=sum(t10.values()), max_repeat=max(t10.values()),
                        fingerprint_check=dict(checked=fp_n, matched=fp_ok, note="D1–D4 第1–3名，重建积分名次 vs Mail 1000501 加速数量指纹（514/429/343）；D5 截至跑数时多数未领"))
ov = {r["b"]: r for r in jl("rank_overall")}
gt["rank_overall"] = dict(buckets=[dict(b=b, users=ov[b]["users"], min_score=ov[b]["min_score"], max_score=ov[b]["max_score"], fish=ov[b]["fish"],
                                        zero_pay=ov[b]["zero_pay"], ge10000=ov[b]["ge10000"]) for b in ["01-03", "04-20", "21-50", "51-100", "101-200", "201+"]],
                          ge10000=sum(ov[b]["ge10000"] for b in ov), top20_cut=ov["04-20"]["min_score"],
                          top20_fish=round(ov["01-03"]["fish"] + ov["04-20"]["fish"], 2))

# ---- ROI ----
roi = jl("realized_roi_5d")
gt["roi"] = dict(d5=roi, d1=dict(all_core=4.52, all_spend=8624.10, top20_core=2.02, top20_core_note="首日日榜积分前 20（同窗玩法ROI对照 口径）"))

# ---- 同窗对照 ----
cmpd = collections.defaultdict(dict); cmpp = {}
for r in jl("cmp_5d"):
    if r["lvl"] == "day": cmpd[r["play"]][r["d"]] = r
    else: cmpp[r["play"]] = r
NAMES = {"fish": "钓鱼大师 3749", "box": "黑五福箱", "dig": "深渊探宝（挖孔）", "voyage": "航海之路 P3"}
WIN = {"fish": "11-25起", "voyage": "11-25起", "box": "11-13起", "dig": "11-23起"}
gt["compare"] = [dict(play=p, name=NAMES[p], win=WIN[p], rev=cmpp[p]["rev"], buyers=cmpp[p]["buyers"], payers=cmpp[p]["payers"],
                      payrate=cmpp[p]["buyers"] / cmpp[p]["payers"], arpu=cmpp[p]["rev"] / cmpp[p]["payers"], arppu=cmpp[p]["rev"] / cmpp[p]["buyers"],
                      multi_day_rate=cmpp[p]["multi_day"] / cmpp[p]["buyers"], b100=cmpp[p]["b100"],
                      byday=[cmpd[p][d]["rev"] for d in range(1, 6)], d5_vs_d1=cmpd[p][5]["rev"] / cmpd[p][1]["rev"]) for p in ["fish", "box", "voyage", "dig"]]

# ---- 前期版外推复核（前期付费空档_取数_20261127 的 D1/D2 外推法 vs 实际）----
d1, d2 = daily[0]["rev"], daily[1]["rev"]; r = d2 / d1
low5 = d1 + d2 + sum(d2 * r ** k for k in range(1, 4)); up5 = d1 + d2 * 4
act5 = t["fish_rev"]
dec = (daily[4]["rev"] / daily[2]["rev"]) ** 0.5
proj7 = act5 + daily[4]["rev"] * dec + daily[4]["rev"] * dec ** 2
low7 = d1 + d2 + sum(d2 * r ** k for k in range(1, 6)); up7 = d1 + d2 * 6
gt["extrapolation"] = dict(ratio=r, low5=low5, up5=up5, act5=act5, dec_d3_d5=dec, proj7=proj7, low7=low7, up7=up7,
                           proj7_per_server=proj7 / 82, note="proj7 = D1–D5 实际 + D6/D7 按 D3→D5 日均衰减外推（未验证）")

(H / "ground_truth.json").write_text(json.dumps(gt, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
print("ok", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in gt["period"].items()})
print(gt["extrapolation"]); print(gt["rank_daily"]["fingerprint_check"], gt["rank_overall"]["ge10000"])
print([(a["lv"], a["reach"], a["orders"], round(a["conv"], 3)) for a in gt["achv_conv"]])
