import sys, re, importlib.util
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
spec = importlib.util.spec_from_file_location("hw", r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw = importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)
from _datain_api import execute_sql
SRV = re.findall(r"IN \(([0-9, ]+)\)", hw.SERVER_FILTER)[0]
hp = sorted(set(hw.load_festival_packs()[0])); q = ",".join(f"'{p}'" for p in hp)
sql = f"""
WITH rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='2026-10-15'),
o AS (SELECT user_id, currency_type, iap_id, pay_price FROM v1090.ods_user_order
      WHERE partition_date>='2026-10-15' AND pay_status=1 AND actual_charge>0
        AND created_at>=TIMESTAMP '2026-10-16 15:46:00' AND CAST(server_id AS integer) IN ({SRV}))
SELECT COALESCE(rl.rlevel,'none') rlevel,
  CASE WHEN o.currency_type='TOKEN' THEN 'TOKEN' ELSE 'other' END ch,
  CASE WHEN CAST(o.iap_id AS varchar) IN ({q}) THEN 'fest' ELSE 'nonfest' END f,
  count(DISTINCT o.user_id) users, round(sum(o.pay_price),0) rev
FROM o LEFT JOIN rl ON rl.user_id=o.user_id GROUP BY 1,2,3 ORDER BY 1,2,3"""
for r in execute_sql(sql, "TRINO_HF"): print(r)
print(execute_sql("SELECT max(created_at) m FROM v1090.ods_user_order WHERE partition_date>='2026-10-22'","TRINO_HF"))
