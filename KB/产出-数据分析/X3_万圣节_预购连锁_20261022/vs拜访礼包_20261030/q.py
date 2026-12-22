# 预购 19400 vs 拜访门头礼包（万圣 211172 / 周年 211142 / 马戏 211046）：部署服、窗口、窗口付费人、按 R 级买家与购买率
import json, subprocess, sys
RUN = [sys.executable, r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py', '--datasource', 'TRINO_HF', '--limit', '5000', '--sql']
def q(sql):
    r = subprocess.run(RUN + [sql], capture_output=True, text=True, encoding='utf-8')
    d = json.loads(r.stdout[r.stdout.index('{'):]) if '{' in r.stdout else {}
    if 'row_count' not in d: raise SystemExit(r.stdout[-800:] + r.stderr[-800:])
    assert d['row_count'] < 5000, 'truncated'; return d['data']
# 名称, iap, 活动cfgID, 窗口开始, 窗口结束(北京), R级快照日
CASES = [
  ('万圣预购19400', '19400', 106910, '2026-10-19 21:15:21', '2026-10-30 18:00:00', '2026-10-18'),
  ('万圣拜访211172', '211172', 105608, '2026-10-17 08:00:00', '2026-10-30 18:00:00', '2026-10-16'),
  ('周年拜访211142', '211142', 105607, '2026-09-19 08:00:00', '2026-10-12 08:00:00', '2026-09-18'),
  ('马戏拜访211046', '211046', None,   '2026-07-31 08:00:00', '2026-08-29 08:00:00', '2026-07-30'),
]
out = {}
for name, iap, cfg, t0, t1, rl in CASES:
    d0, d1 = t0[:10], t1[:10]
    if cfg:
        sv = q(f"SELECT DISTINCT server_id FROM v1090.ods_user_activity WHERE partition_date BETWEEN '{d0}' AND '{d1}' AND attribute1 LIKE '%\"activityCfgID\":{cfg}%'")
        svs = sorted({r['server_id'] for r in sv})
    else:
        svs = None
    svf = f"AND cast(o.server_id as varchar) IN ({','.join(repr(s) for s in svs)})" if svs else ''
    rows = q(f"""
WITH pay AS (
  SELECT cast(o.user_id as varchar) uid, sum(o.pay_price) usd,
         sum(CASE WHEN o.iap_id='{iap}' THEN o.pay_price ELSE 0 END) pk
  FROM v1090.ods_user_order o
  WHERE o.partition_date BETWEEN '{d0}' AND '{d1}' AND o.created_at >= TIMESTAMP '{t0}' AND o.created_at < TIMESTAMP '{t1}'
    AND o.pay_status=1 AND o.actual_charge>0 {svf}
  GROUP BY 1),
rl AS (SELECT cast(user_id as varchar) uid, max(rlevel) r FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{rl}' GROUP BY 1)
SELECT coalesce(rl.r,'快照外') r, count(*) payers, sum(CASE WHEN pk>0 THEN 1 ELSE 0 END) buyers, round(sum(pk),2) pk_usd, round(sum(usd),2) all_usd
FROM pay LEFT JOIN rl ON pay.uid=rl.uid GROUP BY 1 ORDER BY 1""")
    out[name] = {'iap': iap, 'window': [t0, t1], 'servers': len(svs) if svs else '全服(未圈)', 'rows': rows}
    print(name, out[name]['servers'], rows, flush=True)
json.dump(out, open('result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
