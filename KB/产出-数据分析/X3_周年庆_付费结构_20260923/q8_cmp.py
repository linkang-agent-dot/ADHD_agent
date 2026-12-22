import sys, json, importlib.util
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
s=open(spec.origin,encoding="utf-8").read()
g={"__file__":spec.origin};exec(s.split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest",""),g)
exec("def rl_join"+s.split("def rl_join")[1].split("def query_by_r")[0],g)
RC=g["RCLASS"]; RCa=RC.replace("o.","a.")
cards="'Item_180084','Item_180088','Item_180089','Item_180090','Item_180085'"
out={}
# 1) 每张卡：窗口、服数、渠道
out["span"]=execute_sql(f"""SELECT a.asset_id, min(a.partition_date) d0, max(a.partition_date) d1, count(distinct a.server_id) srv,
 count(distinct a.user_id) holders, sum(a.change_count) cards
FROM v1090.ods_user_asset a WHERE a.partition_date BETWEEN '2026-07-20' AND '2026-09-23' AND a.change_type='1' AND a.asset_id IN ({cards}) GROUP BY 1""","TRINO_HF")
out["chan"]=execute_sql(f"""SELECT a.asset_id, a.reason_id, CASE WHEN a.reason_id='buy_gift' THEN a.reason_sub_id ELSE split_part(a.reason_sub_id,'_',1) END sub,
 count(distinct a.user_id) u, sum(a.change_count) n
FROM v1090.ods_user_asset a WHERE a.partition_date BETWEEN '2026-07-20' AND '2026-09-23' AND a.change_type='1' AND a.asset_id IN ({cards}) GROUP BY 1,2,3""","TRINO_HF")
# 2) 每人张数（按 R，R 快照取 2026-07-30 统一口径近似）
out["user"]=execute_sql(f"""SELECT a.asset_id, a.user_id, {RCa} rb, sum(a.change_count) n, sum(CASE WHEN a.reason_id='buy_gift' THEN a.change_count ELSE 0 END) n_pay
FROM v1090.ods_user_asset a
LEFT JOIN {g['rl_join']('2026-07-30')} rl ON a.user_id=rl.user_id
LEFT JOIN {g['ltv_join']('2026-07-30')} lt ON a.user_id=lt.user_id
WHERE a.partition_date BETWEEN '2026-07-20' AND '2026-09-23' AND a.change_type='1' AND a.asset_id IN ({cards}) GROUP BY 1,2,3""","TRINO_HF")
# 3) 成就礼包付费（三期）
packs={"马戏106":[str(i) for i in range(2801012,2801023)],"尼罗110":[str(i) for i in range(2808012,2808023)],
       "周年W1_108":[str(i) for i in range(2801030,2801036)],"周年W2_107":[str(i) for i in range(2801041,2801047)]}
ids=",".join(f"'{i}'" for v in packs.values() for i in v)
out["pay"]=execute_sql(f"""SELECT o.iap_id, {RC} rb, min(o.partition_date) d0, max(o.partition_date) d1, count(distinct o.server_id) srv,
 round(sum({g['REV_EXPR']}),0) rev, count(*) n, count(distinct o.user_id) u
FROM v1090.ods_user_order o
LEFT JOIN {g['rl_join']('2026-07-30')} rl ON o.user_id=rl.user_id
LEFT JOIN {g['ltv_join']('2026-07-30')} lt ON o.user_id=lt.user_id
WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-07-20' AND '2026-09-23' AND o.iap_id IN ({ids}) GROUP BY 1,2""","TRINO_HF")
out["packs"]=packs
json.dump(out,open("q8_cmp.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
print({k:len(v) for k,v in out.items()})
