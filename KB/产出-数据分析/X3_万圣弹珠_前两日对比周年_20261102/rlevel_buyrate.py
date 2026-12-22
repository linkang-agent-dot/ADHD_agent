# -*- coding: utf-8 -*-
"""q2d_raw.json + q2d_agg.json → 分R购买率（核心/连锁/锚点/通行证/每日/线合计，分母=该层全游戏付费人数）。用法: python rlevel_buyrate.py > rlevel_buyrate.txt"""
import json, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__))
raw = json.load(open(os.path.join(H, 'q2d_raw.json'), encoding='utf-8')); agg = json.load(open(os.path.join(H, 'q2d_agg.json'), encoding='utf-8'))
M = {"chaoR": "超R", "daR": "大R", "zhongR": "中R", "xiaoR": "小R"}; T = ["超R", "大R", "中R", "小R", "未分级", "合计"]
for n in ["周年福箱池2", "万圣弹珠", "周年弹珠"]:
    p = raw[n]; rl = p["rlevel"]; act = {x["tier"]: x["active"] for x in agg[n]["tiers"]}; act["合计"] = agg[n]["active"]
    d = {t: dict(n=0, core=0, chain=0, anchor=0, bp=0, daily=0, line=0) for t in T}
    for u in p["users"]:
        t = M.get(rl.get(u["user_id"]), "未分级"); c, a, b, dy = (float(u[k]) for k in ("chain", "anchor", "bp", "daily"))
        for k in (t, "合计"):
            x = d[k]; x["n"] += 1; x["chain"] += c > 0; x["anchor"] += a > 0; x["core"] += (c + a) > 0; x["bp"] += b > 0; x["daily"] += dy > 0; x["line"] += (c + a + b + dy) > 0
    print("==", n)
    for t in T:
        x = d[t]; k = x["n"]
        print(f"{t}\t付费{k}\t核心{x['core']/k:.1%}({x['core']})\t连锁{x['chain']/k:.1%}\t锚点{x['anchor']/k:.1%}\t通行证{x['bp']/k:.1%}({x['bp']})\t每日{x['daily']/k:.1%}({x['daily']})\t线合计{x['line']/k:.1%}({x['line']})\t线合计/活跃{x['line']/act[t]:.2%}")
