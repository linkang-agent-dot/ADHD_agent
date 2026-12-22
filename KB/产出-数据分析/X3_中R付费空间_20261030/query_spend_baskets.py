"""Current/anniversary equal-length windows, middle/large R GMV and baskets.

Keep transaction price, product and buyer together so penetration, overlap and
GMV contribution can all be recomputed without treating order count as buyers.
"""
import ast
import concurrent.futures
import json
from pathlib import Path
from query_current_coverage import query, OUT

prior = Path(r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
tree = ast.parse(prior.read_text(encoding="utf-8"))
SERVERS = None
for node in tree.body:
    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "_ANNIV_SERVERS" for t in node.targets):
        SERVERS = ast.literal_eval(node.value)
assert SERVERS and len(SERVERS.split(",")) == 96


def ctes(start, end, baseline):
    return f"""WITH snapshot_day AS (
      SELECT max(partition_date) d FROM iceberg.v1090.dl_user_rlevel_all_info
      WHERE partition_date <= '{baseline}'
    ), rl AS (
      SELECT user_id, max(CASE rlevel WHEN 'zhongR' THEN '中R' WHEN 'daR' THEN '大R'
        WHEN 'chaoR' THEN '超R' WHEN 'xiaoR' THEN '小R' ELSE '非R' END) rb
      FROM iceberg.v1090.dl_user_rlevel_all_info
      WHERE partition_date=(SELECT d FROM snapshot_day) GROUP BY user_id
    ), lt AS (
      SELECT user_id, sum(CASE WHEN currency_type='usd' THEN actual_charge ELSE pay_price END) ltv
      FROM iceberg.v1090.ods_user_order WHERE pay_status=1 AND partition_date<='{baseline}' GROUP BY user_id
    ), levels AS (
      SELECT coalesce(rl.user_id,lt.user_id) user_id, coalesce(rl.rb,
        CASE WHEN lt.ltv>=1500 THEN '超R' WHEN lt.ltv>=500 THEN '大R'
          WHEN lt.ltv>=50 THEN '中R' WHEN lt.ltv>0 THEN '小R' ELSE '非R' END) rb,
        CASE WHEN rl.user_id IS NULL THEN 'ltv_fallback' ELSE 'snapshot' END level_source
      FROM rl FULL OUTER JOIN lt ON rl.user_id=lt.user_id
    ), purchases AS (
      SELECT o.*, l.rb,l.level_source,
        CASE WHEN try_cast(o.server_id AS integer) IN ({SERVERS}) THEN 'legacy96' ELSE 'other' END server_scope
      FROM iceberg.v1090.ods_user_order o JOIN levels l ON o.user_id=l.user_id
      WHERE o.partition_date BETWEEN '{start}' AND '{end}'
        AND o.created_at>=TIMESTAMP '{start} 08:00:00' AND o.created_at<TIMESTAMP '{end} 08:00:00'
        AND o.pay_status=1 AND o.actual_charge>0 AND l.rb IN ('中R','大R')
    )"""


def jobs():
    out = {"iap_dictionary": "SELECT iap_id,iap_id_name,iap_price,iap_type,iap_type2,iap_type3,iap_type4,iap_type5,iap_type6 FROM iceberg.v1090.dim_iap"}
    for label,start,end,base in [
        ("anniv28", "2026-09-04", "2026-10-02", "2026-09-03"),
        ("current28", "2026-10-02", "2026-10-30", "2026-10-01"),
    ]:
        head = ctes(start,end,base)
        out[label+"_baskets"] = head + """ SELECT rb,level_source,user_id,server_scope,iap_id,
          round(pay_price,2) price,count(*) orders,round(sum(pay_price),2) gmv
          FROM purchases GROUP BY 1,2,3,4,5,6"""
        out[label+"_active"] = head + f""" SELECT l.rb,l.level_source,
          CASE WHEN try_cast(o.server_id AS integer) IN ({SERVERS}) THEN 'legacy96' ELSE 'other' END server_scope,
          count(distinct o.user_id) active_users
          FROM iceberg.v1090.ods_user_login o JOIN levels l ON o.user_id=l.user_id
          WHERE o.partition_date BETWEEN '{start}' AND '{end}'
            AND o.created_at>=TIMESTAMP '{start} 08:00:00' AND o.created_at<TIMESTAMP '{end} 08:00:00'
            AND l.rb IN ('中R','大R') GROUP BY 1,2,3"""
    return out


if __name__ == "__main__":
    queries = jobs()
    (OUT/"analysis_scope.json").write_text(json.dumps({
        "goal":"中大R的GMV贡献区间、现有付费点渗透与复购，为两个49.99内容评估依据",
        "windows_utc_exclusive_end":{"anniv28":["2026-09-04","2026-10-02"],"current28":["2026-10-02","2026-10-30"]},
        "r_class":"pre-window official snapshot; missing users use original report lifetime-spend fallback",
        "revenue":"pay_price; pay_status=1; actual_charge>0",
        "scopes":["all production servers","fixed original 96 servers sensitivity check"],
        "interpretation_limit":"Observed spend and purchase coverage, not residual wallet or causal incremental lift",
    },ensure_ascii=False,indent=2),encoding="utf-8")
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        pending={pool.submit(query,k,v):k for k,v in queries.items()}
        errors=[]
        for future in concurrent.futures.as_completed(pending):
            try: future.result()
            except Exception as e: errors.append({"query":pending[future],"error":str(e)})
        if errors:
            (OUT/"basket_errors.json").write_text(json.dumps(errors,ensure_ascii=False,indent=2),encoding="utf-8")
            raise RuntimeError(str(errors))
