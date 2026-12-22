# -*- coding: utf-8 -*-
r"""评估万圣福箱「删 5000 次累计传说皮 → 本服榜前 3 送传说皮（门槛 2500 次≈$400）」（2026-11-02）。
用法: python -X utf8 box_rank_eval.py      （读同目录 box3_raw.json，三期：周年池1 凌霜 / 周年池2 柳柳 / 万圣 夜玫瑰）
周年两期没有本服榜，按同规则做反事实（每服 ≥2500 次的前 3 名），用来比「如果当时也是这个规则」。
"""
import json, os, statistics as st
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
raw = json.load(open(os.path.join(HERE, "box3_raw.json"), encoding="utf-8"))
for name, d in raw.items():
    spend = {r["user_id"]: r["total"] for r in d["buy"]}
    P = int(d["den"]["payers"]); nsrv = int(d["n_srv"]); rev = sum(spend.values())
    opens = d["opens"]
    by = defaultdict(list)
    for o in opens:
        by[o["sid"]].append(o)
    q_srv, third_open, third_sp, contested, winners = 0, [], [], 0, []
    for sid, lst in by.items():
        lst = sorted(lst, key=lambda o: -o["opens"])
        ql = [o for o in lst if o["opens"] >= 2500]
        if not ql:
            continue
        q_srv += 1
        top = ql[:3]
        winners += top
        third_open.append(top[-1]["opens"]); third_sp.append(spend.get(top[-1]["user_id"], 0))
        if len(ql) >= 4 or (len(lst) >= 4 and lst[3]["opens"] >= 0.8 * top[-1]["opens"]):
            contested += 1
    wsp = [spend.get(o["user_id"], 0) for o in winners]
    ge = lambda t: sum(1 for v in spend.values() if v >= t)
    srv_rev = sorted(defaultdict(float, {}).values())
    sr = defaultdict(float)
    for o in d["buy"]:
        sr[o["sid"]] += o["total"]
    top10 = sum(sorted(sr.values(), reverse=True)[:max(1, nsrv // 10)])
    print(f"\n## {name}  窗口付费 {P} · 服 {nsrv} · 福箱收入 ${rev:,.0f}（每服 ${rev/nsrv:,.0f}，收入前 10% 的服占 {top10/rev*100:.0f}%）")
    print(f"  有人 ≥2500 次的服: {q_srv}/{nsrv}（{q_srv/nsrv*100:.0f}%）· 其中有竞争（≥4 人过线或第 4 名≥第 3 名 80%）: {contested}")
    if third_open:
        print(f"  各服末位得主（多数服不足 3 人过线）开箱次数 中位 {st.median(third_open):.0f} · 花费 中位 ${st.median(third_sp):.0f}")
    print(f"  得皮（真实/反事实）{len(winners)} 人 · 花费 中位 ${st.median(wsp):.0f} · <$400 的 {sum(1 for v in wsp if v < 400)} 人 · ≥$1500 的 {sum(1 for v in wsp if v >= 1500)} 人")
    print(f"  福箱花费 ≥$200/$400/$800/$1500 占窗口付费: " + " / ".join(f"{ge(t)/P*100:.2f}%" for t in (200, 400, 800, 1500)))
