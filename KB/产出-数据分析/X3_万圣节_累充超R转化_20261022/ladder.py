# -*- coding: utf-8 -*-
"""逐层转化阶梯（2026-11-02）：$50/$100..$1000 每档人数、逐级转化、占 ≥$50 比例；按 超R+大R / 超R / 大R。
用法: python -X utf8 ladder.py [gt_280h.json]   （先跑 compute.py <小时> 生成 gt；口径=累充白名单花费 wrev，分母=有付费的超R/大R）
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
fn = sys.argv[1] if len(sys.argv) > 1 else "gt_280h.json"
g = json.load(open(os.path.join(HERE, fn), encoding="utf-8"))
TH = [50] + list(range(100, 1001, 100))
for lvl, lab in [("all", "超R+大R"), ("chaoR", "超R"), ("daR", "大R")]:
    print(f"\n## {lab}\n门槛 | " + " | ".join(f"${t}" for t in TH))
    for fest in [k for k in g if k != "meta"]:
        rs = [r for r in g[fest] if (r["rev"] or 0) > 0 and (lvl == "all" or r["rlevel"] == lvl)]
        sp = [r["wrev"] or 0 for r in rs]
        ge = [sum(1 for x in sp if x >= t) for t in TH]
        print(f"{fest} 人数 | " + " | ".join(map(str, ge)))
        print(f"{fest} 逐级 | - | " + " | ".join(f"{ge[i]/ge[i-1]*100:.0f}%" if ge[i-1] else "-" for i in range(1, len(TH))))
        print(f"{fest} ÷≥$50 | 100% | " + " | ".join(f"{ge[i]/ge[0]*100:.0f}%" if ge[0] else "-" for i in range(1, len(TH))))
