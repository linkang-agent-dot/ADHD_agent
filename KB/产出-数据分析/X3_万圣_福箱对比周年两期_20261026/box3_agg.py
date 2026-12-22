# -*- coding: utf-8 -*-
"""box3_raw.json → box3_agg.json：三期指标、分布、榜（跨服/本服）、2500~5000 段。"""
import json, os, sys, io, statistics as st
from collections import defaultdict
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
raw = json.load(open(os.path.join(HERE, "box3_raw.json"), encoding="utf-8"))
BUCKETS = [(0, 50), (50, 200), (200, 400), (400, 800), (800, 1500), (1500, 1e9)]
OPEN_BK = [(1, 100), (100, 500), (500, 1000), (1000, 2500), (2500, 5000), (5000, 1e9)]
agg = {}
for name, d in raw.items():
    buy = d["buy"]; opens = d["opens"]; payers = int(d["den"]["payers"])
    spend = {r["user_id"]: r for r in buy}
    rev = sum(r["total"] for r in buy)
    fam = {k: round(sum(r[k] for r in buy), 2) for k in ("chain", "anchor", "bp")}
    tot = sorted((r["total"] for r in buy), reverse=True)
    fam_buyers = {k: sum(1 for r in buy if r[k] > 0) for k in ("chain", "anchor", "bp")}
    dden = {x["d"]: int(x["payers"]) for x in d.get("daily_den", [])}
    days = [dict(d=x["d"], rev=float(x["rev"]), u=int(x["u"]), payers=dden.get(x["d"], 0)) for x in d["daily"]]
    first7 = sum(x["rev"] for x in days[:7])
    # 开箱分布（全部开箱人，含免费钥匙）
    ob = []
    for lo, hi in OPEN_BK:
        us = [o for o in opens if lo <= o["opens"] < hi]
        sp = [spend[o["user_id"]]["total"] if o["user_id"] in spend else 0.0 for o in us]
        ob.append(dict(band=f"{lo}-{'' if hi > 1e8 else hi - 1}", users=len(us), spend=round(sum(sp), 2),
                       payers=sum(1 for s in sp if s > 0)))
    sb = []
    for lo, hi in BUCKETS:
        xs = [t for t in tot if lo <= t < hi]
        sb.append(dict(band=f"${lo}-{'' if hi > 1e8 else hi}", users=len(xs), rev=round(sum(xs), 2)))
    # 榜：积分=开箱次数，门槛 2500；三期都是单跨服组
    q = sorted([o for o in opens if o["opens"] >= 2500], key=lambda o: -o["opens"])
    def sp_of(o): return spend.get(o["user_id"], {}).get("total", 0.0)
    cross = dict(qualified=len(q), seated=min(100, len(q)),
                 top1=q[0]["opens"] if q else 0, top20_line=q[19]["opens"] if len(q) >= 20 else None,
                 top20_spend_min=round(min(sp_of(o) for o in q[:20]), 2) if len(q) >= 20 else None,
                 top20_spend=round(sum(sp_of(o) for o in q[:20]), 2),
                 qualified_spend=round(sum(sp_of(o) for o in q), 2))
    # 本服榜（只有万圣真有；周年做反事实）：每服 ≥2500 的前 3 名
    by_srv = defaultdict(list)
    for o in q: by_srv[o["sid"]].append(o)
    local_winners = [o for s, l in by_srv.items() for o in sorted(l, key=lambda o: -o["opens"])[:3]]
    ge5000 = [o for o in opens if o["opens"] >= 5000]
    band = [o for o in opens if 2500 <= o["opens"] < 5000]
    agg[name] = dict(
        win=d["win"], n_days=len(days), n_srv=d["n_srv"], payers=payers, game_rev=float(d["den"]["rev"]),
        rev=round(rev, 2), buyers=len(buy), payrate=round(len(buy) / payers, 4), arpu=round(rev / payers, 2),
        arppu=round(rev / len(buy), 2), median=round(st.median(tot), 2), max=round(tot[0], 2),
        top20_share=round(sum(tot[:20]) / rev, 4), top20_line=round(tot[19], 2), fam=fam, fam_buyers=fam_buyers,
        rev_per_day=round(rev / len(days), 2), first7=round(first7, 2), daily=days,
        openers=len(opens), opens_total=sum(o["opens"] for o in opens),
        key_bought=sum(o["key_bought"] for o in opens), key_in=sum(o["key_in"] for o in opens),
        open_bands=ob, spend_bands=sb, cross=cross,
        local=dict(servers_with_qualifier=len(by_srv), winners=len(local_winners),
                   winners_spend=round(sum(sp_of(o) for o in local_winners), 2),
                   winners_min_opens=min((o["opens"] for o in local_winners), default=None),
                   winners_below5000=sum(1 for o in local_winners if o["opens"] < 5000)),
        ge5000=dict(users=len(ge5000), spend=round(sum(sp_of(o) for o in ge5000), 2)),
        band2500_5000=dict(users=len(band), spend=round(sum(sp_of(o) for o in band), 2)),
    )
    a = agg[name]
    print(f"{name}: {a['n_days']}天 {a['n_srv']}服 收入${a['rev']:,.0f} 买家{a['buyers']} 付费率{a['payrate']:.1%} ARPU${a['arpu']} ARPPU${a['arppu']} 中位${a['median']} max${a['max']:,.0f}"
          f" Top20占{a['top20_share']:.0%}线${a['top20_line']:,.0f} 日均${a['rev_per_day']:,.0f} 前7天${a['first7']:,.0f} 家族{a['fam']}")
    print(f"   开箱人{a['openers']} 次数{a['opens_total']:,} 买钥匙{a['key_bought']:,}/{a['key_in']:,}  ≥2500:{cross['qualified']}人 Top20线{cross['top20_line']}次/最低花费${cross['top20_spend_min']} ≥5000:{a['ge5000']} 2500-5000:{a['band2500_5000']}")
    print(f"   本服榜(反事实对周年): 有人≥2500的服{a['local']['servers_with_qualifier']} 前三得主{a['local']['winners']}人(其中<5000次 {a['local']['winners_below5000']}) 最低{a['local']['winners_min_opens']}次")
    print("   开箱分布", ob); print("   花费分布", sb)
json.dump(agg, open(os.path.join(HERE, "box3_agg.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
