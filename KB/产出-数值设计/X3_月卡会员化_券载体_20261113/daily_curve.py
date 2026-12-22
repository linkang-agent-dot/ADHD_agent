"""万圣逐日节日流水/买家，找付费弱周期。只读。"""
import sys, json, datetime
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
FEST = ",".join("'%s'" % x for x in m.load_festival_packs()[0])
q = f"""SELECT partition_date d, count(distinct user_id) payers, round(sum(pay_price),0) gmv,
 count(distinct CASE WHEN iap_id IN ({FEST}) THEN user_id END) fb, round(sum(CASE WHEN iap_id IN ({FEST}) THEN pay_price ELSE 0 END),0) fg
 FROM v1090.ods_user_order WHERE pay_status=1 AND actual_charge>0 AND partition_date BETWEEN '2026-10-09' AND '2026-11-12' GROUP BY 1 ORDER BY 1"""
r = m.query(q, 100); json.dump(r, open("daily_curve.json","w",encoding="utf-8"), ensure_ascii=False, default=str)
for x in r:
    d = datetime.date.fromisoformat(str(x["d"])[:10]); print(x["d"], "一二三四五六日"[d.weekday()], "付费", x["payers"], "大盘$", int(float(x["gmv"])), "节日买家", x["fb"], "节日$", int(float(x["fg"])))
