"""月卡持卡率 × R级（快照优先+累充兜底，同万圣回归 RCLASS）。只读。"""
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
WINS = {"2026-07": ("2026-07-01","2026-07-31","2026-06-30"), "2026-08": ("2026-08-01","2026-08-31","2026-07-31"),
        "2026-09": ("2026-09-01","2026-09-30","2026-08-31"), "2026-10": ("2026-10-01","2026-10-31","2026-09-30"),
        "近30天": ("2026-10-14","2026-11-12","2026-10-13")}
out = {}
for k,(a,b,asof) in WINS.items():
    sql = f"""SELECT rb, count(*) payers, sum(m1) m1, sum(anym) anym, sum(anycard) anycard, round(sum(s),0) gmv, round(sum(cs),0) card_gmv FROM (
      SELECT o.user_id, max({m.RCLASS}) rb, sum(o.pay_price) s,
        max(CASE WHEN o.iap_id='30001' THEN 1 ELSE 0 END) m1,
        max(CASE WHEN o.iap_id IN ('30001','30005') THEN 1 ELSE 0 END) anym,
        max(CASE WHEN o.iap_id BETWEEN '30001' AND '30014' AND length(o.iap_id)=5 THEN 1 ELSE 0 END) anycard,
        sum(CASE WHEN o.iap_id IN ('30001','30005') THEN o.pay_price ELSE 0 END) cs
      FROM v1090.ods_user_order o LEFT JOIN {m.rl_join(asof)} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join(asof)} lt ON o.user_id=lt.user_id
      WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '{a}' AND '{b}' GROUP BY 1) t GROUP BY 1"""
    out[k] = m.query(sql, 100)
    print(k, json.dumps(out[k], ensure_ascii=False, default=str))
json.dump(out, open("sub_rate_by_r.json","w",encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
