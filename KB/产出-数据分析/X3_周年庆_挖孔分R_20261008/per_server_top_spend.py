"""本服榜价格节判断：读 dig_rank_share.py 产出的 rank.json（user_id/server_id/used/usd），
剔除跨服前20 与内部号后，算每服第1-3名花费分位数 + 各门槛达标服数 + 花费档→铲子中位换算。
用法：python per_server_top_spend.py rank.json [排除uid,逗号分隔]"""
import json, sys, statistics as st
excl = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else set()
rows = [r for r in json.load(open(sys.argv[1], encoding="utf-8")) if r["user_id"] not in excl]
top20 = {r["user_id"] for r in sorted(rows, key=lambda r: -r["used"])[:20]}
by = {}
for r in rows:
    by.setdefault(r["server_id"], []).append(r)
for k in (1, 2, 3):
    vals = sorted(
        ([x for x in sorted(rs, key=lambda r: -r["used"]) if x["user_id"] not in top20][k - 1:k] or [{"usd": 0}])[0]["usd"]
        for rs in by.values())
    q = lambda p: vals[int(p * (len(vals) - 1))]
    print(f"本服第{k}名: P25 ${q(.25):.0f} 中位 ${q(.5):.0f} P75 ${q(.75):.0f}; "
          + " ".join(f">=${t}:{sum(v >= t for v in vals)}服" for t in (50, 100, 150, 200)))
for a, b in ((40, 60), (80, 120), (120, 200)):
    u = [r["used"] for r in rows if a <= r["usd"] <= b]
    if u:
        print(f"${a}-{b}: {len(u)}人 铲子中位 {st.median(u):.0f}")
