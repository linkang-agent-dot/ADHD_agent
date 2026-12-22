"""X3 玩家 DLC（热更资源）拉取率。

用法: python x3_dlc_adoption.py --since "2026-10-16 15:46:00" --android 4627 --ios 3892
口径: ods_pb_client_application_log 的 GameBoot_UpdateResManifestAfter 事件，json_attrs.res_version = 当次启动用的资源号；
      按 deviceId 取最后一次启动的 res_version，>= 目标号算拉到。平台按 app_version 前缀：0.10.4xxx 安卓 / 0.10.3xxx iOS。
      res_version == 安装包号 = 没用上 DLC。DLC 第二次启动才生效（只启动 1 次的设备几乎都是旧号）。
范围: 全服、按设备（启动阶段没有 user_id）。时间是北京时间。
"""
import argparse, sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql

ap = argparse.ArgumentParser()
ap.add_argument("--since", required=True, help='北京时间，如 "2026-10-16 15:46:00"')
ap.add_argument("--android", type=int, required=True, help="安卓目标 DLC 号")
ap.add_argument("--ios", type=int, required=True, help="iOS 目标 DLC 号")
a = ap.parse_args()
part = a.since[:10]
NEW = f"((plat='ANDROID' AND rv>={a.android}) OR (plat='IOS' AND rv>={a.ios}))"
BASE = f"""SELECT json_extract_scalar(json_attrs,'$.deviceId') dev,
   CASE WHEN app_version LIKE '0.10.4%' THEN 'ANDROID' WHEN app_version LIKE '0.10.3%' THEN 'IOS' END plat,
   TRY_CAST(json_extract_scalar(json_attrs,'$.res_version') AS INTEGER) rv, created_at t
 FROM v1090.ods_pb_client_application_log
 WHERE partition_date>='{part}' AND event_name='GameBoot_UpdateResManifestAfter' AND created_at>=TIMESTAMP '{a.since}'"""

q1 = f"""WITH b AS ({BASE}), d AS (SELECT plat, dev, count(*) boots, max_by(rv,t) rv FROM b WHERE plat IS NOT NULL GROUP BY 1,2)
SELECT plat, count(*) devs, sum(CASE WHEN {NEW} THEN 1 ELSE 0 END) new_devs,
  sum(CASE WHEN boots=1 THEN 1 ELSE 0 END) one_boot, sum(CASE WHEN boots=1 AND {NEW} THEN 1 ELSE 0 END) one_boot_new
FROM d GROUP BY 1 ORDER BY 1"""
print("== 按设备最后一次启动（since %s）" % a.since)
for x in execute_sql(q1, "TRINO_HF"):
    print("%-8s 设备 %6d  新DLC %6d (%.1f%%)  只启动1次 %6d 其中新DLC %d" % (
        x["plat"], x["devs"], x["new_devs"], 100.0 * x["new_devs"] / max(x["devs"], 1), x["one_boot"], x["one_boot_new"]))

q2 = f"""WITH b AS ({BASE})
SELECT date_trunc('hour',t) h, count(distinct dev) devs, count(distinct CASE WHEN {NEW} THEN dev END) new_devs
FROM b WHERE plat IS NOT NULL GROUP BY 1 ORDER BY 1"""
print("\n== 每小时启动设备里新 DLC 占比")
for x in execute_sql(q2, "TRINO_HF"):
    print("%s  %5.1f%%  (%d 台)" % (x["h"][5:16], 100.0 * x["new_devs"] / max(x["devs"], 1), x["devs"]))

# 按付费等级：启动设备 → ClientBoot_OnLoginAck 取每人最后登录设备 → dl_user_rlevel_all_info（只收付费玩家，关联不上=非R，全服口径）
q3 = f"""WITH b AS ({BASE}), dv AS (SELECT dev, max_by(plat,t) plat, max_by(rv,t) rv FROM b WHERE plat IS NOT NULL GROUP BY 1),
lg AS (SELECT user_id, max_by(json_extract_scalar(json_attrs,'$.deviceId'), created_at) dev FROM v1090.ods_pb_client_application_log
  WHERE partition_date>='{part}' AND event_name='ClientBoot_OnLoginAck' AND created_at>=TIMESTAMP '{a.since}' GROUP BY 1),
u AS (SELECT lg.user_id, CASE WHEN (dv.plat='ANDROID' AND dv.rv>={a.android}) OR (dv.plat='IOS' AND dv.rv>={a.ios}) THEN 1 ELSE 0 END isnew FROM lg JOIN dv ON lg.dev=dv.dev),
rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090
  AND partition_date=(SELECT max(partition_date) FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090))
SELECT COALESCE(rl.rlevel,'非R') r, count(*) users, sum(isnew) new_users FROM u LEFT JOIN rl ON u.user_id=rl.user_id GROUP BY 1 ORDER BY users"""
print("\n== 按付费等级（玩家，全服）")
for x in execute_sql(q3, "TRINO_HF"):
    print("%-7s %6d 人  新DLC %6d (%.1f%%)" % (x["r"], x["users"], x["new_users"], 100.0 * x["new_users"] / max(x["users"], 1)))
