"""Explicit target LEFT JOIN: absence is checked, never inferred from a short result."""
import json
from pathlib import Path
from query_current import query, BASE

ROOT=Path(__file__).resolve().parent
gt=json.loads((ROOT/'ground_truth.json').read_text(encoding='utf-8'))
values=','.join("('"+x['id']+"')" for x in gt['catalog'])
sql=f"""WITH target(iap_id) AS (VALUES {values}), wins(window) AS (VALUES ('30d'),('7d')),
src AS ({BASE}), w AS (
SELECT '30d' window,* FROM src UNION ALL
SELECT '7d' window,* FROM src WHERE partition_date>='2026-11-02'),
a AS (SELECT window,iap_id,count(*) orders,count(distinct user_id) buyers,
round(sum(pay_price),2) gmv FROM w GROUP BY 1,2)
SELECT wins.window,t.iap_id,coalesce(a.orders,0) orders,coalesce(a.buyers,0) buyers,
coalesce(a.gmv,0) gmv FROM target t CROSS JOIN wins
LEFT JOIN a ON a.iap_id=t.iap_id AND a.window=wins.window ORDER BY 1,2"""
query('catalog_audit',sql)
