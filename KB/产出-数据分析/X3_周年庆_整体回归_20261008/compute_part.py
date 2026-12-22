"""活动参与口径：ods_user_activity.attribute1 的 activityCfgID → 每个周年活动的参与人数/服数/首末时间，追加 gt.json 的 actv_part。"""
import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
ids=[101030,101031,101032,101033,101035,101037,101038,101346,101347,101408,101409,102257,102258,102259,102260,102261,102270,102805,102806,102807,102809,102995,102996,102997,102998,103103,103104,105015,105607,106105,108202,108203,108501,109102,100601,100602,100701,100702,10071705,101833,101834,101835,101836,103902,103903]
sv=m.SERVER_FILTER.replace("o.server_id","server_id")
q=f"""SELECT TRY_CAST(json_extract_scalar(attribute1,'$.activityCfgID') AS bigint) cfg, count(distinct user_id) u, count(distinct server_id) s,
 min(created_at) f, max(created_at) l
FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-09-03' AND '2026-10-06' {sv}
 AND TRY_CAST(json_extract_scalar(attribute1,'$.activityCfgID') AS bigint) IN ({",".join(map(str,ids))}) GROUP BY 1 ORDER BY 1"""
rows=m.query(q,500)
gtp=sys.argv[1]+"/gt.json"; gt=json.load(open(gtp,encoding="utf-8")); gt["actv_part"]=rows; json.dump(gt,open(gtp,"w",encoding="utf-8"),ensure_ascii=False,indent=1,default=str)
for r in rows: print(r['cfg'],r['u'],r['s'],str(r['f'])[5:16],str(r['l'])[5:16])
print('missing',[i for i in ids if i not in {r['cfg'] for r in rows}])
