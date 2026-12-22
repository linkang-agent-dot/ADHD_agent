"""X3 线上玩家实际在用哪些 DLC 号（每小时按平台列 res_version 分布 Top4）。
用途: Jenkins 构建了某 DLC ≠ 已推给玩家（dev 分支构建不上线）；先用它看哪个号真在线上出现，再交给 x3_dlc_adoption.py 算拉取率。
用法: python x3_dlc_live_versions.py --since "2026-10-26 12:00:00"
口径同 x3_dlc_adoption.py：GameBoot_UpdateResManifestAfter.res_version；res_version==安装包号=没用上 DLC。
"""
import argparse, sys
from collections import defaultdict
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql

ap = argparse.ArgumentParser()
ap.add_argument("--since", required=True, help='北京时间，如 "2026-10-26 12:00:00"')
a = ap.parse_args()
q = f"""WITH b AS (SELECT json_extract_scalar(json_attrs,'$.deviceId') dev,
   CASE WHEN app_version LIKE '0.10.4%' THEN 'ANDROID' WHEN app_version LIKE '0.10.3%' THEN 'IOS' END plat,
   json_extract_scalar(json_attrs,'$.res_version') rv, created_at t
 FROM v1090.ods_pb_client_application_log
 WHERE partition_date>='{a.since[:10]}' AND event_name='GameBoot_UpdateResManifestAfter' AND created_at>=TIMESTAMP '{a.since}')
SELECT plat, date_trunc('hour',t) h, rv, count(distinct dev) n FROM b WHERE plat IS NOT NULL GROUP BY 1,2,3"""
d = defaultdict(list)
for x in execute_sql(q, "TRINO_HF"):
    d[(x["plat"], x["h"][5:13])].append((x["rv"], x["n"]))
for k in sorted(d):
    tot = sum(n for _, n in d[k]); top = sorted(d[k], key=lambda z: -z[1])[:4]
    print(k[0], k[1], tot, " ".join(f"{r}:{n}" for r, n in top))
