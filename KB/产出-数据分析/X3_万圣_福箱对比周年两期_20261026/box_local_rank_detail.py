# -*- coding: utf-8 -*-
r"""万圣福箱本服榜（前 3 送传说皮「血月伪装·夜玫瑰」，门槛 2500 次）各服获取排名明细（2026-11-02）。
用法: python -X utf8 box_local_rank_detail.py
数据: 同目录 box3_raw.json（万圣·夜玫瑰 逐人开箱/花费）；实际发奖用数仓对账：
      ods_user_asset 传说皮道具 Item_5304202 change_type='1' 在 10-26 之后到账的人 = 实际得主（含 reason）。
"""
import json, os, sys, statistics as st
from collections import defaultdict, Counter
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "box3_raw.json"), encoding="utf-8"))["万圣·夜玫瑰"]
spend = {r["user_id"]: r["total"] for r in d["buy"]}
by = defaultdict(list)
for o in d["opens"]:
    by[o["sid"]].append(o)
nsrv = int(d["n_srv"])
qual_cnt = Counter()
rank_sp = defaultdict(list); rank_op = defaultdict(list)
pred = {}
for sid, lst in by.items():
    q = sorted([o for o in lst if o["opens"] >= 2500], key=lambda o: -o["opens"])
    qual_cnt[min(len(q), 4)] += 1
    for i, o in enumerate(q[:3]):
        rank_sp[i + 1].append(spend.get(o["user_id"], 0)); rank_op[i + 1].append(o["opens"])
        pred[o["user_id"]] = (sid, i + 1, o["opens"], spend.get(o["user_id"], 0))
qual_cnt[0] += nsrv - len(by)
print(f"## 各服过 2500 次门槛的人数（{nsrv} 服）")
for k, lab in [(0, "0 人（没人拿皮）"), (1, "1 人"), (2, "2 人"), (3, "3 人"), (4, "≥4 人（有人落榜）")]:
    print(f"{lab}: {qual_cnt[k]} 服")
print("\n## 本服第 1/2/3 名（推算）开箱次数中位 / 花费中位 / 花费区间 / 人数")
for r in (1, 2, 3):
    if rank_sp[r]:
        print(f"第 {r} 名: {st.median(rank_op[r]):.0f} 次 / ${st.median(rank_sp[r]):.0f} / ${min(rank_sp[r]):.0f}–${max(rank_sp[r]):.0f} / {len(rank_sp[r])} 人")
allw = [v[3] for v in pred.values()]
print("\n## 得主花费分布（推算 %d 人）" % len(allw))
for lo, hi in [(0, 200), (200, 400), (400, 800), (800, 1500), (1500, 10 ** 9)]:
    print(f"${lo}–{'' if hi > 10 ** 8 else hi}: {sum(1 for v in allw if lo <= v < hi)} 人")
rows = execute_sql("""SELECT user_id, reason_id, min(partition_date) d FROM v1090.ods_user_asset
 WHERE partition_date BETWEEN '2026-10-16' AND '2026-11-02' AND asset_id='Item_5304202' AND change_type='1' GROUP BY 1,2""", "TRINO_HF") or []
real = defaultdict(set)
for r in rows:
    real[r["reason_id"]].add(r["user_id"])
print("\n## 数仓实际获得传说皮（Item_5304202）按渠道")
for k, v in real.items():
    print(f"{k}: {len(v)} 人 · 其中在推算本服前 3 里 {len(v & set(pred))} 人")
allreal = set().union(*real.values()) if real else set()
print(f"推算得主 {len(pred)} 人，实际拿到的 {len(set(pred) & allreal)} 人；推算得主没拿到: {len(set(pred) - allreal)} 人")

# 2026-11-02 追加：落榜服明细 + 「开到 N 次必得」静态估（行为会变，只作参考）
print("\n## 有人落榜的服（开箱次数, 花费）")
for sid, lst in by.items():
    q = sorted([o for o in lst if o["opens"] >= 2500], key=lambda o: -o["opens"])
    if len(q) >= 4:
        print(sid, [(o["opens"], round(spend.get(o["user_id"], 0))) for o in q], "→ 落榜", len(q) - 3, "人")
print("\n## 开到 N 次必得（万圣静态估）")
for N in (2500, 3000, 4000, 5000):
    w = [spend.get(o["user_id"], 0) for o in d["opens"] if o["opens"] >= N]
    if w:
        print(f"N={N}: {len(w)} 人 · 花费中位 ${st.median(w):,.0f} · 最低 ${min(w):,.0f}")
