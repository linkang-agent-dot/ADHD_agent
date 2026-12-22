import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
def L(a): return ",".join(f"'{i}'" for i in a)
parts={"BP":["208561","208562"],"直售连锁":[str(i) for i in range(208501,208508)],"成就礼包":[str(i) for i in range(208511,208526)],
       "储蓄罐":["208531","208532","208533"],"锚点+宝箱":["13701","13702","13703","13704","13705","2108501"]}
allids=sum(parts.values(),[])
part_case="CASE "+" ".join(f"WHEN o.iap_id IN ({L(v)}) THEN '{k}'" for k,v in parts.items())+" END"
utcd="date_format(o.created_at - INTERVAL '8' HOUR, '%Y-%m-%d')"
win=f"o.partition_date BETWEEN '2026-09-27' AND '2026-10-06' AND {utcd} BETWEEN '2026-09-28' AND '2026-10-04'"
per=f"CASE WHEN {utcd} <= '2026-10-01' THEN '节内' ELSE '节后' END"
asof='2026-09-27'
base=f"FROM v1090.ods_user_order o LEFT JOIN {m.rl_join(asof)} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join(asof)} lt ON o.user_id=lt.user_id WHERE o.pay_status=1 AND {win} {m.SERVER_FILTER}"
inner=f"SELECT {m.RCLASS} rb, {per} per, {part_case} part, o.user_id uid, {m.REV_EXPR} r, (o.iap_id IN ({L(allids)})) isdig FROM v1090.ods_user_order o LEFT JOIN {m.rl_join(asof)} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join(asof)} lt ON o.user_id=lt.user_id WHERE o.pay_status=1 AND {win} {m.SERVER_FILTER}"
def agg(keys, dig=True):
    w="WHERE isdig" if dig else ""
    return f"SELECT {','.join(keys)}, count(distinct uid) u, round(sum(r),0) rev FROM ({inner}) t {w} GROUP BY ROLLUP({','.join(keys)})"
q1=agg(["rb","per","part"]); q2=agg(["rb","per"],False); q3=agg(["rb","per"]); q4=agg(["rb","part"])
out={k:m.query(q) for k,q in [("detail",q1),("payers",q2),("dig",q3),("rbpart",q4)]}
json.dump(out,open(sys.argv[1]+"/r.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
print("ok",{k:len(v) for k,v in out.items()})
