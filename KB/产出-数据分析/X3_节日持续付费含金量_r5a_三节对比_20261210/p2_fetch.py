"""P2 复刻验证取数：2026-01-05 起每周（周一 00:00 切，自然日）全部付费玩家 × 每日 × 形式 的付费。
节日包 = dim_iap.iap_type='混合-节日活动'；形式 = KB/方法论/tools/p2_festival_window_arpc.py 的 ACTIVITY + PACK 关键词表（先中先得，未命中=其他节日包）。
每人每周一行：s = 'd|形式|金额,...'（d=周内第几天 1-7；形式 '_' = 非节日包），避开 5 万行截断。→ p2_raw.json"""
import sys, json, os
from datetime import date, timedelta
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\KB\方法论\tools")
from _datain_api import execute_sql
import p2_festival_window_arpc as T
HERE = os.path.dirname(os.path.abspath(__file__))
n = "lower(d.iap_id_name)"; parts = []
for f, inc, exc in T.ACTIVITY + T.PACK:
    c = "(" + " OR ".join(f"{n} LIKE '%{k}%'" for k in inc) + ")"
    if exc: c += " AND NOT (" + " OR ".join(f"{n} LIKE '%{k}%'" for k in exc) + ")"
    parts.append(f"WHEN {c} THEN '{f}'")
FORM = "CASE WHEN d.iap_type <> '混合-节日活动' OR d.iap_type IS NULL THEN '_' " + " ".join(parts) + " ELSE '其他节日包' END"
out = {}; w0 = date(2026, 1, 5)
for i in range(0, 48, 2):
    a = w0 + timedelta(days=7 * i); b = a + timedelta(days=14)
    rows = execute_sql(f"""SELECT wk, uid, array_join(array_agg(cast(dd AS varchar) || '|' || fm || '|' || cast(amt AS varchar)), ',') s FROM (
        SELECT date_format(date_trunc('week', o.created_at), '%Y-%m-%d') wk, o.user_id uid, day_of_week(o.created_at) dd, {FORM} fm, round(sum(o.pay_price),2) amt
        FROM v1041.ods_user_order o LEFT JOIN v1041.dim_iap d ON o.iap_id = d.iap_id
        WHERE o.pay_status=1 AND o.partition_date BETWEEN '{a - timedelta(days=1)}' AND '{b + timedelta(days=1)}'
          AND o.created_at >= TIMESTAMP '{a} 00:00:00' AND o.created_at < TIMESTAMP '{b} 00:00:00' GROUP BY 1,2,3,4) t GROUP BY 1,2""", "TRINO_AWS")
    assert len(rows) < 50000, "截断"
    for r in rows: out.setdefault(r["wk"], {})[r["uid"]] = r["s"]
    print(a, len(rows))
json.dump(out, open(os.path.join(HERE, "p2_raw.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("weeks", len(out))
