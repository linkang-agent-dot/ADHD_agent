"""活动参与口径（判活动有没有开出来、开在哪几天、几个服）：ods_user_activity.attribute1 的 activityCfgID。☠ 参与≈窗口内登录，不当渗透。写 gt.json 的 actv_part。
活动 ID 清单 = actv_ids.json（73b89b2822c ActvOnline 里名字含 黑五/感恩/港湾之夜/黑金 的行 + 3735 三期 / 钓鱼 / 老虎机 / 双倍券 手补）。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_blackfriday_daily as m
OUT = sys.argv[1]
ids = [int(x) for x in json.load(open(os.path.join(OUT, "actv_ids.json")))]
sv = m.SERVER_FILTER.replace("o.server_id", "server_id")
rows = m.query(f"""SELECT TRY_CAST(json_extract_scalar(attribute1,'$.activityCfgID') AS bigint) cfg, count(distinct user_id) u, count(distinct server_id) s,
 min(created_at) f, max(created_at) l
FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-11-05' AND '2026-12-08' {sv}
 AND TRY_CAST(json_extract_scalar(attribute1,'$.activityCfgID') AS bigint) IN ({",".join(map(str, ids))}) GROUP BY 1 ORDER BY 1""", 500)
gtp = os.path.join(OUT, "gt.json"); gt = json.load(open(gtp, encoding="utf-8")); gt["actv_part"] = rows
gt["actv_missing"] = [i for i in ids if i not in {r["cfg"] for r in rows}]
json.dump(gt, open(gtp, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for r in rows: print(r["cfg"], r["u"], r["s"], str(r["f"])[5:16], str(r["l"])[5:16])
print("missing", gt["actv_missing"])
