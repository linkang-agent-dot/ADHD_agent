"""拜访礼包（黑五之约 105609，包 211173 $99.99，门头=黑金名品大厦）：逐日成交 + 整个售卖窗口（首末成交）同窗全游戏付费人数分母 → gt.json 的 visit。
12-08 用户问「拜访礼包是不是没看到」后补：mod_window 按 S2/S3 拆开了，看不出整期；这里按整期算。对照万圣 211172（gt mod_window 万圣之约 S1）。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_blackfriday_daily as m
OUT = sys.argv[1]; gtp = os.path.join(OUT, "gt.json"); gt = json.load(open(gtp, encoding="utf-8"))
SF = m.SERVER_FILTER; V = "o.pay_status=1 AND o.actual_charge > 0"
B = (f"FROM v1090.ods_user_order o WHERE {V} AND o.partition_date BETWEEN '2026-11-12' AND '2026-12-08' "
     f"AND o.created_at >= TIMESTAMP '2026-11-13 08:00:00' AND o.created_at < TIMESTAMP '2026-12-07 08:00:00' {SF}")
w = m.query(f"SELECT min(o.created_at) f, max(o.created_at) l, count(distinct o.user_id) u, count(*) n, round(sum(o.pay_price),0) rev, count(distinct o.server_id) sv {B} AND o.iap_id='211173'", 10)[0]
daily = m.query(f"SELECT substr(cast(o.created_at as varchar),1,10) d, count(*) n, count(distinct o.user_id) u {B} AND o.iap_id='211173' GROUP BY 1 ORDER BY 1", 100)
den = m.query(f"SELECT count(distinct o.user_id) payers {B} AND o.created_at >= TIMESTAMP '{w['f']}' AND o.created_at <= TIMESTAMP '{w['l']}'", 10)[0]["payers"]
gt["visit"] = {"pid": "211173", "actv": 105609, **w, "payers": den, "payrate": w["u"] / den, "arpu": w["rev"] / den, "daily": daily,
               "plan": "11-05 用户定 11-27~12-03；后两周排期 11-30~12-06（iGame提单总表_20261103.md:75 / 黑五后两周排期_20261118.html）"}
json.dump(gt, open(gtp, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print(gt["visit"])
