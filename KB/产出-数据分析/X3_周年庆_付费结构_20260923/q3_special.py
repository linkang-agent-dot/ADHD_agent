import sys, json, importlib.util
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
s=open(spec.origin,encoding="utf-8").read()
g={"__file__":spec.origin};exec(s.split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest",""),g)
exec("def rl_join"+s.split("def rl_join")[1].split("def query_by_r")[0],g)
SF=g["SERVER_FILTER"];REV=g["REV_EXPR"];RC=g["RCLASS"]
W="o.partition_date BETWEEN '2026-09-04' AND '2026-09-23' AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-09-23 08:00:00'"
chains={"开箱711":["211110","211112","211114","211116","211118","211120"],
        "弹珠855":["231602","231604","231606","231608","231610","231612"],
        "罗盘463":["207104","207106","207108","207110","207112","207130"]}
ids=[i for v in chains.values() for i in v]
inl=",".join(f"'{i}'" for i in ids)
UD="date_format(o.created_at - INTERVAL '8' HOUR, '%Y-%m-%d')"
a=execute_sql(f"""SELECT {UD} d, o.iap_id, round(sum({REV}),0) rev, count(*) n, count(distinct o.user_id) u
FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {W} {SF} AND o.iap_id IN ({inl}) GROUP BY 1,2""","TRINO_HF")
fs=execute_sql(f"""SELECT o.iap_id, min(o.created_at - INTERVAL '8' HOUR) first_utc FROM v1090.ods_user_order o
WHERE o.pay_status=1 AND o.partition_date>='2026-09-04' AND o.iap_id IN ('211120','231612','207130') GROUP BY 1""","TRINO_HF")
# per user per chain: before/after deep buyers
b=execute_sql(f"""SELECT o.user_id, {RC} rb, o.iap_id, {UD} d, count(*) n, round(sum({REV}),0) rev
FROM v1090.ods_user_order o
LEFT JOIN {g['rl_join']('2026-09-03')} rl ON o.user_id=rl.user_id
LEFT JOIN {g['ltv_join']('2026-09-03')} lt ON o.user_id=lt.user_id
WHERE o.pay_status=1 AND {W} {SF} AND o.iap_id IN ({inl}) GROUP BY 1,2,3,4""","TRINO_HF")
json.dump({"daily":a,"first":fs,"user":b,"chains":chains},open("q3_special.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
print(len(a),len(b),fs)
