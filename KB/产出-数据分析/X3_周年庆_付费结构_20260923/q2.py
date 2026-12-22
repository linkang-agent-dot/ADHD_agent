import sys, json, importlib.util
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
src=open(spec.origin,encoding="utf-8").read().split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest","")
g={"__file__":spec.origin};exec(src,g)
exec(open(spec.origin,encoding="utf-8").read().split("def rl_join")[1].split("def query_by_r")[0].join(["def rl_join",""]) if False else "", g)
src2=open(spec.origin,encoding="utf-8").read()
blk="def rl_join"+src2.split("def rl_join")[1].split("def query_by_r")[0]
exec(blk,g)
SF=g["SERVER_FILTER"];REV=g["REV_EXPR"];RC=g["RCLASS"]
W="o.partition_date BETWEEN '2026-09-04' AND '2026-09-23' AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-09-23 08:00:00'"
ids=json.load(open("wl.json"))
inl=",".join(f"'{i}'" for i in ids)
asof="2026-09-03"
sql=f"""
SELECT o.iap_id, {RC} rb, round(sum({REV}),2) rev, count(*) orders, count(distinct o.user_id) buyers
FROM v1090.ods_user_order o
LEFT JOIN {g['rl_join'](asof)} rl ON o.user_id=rl.user_id
LEFT JOIN {g['ltv_join'](asof)} lt ON o.user_id=lt.user_id
WHERE o.pay_status=1 AND {W} {SF} AND o.iap_id IN ({inl})
GROUP BY 1,2
"""
a=execute_sql(sql,"TRINO_HF")
sql2=f"""
SELECT {RC} rb, round(sum({REV}),2) rev, count(distinct o.user_id) payers,
 count(distinct CASE WHEN o.iap_id IN ({inl}) THEN o.user_id END) fest_payers,
 round(sum(CASE WHEN o.iap_id IN ({inl}) THEN {REV} ELSE 0 END),2) fest_rev
FROM v1090.ods_user_order o
LEFT JOIN {g['rl_join'](asof)} rl ON o.user_id=rl.user_id
LEFT JOIN {g['ltv_join'](asof)} lt ON o.user_id=lt.user_id
WHERE o.pay_status=1 AND {W} {SF}
GROUP BY 1
"""
b=execute_sql(sql2,"TRINO_HF")
# per-user festival spend distribution (for price-depth)
sql3=f"""
SELECT o.user_id, {RC} rb, round(sum({REV}),2) rev
FROM v1090.ods_user_order o
LEFT JOIN {g['rl_join'](asof)} rl ON o.user_id=rl.user_id
LEFT JOIN {g['ltv_join'](asof)} lt ON o.user_id=lt.user_id
WHERE o.pay_status=1 AND {W} {SF} AND o.iap_id IN ({inl})
GROUP BY 1,2
"""
c=execute_sql(sql3,"TRINO_HF")
json.dump({"iap_r":a,"r_tot":b,"user":c},open("q2.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
print(len(a),len(b),len(c))
