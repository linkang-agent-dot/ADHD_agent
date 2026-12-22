"""X3 单个玩家的 DLC（热更资源）历史：查「活动消失 / 界面变回旧版 / 已修好的 BUG 又出现」是不是 DLC 回退了。

用法: python x3_player_dlc_history.py <user_id> [--since 2026-10-05]
口径: 先用 ClientBoot_OnLoginAck（有 user_id）找这个玩家登录过的所有 deviceId，
      再列这些设备每次启动的 GameBoot_UpdateResManifestAfter.res_version（=当次启动用的资源号）。
      res_version == 安装包号（app_version 第三段）= 这次启动没用上 DLC，跑的是母包资源。
      iOS 重装后 deviceId 会变，所以按玩家反查设备，不能只盯一个 deviceId。
2026-10-22 CS 实证（2553467@2630「万圣节活动消失」）：同一设备 10-20 20:03 还是 3898，
      20:38 起换了 3 个新 deviceId（玩家点「修复」+重装）全部是 3849 母包；10-21 23:04 拿到 3898 一次，3 分钟后下一次启动又落回 3849。
"""
import argparse, sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql

ap = argparse.ArgumentParser()
ap.add_argument("user_id")
ap.add_argument("--since", default="2026-10-05", help="分区起始日 YYYY-MM-DD")
a = ap.parse_args()
q = f"""WITH lg AS (SELECT DISTINCT json_extract_scalar(json_attrs,'$.deviceId') dev FROM v1090.ods_pb_client_application_log
 WHERE partition_date>='{a.since}' AND event_name='ClientBoot_OnLoginAck' AND user_id='{a.user_id}')
SELECT a.created_at t, a.app_version, json_extract_scalar(a.json_attrs,'$.res_version') rv, json_extract_scalar(a.json_attrs,'$.deviceId') dev
FROM v1090.ods_pb_client_application_log a JOIN lg ON json_extract_scalar(a.json_attrs,'$.deviceId')=lg.dev
WHERE a.partition_date>='{a.since}' AND a.event_name='GameBoot_UpdateResManifestAfter' ORDER BY 1"""
prev = None
for x in execute_sql(q, "TRINO_HF"):
    base = (x["app_version"] or "").split(".")[-1]
    flag = "  ← 母包(没用上DLC)" if x["rv"] == base else ""
    if prev and x["rv"] and prev.isdigit() and x["rv"].isdigit() and int(x["rv"]) < int(prev):
        flag += "  ⚠回退"
    print(x["t"][:19], x["app_version"], x["rv"], x["dev"][:8] + flag)
    prev = x["rv"]
