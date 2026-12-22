import sys, json, importlib.util
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
s=open(spec.origin,encoding="utf-8").read()
g={"__file__":spec.origin};exec(s.split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest",""),g)
exec("def rl_join"+s.split("def rl_join")[1].split("def query_by_r")[0],g)
RC=g["RCLASS"].replace("o.","a."); SV=g["_ANNIV_SERVERS"]
IDS={"5304311":"至尊·鎏金纪年高级皮(凌霜)","5304312":"至尊组件·鎏金头像框","5304313":"至尊组件·鎏金头衔","5304314":"鎏金耳语信物","5304315":"鎏金亲昵信物",
"5301411":"至尊·盛宴礼服高级皮(柳柳)","5301412":"至尊组件·盛宴头像框","5301413":"至尊组件·盛宴头衔","5301414":"蓝晶耳语信物","5301415":"蓝晶亲昵信物",
"5304302":"传说·鎏金纪年·凌霜","53014":"传说·盛宴礼服·柳柳","53036":"返场·月影华裳·霍普金斯","1232":"月影耳语信物","1233":"月影亲昵信物","1230":"万能互动信物",
"5301703":"$99.99·海盗船长·赛米拉","5303303":"黑潮舰长·玛琳娜","81157":"主城·星辉蛋糕城(二周年)","81111":"主城·周年庆典(1周年返场)",
"15091":"行军·天际彩飨(永久)","15092":"行军·天际彩飨(7d)","15093":"航迹·庆典航迹","15166":"航迹·黑帆3d","15167":"航迹·黑帆7d","15168":"航迹·黑帆15d","15169":"航迹·黑帆30d","15170":"航迹·黑帆永久",
"152030":"装饰·2周年典藏横梁","151104":"家具·周年垂钓台","82012":"头衔·星辉璀璨冠","82013":"头衔·盛宴璀璨冠"}
inl=",".join(f"'Item_{i}'" for i in IDS)
W="a.partition_date BETWEEN '2026-09-04' AND '2026-09-23'"
r=execute_sql(f"""SELECT a.asset_id, a.reason_id, a.reason_sub_id, {RC} rb, count(*) tx, count(distinct a.user_id) u, sum(a.change_count) amt
FROM v1090.ods_user_asset a
LEFT JOIN {g['rl_join']('2026-09-03')} rl ON a.user_id=rl.user_id
LEFT JOIN {g['ltv_join']('2026-09-03')} lt ON a.user_id=lt.user_id
WHERE {W} AND a.change_type='1' AND a.asset_id IN ({inl}) AND TRY_CAST(a.server_id AS INTEGER) IN ({SV})
GROUP BY 1,2,3,4""","TRINO_HF")
json.dump({"rows":r,"ids":IDS},open("q5_skin.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
import collections as C
agg=C.defaultdict(lambda:C.defaultdict(lambda:C.Counter()))
for x in r:
    agg[x["asset_id"]][(x["reason_id"],x["reason_sub_id"])][x["rb"]]+=int(x["u"])
L=[]
for i,n in IDS.items():
    a=agg.get("Item_"+i)
    if not a: L.append(f"\n{i} {n}: 0"); continue
    tot=C.Counter()
    for v in a.values(): tot.update(v)
    L.append(f"\n{i} {n}: 合计(人·渠道) {dict(tot)}")
    for k,v in sorted(a.items(),key=lambda kv:-sum(kv[1].values()))[:6]:
        L.append(f"   {k}: {dict(v)}")
open("q5_out.txt","w",encoding="utf-8").write("\n".join(L))
print(len(r))
