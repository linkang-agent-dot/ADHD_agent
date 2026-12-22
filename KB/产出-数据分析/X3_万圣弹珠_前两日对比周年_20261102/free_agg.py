# -*- coding: utf-8 -*-
"""free_raw.json + q2d_raw.json → free_agg.json：玩法道具获得来源占比（全体 + 分R）。"""
import sys, io, json, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__))
fr = json.load(open(os.path.join(H, "free_raw.json"), encoding="utf-8")); raw = json.load(open(os.path.join(H, "q2d_raw.json"), encoding="utf-8"))
M = {"chaoR": "超R", "daR": "大R", "zhongR": "中R", "xiaoR": "小R"}; T = ["超R", "大R", "中R", "小R", "未分级", "合计"]
K = ["free", "signin", "bp_free", "bp_buyer", "box_item", "recharge", "paid_daily", "paid_direct"]
NAME = {"free": "免费（全服基金/免费档/福利关/拜访/酒馆等）", "signin": "节日签到（免费）", "recharge": "累充/每日充值任务（付费带出）", "bp_free": "通行证轨·没买通行证的人（=免费轨）", "bp_buyer": "通行证轨·买了通行证的人（免费+付费轨混）",
        "box_item": "开道具箱（来源混合）", "paid_daily": "每日礼包（付费）", "paid_direct": "连锁/锚点直购（付费）"}
out = {"names": NAME}
for n in ["周年福箱池2", "万圣弹珠", "周年弹珠"]:
    p = raw[n]; rl = p["rlevel"]; bpb = {u["user_id"] for u in p["users"] if float(u["bp"] or 0) > 0}
    agg = {t: dict(users=0, **{k: 0 for k in K}) for t in T}
    for r in fr[n]:
        uid = r["user_id"]; t = M.get(rl.get(uid), "未分级")
        v = {k: int(float(r[k] or 0)) for k in ("free", "signin", "recharge", "bp_track", "box_item", "paid_daily", "paid_direct")}
        row = dict(free=v["free"], signin=v["signin"], recharge=v["recharge"], bp_free=0 if uid in bpb else v["bp_track"], bp_buyer=v["bp_track"] if uid in bpb else 0,
                   box_item=v["box_item"], paid_daily=v["paid_daily"], paid_direct=v["paid_direct"])
        for k2 in (t, "合计"):
            a = agg[k2]; a["users"] += 1
            for k in K: a[k] += row[k]
    res = {}
    for t, a in agg.items():
        tot = sum(a[k] for k in K)
        res[t] = dict(users=a["users"], total=tot, **{k: a[k] for k in K},
                      share={k: round(a[k] / tot, 4) if tot else 0 for k in K},
                      free_floor=round((a["free"] + a["signin"] + a["bp_free"]) / tot, 4) if tot else 0,
                      paid_floor=round((a["recharge"] + a["paid_daily"] + a["paid_direct"]) / tot, 4) if tot else 0,
                      per_user_free=round((a["free"] + a["signin"] + a["bp_free"]) / a["users"], 1) if a["users"] else 0,
                      per_user_paid=round((a["recharge"] + a["paid_daily"] + a["paid_direct"]) / a["users"], 1) if a["users"] else 0)
    res["_active"] = raw and json.load(open(os.path.join(H, "q2d_agg.json"), encoding="utf-8"))[n]["active"]
    res["_consumed"] = sum(int(float(c["c"])) for c in p["cons"])
    out[n] = res
json.dump(out, open(os.path.join(H, "free_agg.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for n in ["周年福箱池2", "万圣弹珠", "周年弹珠"]:
    r = out[n]; t = r["合计"]
    print(f"\n== {n} 获得人数{t['users']} 获得总量{t['total']} 消耗{r['_consumed']} 活跃{r['_active']} 每活跃免费{(t['free']+t['signin']+t['bp_free'])/r['_active']:.1f}")
    for k in K: print(f"  {NAME[k]}\t{t[k]}\t{t['share'][k]:.1%}")
    print(f"  免费下限{t['free_floor']:.1%} 付费下限{t['paid_floor']:.1%}")
    for tt in T[:-1]:
        x = r[tt]; print(f"  {tt}\t人{x['users']}\t免费{x['free_floor']:.1%}\t付费{x['paid_floor']:.1%}\t混合{x['share']['bp_buyer']+x['share']['box_item']:.1%}\t人均免费{x['per_user_free']}\t人均付费{x['per_user_paid']}")
