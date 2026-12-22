import sys, json, importlib.util
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
s=open(spec.origin,encoding="utf-8").read()
g={"__file__":spec.origin};exec(s.split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest",""),g)
exec("def rl_join"+s.split("def rl_join")[1].split("def query_by_r")[0],g)
RC=g["RCLASS"]; RCa=RC.replace("o.","a.")
cards="'Item_180084','Item_180088','Item_180089','Item_180090','Item_180085'"
out=json.load(open("q8_cmp.json",encoding="utf-8"))
# 1) 每张卡：窗口、服数、渠道
_skip=(lambda *a,**k:None)
if False: out["span"]=execute_sql(f"""SELECT a.asset_id, min(a.partition_date) d0, max(a.partition_date) d1, count(distinct a.server_id) srv,
 count(distinct a.user_id) holders, sum(a.change_count) cards
FROM v1090.ods_user_asset a WHERE a.partition_date BETWEEN '2026-07-20' AND '2026-09-23' AND a.change_type='1' AND a.asset_id IN ({cards}) GROUP BY 1""","TRINO_HF")
if False: out["chan"]=execute_sql(f"""SELECT a.asset_id, a.reason_id, CASE WHEN a.reason_id='buy_gift' THEN a.reason_sub_id ELSE split_part(a.reason_sub_id,'_',1) END sub,
 count(distinct a.user_id) u, sum(a.change_count) n
FROM v1090.ods_user_asset a WHERE a.partition_date BETWEEN '2026-07-20' AND '2026-09-23' AND a.change_type='1' AND a.asset_id IN ({cards}) GROUP BY 1,2,3""","TRINO_HF")

ASOF={"Item_180084":"2026-07-30","Item_180088":"2026-08-19","Item_180089":"2026-08-19","Item_180090":"2026-09-03","Item_180085":"2026-09-03"}
users=[]
for a,asof in ASOF.items():
    users+=execute_sql(f"""SELECT a.asset_id, a.user_id, {RCa} rb, sum(a.change_count) n, sum(CASE WHEN a.reason_id='buy_gift' THEN a.change_count ELSE 0 END) n_pay
FROM v1090.ods_user_asset a
LEFT JOIN {g['rl_join'](asof)} rl ON a.user_id=rl.user_id
LEFT JOIN {g['ltv_join'](asof)} lt ON a.user_id=lt.user_id
WHERE a.partition_date BETWEEN '2026-07-20' AND '2026-09-23' AND a.change_type='1' AND a.asset_id='{a}' GROUP BY 1,2,3""","TRINO_HF")
out["user"]=users
packs={"马戏106":([str(i) for i in range(2801012,2801023)],"2026-07-30"),"尼罗110":([str(i) for i in range(2808012,2808023)],"2026-08-19"),
       "周年W1_108":([str(i) for i in range(2801030,2801036)],"2026-09-03"),"周年W2_107":([str(i) for i in range(2801041,2801047)],"2026-09-03")}
pay=[]
for k,(ids,asof) in packs.items():
    inl=",".join(f"'{i}'" for i in ids)
    pay+=execute_sql(f"""SELECT o.iap_id, {RC} rb, min(o.partition_date) d0, max(o.partition_date) d1, count(distinct o.server_id) srv,
 round(sum({g['REV_EXPR']}),0) rev, count(*) n, count(distinct o.user_id) u
FROM v1090.ods_user_order o
LEFT JOIN {g['rl_join'](asof)} rl ON o.user_id=rl.user_id
LEFT JOIN {g['ltv_join'](asof)} lt ON o.user_id=lt.user_id
WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-07-20' AND '2026-09-23' AND o.iap_id IN ({inl}) GROUP BY 1,2""","TRINO_HF")
out["pay"]=pay; out["packs"]={k:v[0] for k,v in packs.items()}
# 各卡服段的总付费人数（分母）
den=[]
for a,asof in ASOF.items():
    den+=execute_sql(f"""WITH sv AS (SELECT DISTINCT server_id FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-07-20' AND '2026-09-23' AND change_type='1' AND asset_id='{a}'),
w AS (SELECT min(partition_date) d0, max(partition_date) d1 FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-07-20' AND '2026-09-23' AND change_type='1' AND asset_id='{a}')
SELECT '{a}' asset_id, {RC} rb, count(distinct o.user_id) payers
FROM v1090.ods_user_order o
LEFT JOIN {g['rl_join'](asof)} rl ON o.user_id=rl.user_id
LEFT JOIN {g['ltv_join'](asof)} lt ON o.user_id=lt.user_id
WHERE o.pay_status=1 AND o.server_id IN (SELECT server_id FROM sv) AND o.partition_date BETWEEN (SELECT d0 FROM w) AND (SELECT d1 FROM w) GROUP BY 1,2""","TRINO_HF")
out["den"]=den
json.dump(out,open("q8_cmp.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
print(len(users),len(pay),len(den))
