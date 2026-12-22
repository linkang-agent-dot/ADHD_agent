# -*- coding: utf-8 -*-
r"""万圣阿迪娜弹弹乐 · 传说皮「月蚀猎装·阿迪娜」(Item_5302203) 获得者付费（2026-11-02）。
用法: python -X utf8 adina_skin_payers.py [起 UTC=2026-10-31 00:00:00] [止 UTC=2026-11-02 00:00:00]
口径: 获得=ods_user_asset change_type='1'（reason 全列）；R 级=10-30 快照；
      弹弹乐付费=窗口内 dim_iap.iap_id_name LIKE '%弹弹乐%'；同窗全游戏付费；获得前/后分开算。
"""
import sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
S = sys.argv[1] if len(sys.argv) > 1 else "2026-10-31 00:00:00"
E = sys.argv[2] if len(sys.argv) > 2 else "2026-11-02 00:00:00"
REV = "(CASE WHEN o.currency_type='usd' THEN o.actual_charge ELSE o.pay_price END)"
sql = f"""WITH g AS (SELECT user_id u, min(created_at) t, array_join(array_agg(DISTINCT reason_id), ',') rs
  FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-10-30' AND '2026-11-03' AND asset_id='Item_5302203' AND change_type='1'
  AND created_at >= TIMESTAMP '{S}' AND created_at < TIMESTAMP '{E}' GROUP BY 1),
rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='2026-10-30'),
p AS (SELECT g.u, sum(CASE WHEN d.iap_id_name LIKE '%弹弹乐%' AND o.created_at <= g.t THEN {REV} ELSE 0 END) pre,
  sum(CASE WHEN d.iap_id_name LIKE '%弹弹乐%' THEN {REV} ELSE 0 END) pin, sum({REV}) tot,
  max(CASE WHEN d.iap_id_name LIKE '%弹弹乐%' THEN d.iap_price END) maxp
  FROM g LEFT JOIN v1090.ods_user_order o ON o.user_id=g.u AND o.pay_status=1 AND o.partition_date BETWEEN '2026-10-30' AND '2026-11-03'
    AND o.created_at >= TIMESTAMP '{S}' AND o.created_at < TIMESTAMP '{E}'
  LEFT JOIN v1090.dim_iap d ON d.iap_id=o.iap_id GROUP BY 1)
SELECT g.u, COALESCE(rl.rlevel,'none') r, CAST(g.t AS varchar) t, g.rs, p.pre, p.pin, p.tot, p.maxp
FROM g LEFT JOIN rl ON rl.user_id=g.u LEFT JOIN p ON p.u=g.u ORDER BY p.pin DESC"""
rows = execute_sql(sql, "TRINO_HF") or []
print(f"窗口 {S}~{E} UTC · 获得 {len(rows)} 人")
print("玩家 | R | 获得时间 | 渠道 | 获得前弹弹乐付费 | 窗口弹弹乐付费 | 窗口全游戏付费 | 弹弹乐最高单价")
for r in rows:
    print(f"{r['u']} | {r['r']} | {r['t'][5:16]} | {r['rs']} | ${float(r['pre'] or 0):,.0f} | ${float(r['pin'] or 0):,.0f} | ${float(r['tot'] or 0):,.0f} | ${float(r['maxp'] or 0):.2f}")
if rows:
    import statistics as st
    pre = [float(r['pre'] or 0) for r in rows]; pin = [float(r['pin'] or 0) for r in rows]
    from collections import Counter
    print(f"\n汇总: 获得前弹弹乐付费 中位 ${st.median(pre):,.0f} / 合计 ${sum(pre):,.0f} · 窗口弹弹乐付费合计 ${sum(pin):,.0f} · 0 付费拿到 {sum(1 for v in pre if v == 0)} 人 · R 分布 {dict(Counter(r['r'] for r in rows))}")
