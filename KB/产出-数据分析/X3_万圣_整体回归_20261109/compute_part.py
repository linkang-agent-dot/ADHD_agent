"""活动参与口径（判活动有没有开出来、开在哪几天、几个服）：ods_user_activity.attribute1 的 activityCfgID。☠ 参与≈窗口内登录，不当渗透。写 gt.json 的 actv_part。"""
import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
ids = [101041, 102262, 101352, 100614, 103907, 103012, 105016, 10071707, 101045, 105608, 109301, 109302, 103013, 100651, 101042, 108204, 100650, 103909,
       103014, 101411, 101043, 101044, 101046, 106910, 101410, 100661, 100660, 102811, 102263, 102812, 102264, 102813, 102265, 102814, 102266, 106109, 106110,
       100646, 100647, 100648, 100649, 101353, 101354, 101355, 101356, 101837, 101838, 101839, 101840, 103908]
sv = m.SERVER_FILTER.replace("o.server_id", "server_id")
rows = m.query(f"""SELECT TRY_CAST(json_extract_scalar(attribute1,'$.activityCfgID') AS bigint) cfg, count(distinct user_id) u, count(distinct server_id) s,
 min(created_at) f, max(created_at) l
FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-10-15' AND '2026-11-08' {sv}
 AND TRY_CAST(json_extract_scalar(attribute1,'$.activityCfgID') AS bigint) IN ({",".join(map(str, ids))}) GROUP BY 1 ORDER BY 1""", 500)
gtp = sys.argv[1] + "/gt.json"; gt = json.load(open(gtp, encoding="utf-8")); gt["actv_part"] = rows
gt["actv_missing"] = [i for i in ids if i not in {r["cfg"] for r in rows}]
json.dump(gt, open(gtp, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for r in rows: print(r["cfg"], r["u"], r["s"], str(r["f"])[5:16], str(r["l"])[5:16])
print("missing", gt["actv_missing"])
