import sys, json, importlib.util
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
s=open(spec.origin,encoding="utf-8").read()
g={"__file__":spec.origin};exec(s.split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest",""),g)
exec("def rl_join"+s.split("def rl_join")[1].split("def query_by_r")[0],g)
RC=g["RCLASS"].replace("o.","a."); SV=g["_ANNIV_SERVERS"]
IDS={"52003":"万能传奇信物","52002":"万能史诗信物","19003":"传奇技能书","19002":"史诗技能书","19006":"传奇副技能书","19005":"史诗副技能书",
"166004":"传奇英雄装备宝箱","166006":"幸运英雄装备宝箱","160110":"诅咒的龙骸","55000":"通用技能碎片","55101":"神秘金属",
"180090":"纪念卡·月下定心(W1)","180085":"纪念卡·星海私宴(W2)","180087":"纪念卡·周年私誓(W3)","180091":"纪念卡·黑潮旗舰(W4)"}
inl=",".join(f"'Item_{i}'" for i in IDS)
def q(a,b):
    return execute_sql(f"""SELECT a.asset_id, a.reason_id, CASE WHEN a.reason_id='buy_gift' THEN a.reason_sub_id ELSE split_part(a.reason_sub_id,'_',1) END sub,
 {RC} rb, count(distinct a.user_id) u, sum(a.change_count) amt
FROM v1090.ods_user_asset a
LEFT JOIN {g['rl_join']('2026-09-03')} rl ON a.user_id=rl.user_id
LEFT JOIN {g['ltv_join']('2026-09-03')} lt ON a.user_id=lt.user_id
WHERE a.partition_date BETWEEN '{a}' AND '{b}' AND a.change_type='1' AND a.asset_id IN ({inl}) AND TRY_CAST(a.server_id AS INTEGER) IN ({SV})
GROUP BY 1,2,3,4""","TRINO_HF")
out={"anniv":q("2026-09-04","2026-09-22"),"base":q("2026-08-15","2026-09-02"),"ids":IDS}
json.dump(out,open("q7_grow.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
print(len(out["anniv"]),len(out["base"]))
