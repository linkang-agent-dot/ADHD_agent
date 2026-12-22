"""X3 玩家画像取数。窗口 = 近30天 partition_date 2026-10-13~2026-11-11（北京时间分区）。
用法: python -X utf8 q_run.py <名字>  → 结果落 gt_<名字>.json"""
import sys, json, subprocess, io
W0, W1 = '2026-10-13', '2026-11-11'
USERS = f"""SELECT user_id, max_by(country, created_at) country, max_by(locale_language, created_at) lang
  FROM iceberg.v1090.ods_user_login WHERE partition_date BETWEEN '{W0}' AND '{W1}' GROUP BY user_id"""
PAY = f"""SELECT user_id, sum(pay_price) rev FROM iceberg.v1090.ods_user_order
  WHERE partition_date BETWEEN '{W0}' AND '{W1}' AND cast(pay_status as varchar)='1' GROUP BY user_id"""
LTV = """SELECT user_id, sum(pay_price) ltv FROM iceberg.v1090.ods_user_order
  WHERE partition_date <= '2026-10-12' AND cast(pay_status as varchar)='1' GROUP BY user_id"""
R = "CASE WHEN l.ltv>=1000 THEN '超R' WHEN l.ltv>=200 THEN '大R' WHEN l.ltv>=50 THEN '中R' WHEN l.ltv>0 THEN '小R' ELSE '窗前未付费' END"
SQL = {
 'country': f"""WITH u AS ({USERS}), p AS ({PAY})
  SELECT coalesce(nullif(u.country,''),'(空)') country, count(*) active, count(p.user_id) payers, round(coalesce(sum(p.rev),0),2) rev
  FROM u LEFT JOIN p ON u.user_id=p.user_id GROUP BY 1 ORDER BY rev DESC""",
 'orphan': f"""WITH u AS ({USERS}), p AS ({PAY})
  SELECT count(*) payers_all, sum(p.rev) rev_all, count(u.user_id) payers_with_login, sum(CASE WHEN u.user_id IS NOT NULL THEN p.rev END) rev_with_login
  FROM p LEFT JOIN u ON u.user_id=p.user_id""",
 'rlevel': f"""WITH u AS ({USERS}), p AS ({PAY}), l AS ({LTV})
  SELECT {R} r, coalesce(nullif(u.country,''),'(空)') country, count(*) payers, round(sum(p.rev),2) rev
  FROM p JOIN u ON u.user_id=p.user_id LEFT JOIN l ON l.user_id=p.user_id GROUP BY 1,2 ORDER BY 1, rev DESC""",
 'lang': f"""WITH u AS ({USERS}), p AS ({PAY})
  SELECT coalesce(nullif(u.lang,''),'(空)') lang, count(*) active, count(p.user_id) payers, round(coalesce(sum(p.rev),0),2) rev
  FROM u LEFT JOIN p ON u.user_id=p.user_id GROUP BY 1 ORDER BY rev DESC""",
}
if __name__ == '__main__':
    n = sys.argv[1]
    r = subprocess.run([sys.executable, '-X', 'utf8', r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py', '--datasource', 'TRINO_HF', '--limit', '5000', '--sql', SQL[n]], capture_output=True)
    out = r.stdout.decode('utf-8', 'replace')
    j = json.loads(out[out.index('{'):])
    rows = j.get('rows') or j.get('data')
    io.open(f'gt_{n}.json', 'w', encoding='utf-8').write(json.dumps({'window': [W0, W1], 'sql': SQL[n], 'rows': rows}, ensure_ascii=False, indent=1))
    print(n, 'rows', len(rows), list(j.keys()))
    for x in rows[:20]: print(x)
