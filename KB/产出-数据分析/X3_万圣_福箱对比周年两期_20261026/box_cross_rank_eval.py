# -*- coding: utf-8 -*-
r"""福箱跨服榜竞争评估（2026-11-02）：三期都是全服一个跨服组，积分=开箱次数，门槛 2500。
用法: python -X utf8 box_cross_rank_eval.py   （读同目录 box3_raw.json）
看：上榜人数、各名次段的开箱次数与花费、相邻名次差距（竞争是否激烈）、头部是否断层。
"""
import json, os, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__))
raw = json.load(open(os.path.join(HERE, "box3_raw.json"), encoding="utf-8"))
BANDS = [(1, 1), (2, 3), (4, 10), (11, 20), (21, 50), (51, 100)]
for name, d in raw.items():
    spend = {r["user_id"]: r["total"] for r in d["buy"]}
    q = sorted([o for o in d["opens"] if o["opens"] >= 2500], key=lambda o: -o["opens"])
    print(f"\n## {name} · 过 2500 次门槛 {len(q)} 人（榜 100 席）· 服 {d['n_srv']}")
    print("名次段 | 人数 | 开箱次数 区间 | 花费 中位 | 花费 区间 | 免费钥匙占比(开箱−买钥匙)")
    for a, b in BANDS:
        seg = q[a - 1:b]
        if not seg:
            continue
        sp = [spend.get(o["user_id"], 0) for o in seg]
        free = [max(0, o["opens"] - o.get("key_bought", 0)) / o["opens"] for o in seg if o["opens"]]
        print(f"{a}-{b} | {len(seg)} | {seg[-1]['opens']}–{seg[0]['opens']} | ${st.median(sp):,.0f} | ${min(sp):,.0f}–${max(sp):,.0f} | {st.median(free)*100:.0f}%")
    if len(q) >= 2:
        gaps = [(q[i]["opens"] - q[i + 1]["opens"]) / q[i]["opens"] for i in range(min(len(q) - 1, 20))]
        print(f"前 20 名相邻差距中位 {st.median(gaps)*100:.0f}% · 第1/第2 = {q[0]['opens']}/{q[1]['opens']} · 第10 名 {q[9]['opens'] if len(q) >= 10 else '-'} · 第20 名 {q[19]['opens'] if len(q) >= 20 else '-'}")
    srv = {}
    for o in q[:20]:
        srv[o["sid"]] = srv.get(o["sid"], 0) + 1
    print(f"前 20 名分布在 {len(srv)} 个服；同服占位最多 {max(srv.values()) if srv else 0} 人")
