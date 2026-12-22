"""万圣逐日 × R级 节日买家/流水，用来细定付费弱周期。只读。"""
import sys, json, datetime, collections, statistics
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
FEST = ",".join("'%s'" % x for x in m.load_festival_packs()[0])
A = '2026-10-15'
q = f"""SELECT d, rb, count(*) fb, round(sum(fs),0) fg FROM (
 SELECT o.partition_date d, o.user_id, max({m.RCLASS}) rb, sum(o.pay_price) fs
 FROM v1090.ods_user_order o LEFT JOIN {m.rl_join(A)} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join(A)} lt ON o.user_id=lt.user_id
 WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-10-16' AND '2026-11-06' AND o.iap_id IN ({FEST}) GROUP BY 1,2) t GROUP BY 1,2"""
r = m.query(q, 500); json.dump(r, open("daily_curve_by_r.json","w",encoding="utf-8"), ensure_ascii=False, default=str)
T = collections.defaultdict(dict)
for x in r: T[str(x["d"])[:10]][x["rb"]] = (int(x["fb"]), int(float(x["fg"])))
RS = ["超R","大R","中R","小R"]
med = {k: statistics.median([T[d].get(k,(0,0))[1] for d in T]) for k in RS}
medb = {k: statistics.median([T[d].get(k,(0,0))[0] for d in T]) for k in RS}
print("中位数 流水", med, "买家", medb)
SEG = lambda d: "福箱" if d<="2026-10-25" else ("猜酒杯" if d<="2026-10-30" else "弹珠")
START = {"福箱":"2026-10-16","猜酒杯":"2026-10-26","弹珠":"2026-10-31"}
for d in sorted(T):
    dt = datetime.date.fromisoformat(d); s = SEG(d); n = (dt-datetime.date.fromisoformat(START[s])).days+1
    cells = []
    for k in RS:
        fb, fg = T[d].get(k,(0,0)); cells.append("%s %d人/$%d(%d%%)" % (k, fb, fg, round(100*fg/med[k]) if med[k] else 0))
    print(d, "一二三四五六日"[dt.weekday()], "%s第%d天" % (s,n), " | ".join(cells))
