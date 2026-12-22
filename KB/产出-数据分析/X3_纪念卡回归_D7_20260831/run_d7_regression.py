#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复跑 X3 纪念卡 D7 回归并输出可复核 CSV。"""

from __future__ import annotations

import csv
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
TOOL_DIR = Path(r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
sys.path.insert(0, str(TOOL_DIR))

from _datain_api import execute_sql  # noqa: E402


DATASOURCE = "TRINO_HF"
CUTOFF_TS = "2026-08-28 08:00:00"
POST_START = "2026-08-21"
POST_END = "2026-08-27"


VOYAGE_OLD = [
    ("2520", "2026-08-01 08:00:00", "2026-07-31"),
    ("2530", "2026-08-01 08:00:00", "2026-07-31"),
    ("2540", "2026-08-03 08:00:00", "2026-08-02"),
    ("2550", "2026-08-03 08:00:00", "2026-08-02"),
    ("2560", "2026-08-05 08:00:00", "2026-08-04"),
    ("2570", "2026-08-05 08:00:00", "2026-08-04"),
    ("2580", "2026-08-07 08:00:00", "2026-08-06"),
    ("2590", "2026-08-07 08:00:00", "2026-08-06"),
    ("2600", "2026-08-09 08:00:00", "2026-08-08"),
    ("2610", "2026-08-09 08:00:00", "2026-08-08"),
    ("2620", "2026-08-11 08:00:00", "2026-08-10"),
    ("2630", "2026-08-11 08:00:00", "2026-08-10"),
    ("2640", "2026-08-13 08:00:00", "2026-08-12"),
    ("2650", "2026-08-13 08:00:00", "2026-08-12"),
    ("2660", "2026-08-15 08:00:00", "2026-08-14"),
    ("2670", "2026-08-15 08:00:00", "2026-08-14"),
]

VOYAGE_NEW = [
    ("2700", "2026-08-21 08:00:00", "2026-08-20"),
    ("2710", "2026-08-23 08:00:00", "2026-08-22"),
    ("2720", "2026-08-25 08:00:00", "2026-08-24"),
    ("2730", "2026-08-27 08:00:00", "2026-08-26"),
]

NILE_OLD = [
    ("2440", "2026-08-01 08:00:00", "2026-07-31"),
    ("2450", "2026-08-01 08:00:00", "2026-07-31"),
    ("2460", "2026-08-03 08:00:00", "2026-08-02"),
    ("2470", "2026-08-03 08:00:00", "2026-08-02"),
    ("2480", "2026-08-05 08:00:00", "2026-08-04"),
    ("2490", "2026-08-05 08:00:00", "2026-08-04"),
]

NILE_NEW = [
    ("2660", "2026-08-21 08:00:00", "2026-08-20"),
    ("2670", "2026-08-21 08:00:00", "2026-08-20"),
    ("2680", "2026-08-23 08:00:00", "2026-08-22"),
    ("2690", "2026-08-25 08:00:00", "2026-08-24"),
    ("2700", "2026-08-27 08:00:00", "2026-08-26"),
]


def cohort_values() -> str:
    rows: list[str] = []

    def add(activity, version, cfg, card, asset, max_day, values):
        for server_id, start_ts, pre_date in values:
            rows.append(
                "(" + ", ".join(
                    [
                        f"'{activity}'",
                        f"'{version}'",
                        f"'{cfg}'",
                        f"'{card}'",
                        f"'{asset}'",
                        f"'{server_id}'",
                        f"TIMESTAMP '{start_ts}'",
                        f"'{pre_date}'",
                        str(max_day),
                    ]
                ) + ")"
            )

    add("航海之路", "老服无新卡", "102804", "41", "Item_180041", 5, VOYAGE_OLD)
    add("航海之路", "新服有新卡", "102804", "89", "Item_180089", 5, VOYAGE_NEW)
    add("尼罗航海", "老服无新卡", "101023", "76", "Item_180076", 7, NILE_OLD)
    add("尼罗航海", "新服有新卡", "101023", "88", "Item_180088", 7, NILE_NEW)
    return ",\n        ".join(rows)


COHORT_VALUES = cohort_values()


FULL_D7_CUTOFF_TS = "2026-08-31 08:00:00"


def full_d7_cohort_values() -> str:
    """只保留在统一截止点前完整跑满 7 天的服批。"""
    rows: list[str] = []
    cutoff = datetime.fromisoformat(FULL_D7_CUTOFF_TS)

    def add(activity, version, cfg, card, asset, participant_days, values):
        for server_id, start_ts, _pre_date in values:
            if datetime.fromisoformat(start_ts) + timedelta(days=7) > cutoff:
                continue
            rows.append(
                "(" + ", ".join(
                    [
                        f"'{activity}'",
                        f"'{version}'",
                        f"'{cfg}'",
                        f"'{card}'",
                        f"'{asset}'",
                        f"'{server_id}'",
                        f"TIMESTAMP '{start_ts}'",
                        str(participant_days),
                    ]
                ) + ")"
            )

    # 航海活动实际开放 5 天，但资产获取统一观察到各服开日后第 7 天。
    add("航海之路", "老服无新卡", "102804", "41", "Item_180041", 5, VOYAGE_OLD)
    add("航海之路", "新服有新卡", "102804", "89", "Item_180089", 5, VOYAGE_NEW)
    add("尼罗航海", "老服无新卡", "101023", "76", "Item_180076", 7, NILE_OLD)
    add("尼罗航海", "新服有新卡", "101023", "88", "Item_180088", 7, NILE_NEW)
    return ",\n        ".join(rows)


FULL_D7_COHORT_VALUES = full_d7_cohort_values()


QUERIES: dict[str, str] = {
    "数据新鲜度": """
        SELECT 'dl_user_order' AS table_name, MAX(partition_date) AS max_partition
        FROM v1090.dl_user_order
        WHERE partition_date BETWEEN '2026-08-27' AND '2026-08-31'
        UNION ALL
        SELECT 'ods_user_activity', MAX(partition_date)
        FROM v1090.ods_user_activity
        WHERE partition_date BETWEEN '2026-08-27' AND '2026-08-31'
        UNION ALL
        SELECT 'ods_user_asset', MAX(partition_date)
        FROM v1090.ods_user_asset
        WHERE partition_date BETWEEN '2026-08-27' AND '2026-08-31'
        UNION ALL
        SELECT 'ods_user_event', MAX(partition_date)
        FROM v1090.ods_user_event
        WHERE partition_date BETWEEN '2026-08-27' AND '2026-08-31'
        UNION ALL
        SELECT 'ods_user_click', MAX(partition_date)
        FROM v1090.ods_user_click
        WHERE partition_date BETWEEN '2026-08-27' AND '2026-08-31'
        ORDER BY 1
    """,
    "实例盘点": """
        SELECT json_extract_scalar(attribute1, '$.activityCfgID') AS cfg_id,
               server_id,
               activity_start_time AS start_ts,
               MAX(activity_end_time) AS end_ts,
               ROUND(date_diff('second', activity_start_time, MAX(activity_end_time)) / 86400.0, 2) AS duration_days,
               COUNT(DISTINCT user_id) AS participants
        FROM v1090.ods_user_activity
        WHERE partition_date BETWEEN '2026-08-20' AND '2026-08-30'
          AND activity_type = '0'
          AND json_extract_scalar(attribute1, '$.activityCfgID') IN ('101023','102804')
        GROUP BY 1,2,3
        ORDER BY cfg_id, start_ts, server_id
    """,
    "自然日收入": """
        WITH raw_instances AS (
            SELECT json_extract_scalar(attribute1, '$.activityCfgID') AS cfg_id,
                   server_id,
                   activity_start_time AS start_ts,
                   MAX(activity_end_time) AS end_ts
            FROM v1090.ods_user_activity
            WHERE partition_date BETWEEN '2026-07-15' AND '2026-08-30'
              AND activity_type = '0'
              AND json_extract_scalar(attribute1, '$.activityCfgID') IN ('101023','102804')
            GROUP BY 1,2,3
        ),
        instances AS (
            SELECT cfg_id, server_id, start_ts, end_ts
            FROM (
                SELECT r.*, ROW_NUMBER() OVER (PARTITION BY cfg_id, server_id ORDER BY start_ts) AS rn
                FROM raw_instances r
            )
            WHERE rn = 1
        ),
        orders AS (
            SELECT CAST(DATE(o.pay_time) AS varchar) AS natural_date,
                   CASE WHEN i.cfg_id = '102804' THEN '航海之路' ELSE '尼罗整模块' END AS activity,
                   CASE
                       WHEN i.cfg_id = '101023' AND (
                           TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
                           OR o.iap_id IN ('130020','130021','1002001')
                       ) THEN '原有主模块'
                       WHEN i.cfg_id = '101023' THEN '航海纪念卡子模块'
                       ELSE '航海整模块'
                   END AS module_part,
                   o.server_id,
                   o.user_id,
                   o.pay_price
            FROM v1090.dl_user_order o
            JOIN instances i
              ON o.server_id = i.server_id
             AND o.pay_time >= i.start_ts
             AND o.pay_time < i.end_ts
            WHERE o.partition_date BETWEEN '2026-08-10' AND '2026-08-27'
              AND o.pay_time >= TIMESTAMP '2026-08-10 00:00:00'
              AND o.pay_time < TIMESTAMP '2026-08-28 00:00:00'
              AND o.pay_price > 0
              AND (
                  (i.cfg_id = '102804' AND (
                      o.iap_id IN ('207102','207104','207106','207108','207110','207112','280003','280006','280007')
                      OR TRY_CAST(o.iap_id AS integer) BETWEEN 2804001 AND 2804011
                  ))
                  OR
                  (i.cfg_id = '101023' AND (
                      TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
                      OR o.iap_id IN ('130020','130021','1002001','207102','207104','207106','207108','207110','207112','280002','280004','280005')
                      OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022
                  ))
              )
        )
        SELECT natural_date, activity, module_part,
               ROUND(SUM(pay_price), 2) AS revenue_usd,
               COUNT(DISTINCT CONCAT(server_id, ':', user_id)) AS payers,
               COUNT(DISTINCT server_id) AS paid_servers
        FROM orders
        GROUP BY 1,2,3
        ORDER BY 1,2,3
    """,
    "付费三指标_D7": """
        WITH raw_instances AS (
            SELECT json_extract_scalar(attribute1, '$.activityCfgID') AS cfg_id,
                   server_id,
                   activity_start_time AS start_ts,
                   MAX(activity_end_time) AS end_ts
            FROM v1090.ods_user_activity
            WHERE partition_date BETWEEN '2026-07-15' AND '2026-08-30'
              AND activity_type = '0'
              AND json_extract_scalar(attribute1, '$.activityCfgID') IN ('101023','102804')
            GROUP BY 1,2,3
        ),
        instances AS (
            SELECT cfg_id, server_id, start_ts, end_ts
            FROM (
                SELECT r.*, ROW_NUMBER() OVER (PARTITION BY cfg_id, server_id ORDER BY start_ts) AS rn
                FROM raw_instances r
            )
            WHERE rn = 1
              AND end_ts > TIMESTAMP '2026-08-21 00:00:00'
              AND start_ts < TIMESTAMP '2026-08-28 00:00:00'
        ),
        activity_orders AS (
            SELECT CAST(DATE(o.pay_time) AS varchar) AS natural_date,
                   CASE WHEN i.cfg_id = '102804' THEN '航海之路' ELSE '尼罗整模块' END AS activity,
                   o.server_id, o.user_id, o.pay_price
            FROM v1090.dl_user_order o
            JOIN instances i
              ON o.server_id = i.server_id
             AND o.pay_time >= i.start_ts
             AND o.pay_time < i.end_ts
            WHERE o.partition_date BETWEEN '2026-08-21' AND '2026-08-27'
              AND o.pay_time >= TIMESTAMP '2026-08-21 00:00:00'
              AND o.pay_time < TIMESTAMP '2026-08-28 00:00:00'
              AND o.pay_price > 0
              AND (
                  (i.cfg_id = '102804' AND (
                      o.iap_id IN ('207102','207104','207106','207108','207110','207112','280003','280006','280007')
                      OR TRY_CAST(o.iap_id AS integer) BETWEEN 2804001 AND 2804011
                  ))
                  OR
                  (i.cfg_id = '101023' AND (
                      TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
                      OR o.iap_id IN ('130020','130021','1002001','207102','207104','207106','207108','207110','207112','280002','280004','280005')
                      OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022
                  ))
              )
        ),
        participants AS (
            SELECT CAST(DATE(a.created_at) AS varchar) AS natural_date,
                   CASE WHEN i.cfg_id = '102804' THEN '航海之路' ELSE '尼罗整模块' END AS activity,
                   a.server_id, a.user_id
            FROM v1090.ods_user_activity a
            JOIN instances i
              ON a.server_id = i.server_id
             AND a.activity_start_time = i.start_ts
             AND json_extract_scalar(a.attribute1, '$.activityCfgID') = i.cfg_id
            WHERE a.partition_date BETWEEN '2026-08-21' AND '2026-08-27'
              AND a.activity_type = '0'
              AND a.created_at >= TIMESTAMP '2026-08-21 00:00:00'
              AND a.created_at < TIMESTAMP '2026-08-28 00:00:00'
        ),
        all_game_payers AS (
            SELECT CAST(DATE(o.pay_time) AS varchar) AS natural_date,
                   CASE WHEN i.cfg_id = '102804' THEN '航海之路' ELSE '尼罗整模块' END AS activity,
                   o.server_id, o.user_id
            FROM v1090.dl_user_order o
            JOIN instances i
              ON o.server_id = i.server_id
             AND o.pay_time >= i.start_ts
             AND o.pay_time < i.end_ts
            WHERE o.partition_date BETWEEN '2026-08-21' AND '2026-08-27'
              AND o.pay_time >= TIMESTAMP '2026-08-21 00:00:00'
              AND o.pay_time < TIMESTAMP '2026-08-28 00:00:00'
              AND o.pay_price > 0
        ),
        order_daily AS (
            SELECT activity, natural_date,
                   SUM(pay_price) AS revenue_usd,
                   COUNT(DISTINCT CONCAT(server_id, ':', user_id)) AS activity_payers
            FROM activity_orders
            GROUP BY 1,2
        ),
        participant_daily AS (
            SELECT activity, natural_date,
                   COUNT(DISTINCT CONCAT(server_id, ':', user_id)) AS activity_participants
            FROM participants
            GROUP BY 1,2
        ),
        payer_daily AS (
            SELECT activity, natural_date,
                   COUNT(DISTINCT CONCAT(server_id, ':', user_id)) AS all_game_payers
            FROM all_game_payers
            GROUP BY 1,2
        ),
        daily AS (
            SELECT o.activity, o.natural_date AS window,
                   o.revenue_usd, o.activity_payers,
                   p.activity_participants, g.all_game_payers
            FROM order_daily o
            LEFT JOIN participant_daily p
              ON p.activity = o.activity AND p.natural_date = o.natural_date
            LEFT JOIN payer_daily g
              ON g.activity = o.activity AND g.natural_date = o.natural_date
        ),
        cumulative AS (
            SELECT o.activity, '2026-08-21至2026-08-27去重累计' AS window,
                   SUM(o.pay_price) AS revenue_usd,
                   COUNT(DISTINCT CONCAT(o.server_id, ':', o.user_id)) AS activity_payers,
                   (SELECT COUNT(DISTINCT CONCAT(p.server_id, ':', p.user_id)) FROM participants p WHERE p.activity = o.activity) AS activity_participants,
                   (SELECT COUNT(DISTINCT CONCAT(g.server_id, ':', g.user_id)) FROM all_game_payers g WHERE g.activity = o.activity) AS all_game_payers
            FROM activity_orders o
            GROUP BY 1
        ),
        combined AS (
            SELECT * FROM daily
            UNION ALL
            SELECT * FROM cumulative
        )
        SELECT activity, window,
               ROUND(revenue_usd, 2) AS revenue_usd,
               activity_payers,
               activity_participants,
               ROUND(100.0 * activity_payers / NULLIF(activity_participants, 0), 2) AS pay_rate_pct,
               all_game_payers,
               ROUND(revenue_usd / NULLIF(all_game_payers, 0), 2) AS paid_player_arpu_usd,
               ROUND(revenue_usd / NULLIF(activity_payers, 0), 2) AS arppu_usd
        FROM combined
        ORDER BY activity, CASE WHEN window LIKE '%累计%' THEN 2 ELSE 1 END, window
    """,
    "卡片生命周期_D7": f"""
        WITH cohorts(activity, version_cohort, cfg_id, card_id, asset_id, server_id, start_ts, pre_date, max_day) AS (
            VALUES
                {COHORT_VALUES}
        ),
        days(lifecycle_day) AS (VALUES 1,2,3,4,5,6,7),
        eligible AS (
            SELECT c.*, d.lifecycle_day
            FROM cohorts c
            CROSS JOIN days d
            WHERE d.lifecycle_day <= c.max_day
              AND date_add('day', d.lifecycle_day, c.start_ts) <= TIMESTAMP '{CUTOFF_TS}'
        ),
        participant_first AS (
            SELECT c.activity, c.version_cohort, c.card_id, c.asset_id,
                   c.server_id, c.start_ts, a.user_id,
                   MIN(CAST(floor(date_diff('second', c.start_ts, a.created_at) / 86400.0) AS integer) + 1) AS first_day
            FROM cohorts c
            JOIN v1090.ods_user_activity a
              ON a.server_id = c.server_id
             AND a.activity_start_time = c.start_ts
             AND json_extract_scalar(a.attribute1, '$.activityCfgID') = c.cfg_id
             AND a.activity_type = '0'
             AND a.created_at >= c.start_ts
             AND a.created_at < LEAST(date_add('day', c.max_day, c.start_ts), TIMESTAMP '{CUTOFF_TS}')
             AND a.partition_date BETWEEN '2026-08-01' AND '2026-08-28'
            GROUP BY 1,2,3,4,5,6,7
        ),
        asset_by_user_day AS (
            SELECT c.activity, c.version_cohort, c.card_id,
                   c.server_id, c.start_ts, a.user_id,
                   CAST(floor(date_diff('second', c.start_ts, a.created_at) / 86400.0) AS integer) + 1 AS asset_day,
                   SUM(a.change_count) AS copies
            FROM cohorts c
            JOIN v1090.ods_user_asset a
              ON a.server_id = c.server_id
             AND a.asset_id = c.asset_id
             AND a.change_type = '1'
             AND a.created_at >= c.start_ts
             AND a.created_at < LEAST(date_add('day', c.max_day, c.start_ts), TIMESTAMP '{CUTOFF_TS}')
             AND a.partition_date BETWEEN '2026-08-01' AND '2026-08-28'
            GROUP BY 1,2,3,4,5,6,7
        ),
        cumulative_asset_by_user AS (
            SELECT e.activity, e.version_cohort, e.card_id, e.lifecycle_day,
                   a.server_id, a.user_id, SUM(a.copies) AS copies
            FROM eligible e
            JOIN asset_by_user_day a
              ON a.activity = e.activity
             AND a.version_cohort = e.version_cohort
             AND a.card_id = e.card_id
             AND a.server_id = e.server_id
             AND a.start_ts = e.start_ts
             AND a.asset_day <= e.lifecycle_day
            JOIN participant_first p
              ON p.activity = a.activity
             AND p.version_cohort = a.version_cohort
             AND p.card_id = a.card_id
             AND p.server_id = a.server_id
             AND p.start_ts = a.start_ts
             AND p.user_id = a.user_id
             AND p.first_day <= e.lifecycle_day
            GROUP BY 1,2,3,4,5,6
        ),
        daily_asset_by_user AS (
            SELECT e.activity, e.version_cohort, e.card_id, e.lifecycle_day,
                   a.server_id, a.user_id, a.copies
            FROM eligible e
            JOIN asset_by_user_day a
              ON a.activity = e.activity
             AND a.version_cohort = e.version_cohort
             AND a.card_id = e.card_id
             AND a.server_id = e.server_id
             AND a.start_ts = e.start_ts
             AND a.asset_day = e.lifecycle_day
            JOIN participant_first p
              ON p.activity = a.activity
             AND p.version_cohort = a.version_cohort
             AND p.card_id = a.card_id
             AND p.server_id = a.server_id
             AND p.start_ts = a.start_ts
             AND p.user_id = a.user_id
             AND p.first_day <= e.lifecycle_day
        ),
        denominator AS (
            SELECT e.activity, e.version_cohort, e.card_id, e.lifecycle_day,
                   COUNT(DISTINCT e.server_id) AS available_servers,
                   COUNT(DISTINCT CONCAT(p.server_id, ':', p.user_id)) AS cumulative_participants
            FROM eligible e
            JOIN participant_first p
              ON p.activity = e.activity
             AND p.version_cohort = e.version_cohort
             AND p.card_id = e.card_id
             AND p.server_id = e.server_id
             AND p.start_ts = e.start_ts
             AND p.first_day <= e.lifecycle_day
            GROUP BY 1,2,3,4
        ),
        cumulative_summary AS (
            SELECT activity, version_cohort, card_id, lifecycle_day,
                   COUNT(*) AS cumulative_owners,
                   SUM(copies) AS cumulative_copies,
                   AVG(CAST(copies AS double)) AS cumulative_avg_depth,
                   approx_percentile(copies, 0.5) AS cumulative_median,
                   approx_percentile(copies, 0.9) AS cumulative_p90,
                   MAX(copies) AS cumulative_max
            FROM cumulative_asset_by_user
            GROUP BY 1,2,3,4
        ),
        daily_summary AS (
            SELECT activity, version_cohort, card_id, lifecycle_day,
                   COUNT(*) AS daily_owners,
                   SUM(copies) AS daily_copies,
                   AVG(CAST(copies AS double)) AS daily_avg_depth,
                   approx_percentile(copies, 0.5) AS daily_median,
                   approx_percentile(copies, 0.9) AS daily_p90,
                   MAX(copies) AS daily_max
            FROM daily_asset_by_user
            GROUP BY 1,2,3,4
        )
        SELECT d.activity, d.version_cohort, d.card_id,
               CONCAT('D', CAST(d.lifecycle_day AS varchar)) AS lifecycle_day,
               d.available_servers, d.cumulative_participants,
               COALESCE(c.cumulative_owners, 0) AS cumulative_owners,
               ROUND(100.0 * COALESCE(c.cumulative_owners, 0) / NULLIF(d.cumulative_participants, 0), 2) AS cumulative_acquisition_rate_pct,
               COALESCE(c.cumulative_copies, 0) AS cumulative_copies,
               ROUND(c.cumulative_avg_depth, 2) AS cumulative_avg_depth,
               c.cumulative_median, c.cumulative_p90, c.cumulative_max,
               COALESCE(x.daily_owners, 0) AS daily_owners,
               COALESCE(x.daily_copies, 0) AS daily_copies,
               ROUND(x.daily_avg_depth, 2) AS daily_avg_depth,
               x.daily_median, x.daily_p90, x.daily_max
        FROM denominator d
        LEFT JOIN cumulative_summary c
          ON c.activity = d.activity
         AND c.version_cohort = d.version_cohort
         AND c.card_id = d.card_id
         AND c.lifecycle_day = d.lifecycle_day
        LEFT JOIN daily_summary x
          ON x.activity = d.activity
         AND x.version_cohort = d.version_cohort
         AND x.card_id = d.card_id
         AND x.lifecycle_day = d.lifecycle_day
        ORDER BY d.activity, d.lifecycle_day, d.version_cohort
    """,
    "超R卡片深度": f"""
        WITH cohorts(activity, version_cohort, cfg_id, card_id, asset_id, server_id, start_ts, pre_date, max_day) AS (
            VALUES
                {COHORT_VALUES}
        ),
        checkpoints(activity, lifecycle_day) AS (
            VALUES ('航海之路', 3), ('航海之路', 5), ('尼罗航海', 3), ('尼罗航海', 7)
        ),
        eligible AS (
            SELECT c.*, x.lifecycle_day
            FROM cohorts c
            JOIN checkpoints x ON x.activity = c.activity
            WHERE c.version_cohort = '新服有新卡'
              AND x.lifecycle_day <= c.max_day
              AND date_add('day', x.lifecycle_day, c.start_ts) <= TIMESTAMP '{CUTOFF_TS}'
        ),
        r_snapshot AS (
            SELECT DISTINCT d.pre_date, r.user_id
            FROM (SELECT DISTINCT pre_date FROM eligible) d
            JOIN v1090.dl_user_rlevel_all_info r
              ON r.partition_date = d.pre_date
             AND r.rlevel = 'chaoR'
        ),
        super_participant_first AS (
            SELECT c.activity, c.version_cohort, c.card_id, c.asset_id,
                   c.server_id, c.start_ts, c.pre_date, a.user_id,
                   MIN(CAST(floor(date_diff('second', c.start_ts, a.created_at) / 86400.0) AS integer) + 1) AS first_day
            FROM (SELECT DISTINCT activity, version_cohort, cfg_id, card_id, asset_id, server_id, start_ts, pre_date, max_day FROM eligible) c
            JOIN v1090.ods_user_activity a
              ON a.server_id = c.server_id
             AND a.activity_start_time = c.start_ts
             AND json_extract_scalar(a.attribute1, '$.activityCfgID') = c.cfg_id
             AND a.activity_type = '0'
             AND a.created_at >= c.start_ts
             AND a.created_at < LEAST(date_add('day', c.max_day, c.start_ts), TIMESTAMP '{CUTOFF_TS}')
             AND a.partition_date BETWEEN '2026-08-01' AND '2026-08-28'
            JOIN r_snapshot r ON r.pre_date = c.pre_date AND r.user_id = a.user_id
            GROUP BY 1,2,3,4,5,6,7,8
        ),
        super_asset_by_user_day AS (
            SELECT p.activity, p.version_cohort, p.card_id,
                   p.server_id, p.start_ts, p.user_id,
                   CAST(floor(date_diff('second', p.start_ts, a.created_at) / 86400.0) AS integer) + 1 AS asset_day,
                   SUM(a.change_count) AS copies
            FROM super_participant_first p
            JOIN v1090.ods_user_asset a
              ON a.server_id = p.server_id
             AND a.user_id = p.user_id
             AND a.asset_id = p.asset_id
             AND a.change_type = '1'
             AND a.created_at >= p.start_ts
             AND a.created_at < TIMESTAMP '{CUTOFF_TS}'
             AND a.partition_date BETWEEN '2026-08-01' AND '2026-08-28'
            GROUP BY 1,2,3,4,5,6,7
        ),
        super_counts AS (
            SELECT e.activity, e.version_cohort, e.card_id, e.lifecycle_day,
                   COUNT(DISTINCT e.server_id) AS server_count,
                   COUNT(DISTINCT CONCAT(p.server_id, ':', p.user_id)) AS super_r_participants
            FROM eligible e
            JOIN super_participant_first p
              ON p.activity = e.activity
             AND p.version_cohort = e.version_cohort
             AND p.card_id = e.card_id
             AND p.server_id = e.server_id
             AND p.start_ts = e.start_ts
             AND p.first_day <= e.lifecycle_day
            GROUP BY 1,2,3,4
        ),
        card_by_user AS (
            SELECT e.activity, e.version_cohort, e.card_id, e.lifecycle_day,
                   a.server_id, a.user_id, SUM(a.copies) AS copies
            FROM eligible e
            JOIN super_asset_by_user_day a
              ON a.activity = e.activity
             AND a.version_cohort = e.version_cohort
             AND a.card_id = e.card_id
             AND a.server_id = e.server_id
             AND a.start_ts = e.start_ts
             AND a.asset_day <= e.lifecycle_day
            GROUP BY 1,2,3,4,5,6
        ),
        card_summary AS (
            SELECT activity, version_cohort, card_id, lifecycle_day,
                   COUNT(*) AS super_r_owners,
                   SUM(copies) AS acquired_copies,
                   AVG(CAST(copies AS double)) AS avg_copies_per_owner,
                   approx_percentile(copies, 0.5) AS median_copies,
                   approx_percentile(copies, 0.9) AS p90_copies,
                   MAX(copies) AS max_copies
            FROM card_by_user
            GROUP BY 1,2,3,4
        )
        SELECT c.activity, c.version_cohort, c.card_id,
               CONCAT('D', CAST(c.lifecycle_day AS varchar)) AS lifecycle_day,
               c.server_count, c.super_r_participants,
               COALESCE(s.super_r_owners, 0) AS super_r_owners,
               ROUND(100.0 * COALESCE(s.super_r_owners, 0) / NULLIF(c.super_r_participants, 0), 2) AS super_r_acquisition_rate_pct,
               COALESCE(s.acquired_copies, 0) AS acquired_copies,
               ROUND(s.avg_copies_per_owner, 2) AS avg_copies_per_owner,
               s.median_copies, s.p90_copies, s.max_copies
        FROM super_counts c
        LEFT JOIN card_summary s
          ON s.activity = c.activity
         AND s.version_cohort = c.version_cohort
         AND s.card_id = c.card_id
         AND s.lifecycle_day = c.lifecycle_day
        ORDER BY c.activity, c.lifecycle_day, c.version_cohort
    """,
    "超R付费": f"""
        WITH cohorts(activity, version_cohort, cfg_id, card_id, asset_id, server_id, start_ts, pre_date, max_day) AS (
            VALUES
                {COHORT_VALUES}
        ),
        checkpoints(activity, lifecycle_day) AS (
            VALUES ('航海之路', 3), ('航海之路', 5), ('尼罗航海', 3), ('尼罗航海', 7)
        ),
        eligible AS (
            SELECT c.*, x.lifecycle_day
            FROM cohorts c
            JOIN checkpoints x ON x.activity = c.activity
            WHERE x.lifecycle_day <= c.max_day
              AND date_add('day', x.lifecycle_day, c.start_ts) <= TIMESTAMP '{CUTOFF_TS}'
        ),
        r_snapshot AS (
            SELECT DISTINCT d.pre_date, r.user_id
            FROM (SELECT DISTINCT pre_date FROM cohorts) d
            JOIN v1090.dl_user_rlevel_all_info r
              ON r.partition_date = d.pre_date
             AND r.rlevel = 'chaoR'
        ),
        all_module_orders AS (
            SELECT e.activity, e.version_cohort, e.lifecycle_day,
                   e.server_id, o.user_id, o.pay_price,
                   CASE WHEN r.user_id IS NOT NULL THEN 1 ELSE 0 END AS is_super_r
            FROM eligible e
            JOIN v1090.dl_user_order o
              ON o.server_id = e.server_id
             AND o.pay_time >= e.start_ts
             AND o.pay_time < date_add('day', e.lifecycle_day, e.start_ts)
             AND o.pay_price > 0
             AND o.partition_date BETWEEN '2026-08-01' AND '2026-08-28'
            LEFT JOIN r_snapshot r ON r.pre_date = e.pre_date AND r.user_id = o.user_id
            WHERE (
                (e.activity = '航海之路' AND (
                    o.iap_id IN ('207102','207104','207106','207108','207110','207112','280003','280006','280007')
                    OR TRY_CAST(o.iap_id AS integer) BETWEEN 2804001 AND 2804011
                ))
                OR
                (e.activity = '尼罗航海' AND (
                    TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
                    OR o.iap_id IN ('130020','130021','1002001','207102','207104','207106','207108','207110','207112','280002','280004','280005')
                    OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022
                ))
            )
        ),
        pay_summary AS (
            SELECT activity, version_cohort, lifecycle_day,
                   SUM(pay_price) AS module_revenue_usd,
                   COUNT(DISTINCT CONCAT(server_id, ':', user_id)) AS module_payers,
                   SUM(CASE WHEN is_super_r = 1 THEN pay_price ELSE 0 END) AS super_r_revenue_usd,
                   COUNT(DISTINCT CASE WHEN is_super_r = 1 THEN CONCAT(server_id, ':', user_id) END) AS super_r_payers
            FROM all_module_orders
            GROUP BY 1,2,3
        )
        SELECT activity, version_cohort,
               CONCAT('D', CAST(lifecycle_day AS varchar)) AS lifecycle_day,
               ROUND(module_revenue_usd, 2) AS module_revenue_usd,
               module_payers,
               ROUND(super_r_revenue_usd, 2) AS super_r_revenue_usd,
               super_r_payers,
               ROUND(super_r_revenue_usd / NULLIF(super_r_payers, 0), 2) AS super_r_arppu_usd,
               ROUND(100.0 * super_r_revenue_usd / NULLIF(module_revenue_usd, 0), 2) AS super_r_revenue_share_pct
        FROM pay_summary
        ORDER BY activity, lifecycle_day, version_cohort
    """,
    "尼罗生命周期模块拆分_D7": """
        WITH cohorts(version_cohort, server_id, start_ts) AS (
            VALUES
                ('老服无新卡', '2440', TIMESTAMP '2026-08-01 08:00:00'),
                ('老服无新卡', '2450', TIMESTAMP '2026-08-01 08:00:00'),
                ('老服无新卡', '2460', TIMESTAMP '2026-08-03 08:00:00'),
                ('老服无新卡', '2470', TIMESTAMP '2026-08-03 08:00:00'),
                ('老服无新卡', '2480', TIMESTAMP '2026-08-05 08:00:00'),
                ('老服无新卡', '2490', TIMESTAMP '2026-08-05 08:00:00'),
                ('新服有新卡', '2660', TIMESTAMP '2026-08-21 08:00:00'),
                ('新服有新卡', '2670', TIMESTAMP '2026-08-21 08:00:00')
        ),
        days(lifecycle_day) AS (VALUES 1,2,3,4,5,6,7),
        parts(module_part) AS (VALUES ('原有尼罗主模块'), ('航海纪念卡子模块')),
        pay AS (
            SELECT c.version_cohort, c.server_id,
                   CAST(floor(date_diff('second', c.start_ts, o.pay_time) / 86400.0) AS integer) + 1 AS lifecycle_day,
                   CASE
                       WHEN TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
                         OR o.iap_id IN ('130020','130021','1002001') THEN '原有尼罗主模块'
                       ELSE '航海纪念卡子模块'
                   END AS module_part,
                   SUM(o.pay_price) AS revenue_usd,
                   COUNT(DISTINCT o.user_id) AS payers
            FROM cohorts c
            JOIN v1090.dl_user_order o
              ON o.server_id = c.server_id
             AND o.pay_time >= c.start_ts
             AND o.pay_time < date_add('day', 7, c.start_ts)
             AND o.pay_price > 0
            WHERE o.partition_date BETWEEN '2026-08-01' AND '2026-08-28'
              AND (
                  TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
                  OR o.iap_id IN ('130020','130021','1002001','207102','207104','207106','207108','207110','207112','280002','280004','280005')
                  OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022
              )
            GROUP BY 1,2,3,4
        ),
        grid AS (
            SELECT c.version_cohort, c.server_id, d.lifecycle_day, p.module_part
            FROM cohorts c CROSS JOIN days d CROSS JOIN parts p
        ),
        filled AS (
            SELECT g.version_cohort, g.server_id, g.lifecycle_day, g.module_part,
                   COALESCE(p.revenue_usd, DECIMAL '0') AS revenue_usd,
                   COALESCE(p.payers, 0) AS payers
            FROM grid g
            LEFT JOIN pay p
              ON p.version_cohort = g.version_cohort
             AND p.server_id = g.server_id
             AND p.lifecycle_day = g.lifecycle_day
             AND p.module_part = g.module_part
        )
        SELECT version_cohort,
               CONCAT('D', CAST(lifecycle_day AS varchar)) AS lifecycle_day,
               module_part,
               COUNT(*) AS server_count,
               ROUND(SUM(revenue_usd), 2) AS total_revenue_usd,
               ROUND(AVG(CAST(revenue_usd AS double)), 2) AS avg_revenue_per_server,
               ROUND(AVG(CAST(payers AS double)), 2) AS avg_payers_per_server
        FROM filled
        GROUP BY 1,2,3, lifecycle_day
        ORDER BY lifecycle_day, version_cohort, module_part
    """,
    "尼罗D7付费重合": """
        WITH raw_instances AS (
            SELECT server_id, activity_start_time AS start_ts, MAX(activity_end_time) AS end_ts
            FROM v1090.ods_user_activity
            WHERE partition_date BETWEEN '2026-07-15' AND '2026-08-30'
              AND activity_type = '0'
              AND json_extract_scalar(attribute1, '$.activityCfgID') = '101023'
            GROUP BY 1,2
        ),
        instances AS (
            SELECT server_id, start_ts, end_ts
            FROM (
                SELECT r.*, ROW_NUMBER() OVER (PARTITION BY server_id ORDER BY start_ts) AS rn
                FROM raw_instances r
            )
            WHERE rn = 1
        ),
        user_pay AS (
            SELECT o.server_id, o.user_id,
                   SUM(CASE WHEN TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
                              OR o.iap_id IN ('130020','130021','1002001')
                            THEN o.pay_price ELSE 0 END) AS core_revenue,
                   SUM(CASE WHEN o.iap_id IN ('207102','207104','207106','207108','207110','207112','280002','280004','280005')
                              OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022
                            THEN o.pay_price ELSE 0 END) AS child_revenue
            FROM v1090.dl_user_order o
            JOIN instances i
              ON o.server_id = i.server_id
             AND o.pay_time >= i.start_ts
             AND o.pay_time < i.end_ts
            WHERE o.partition_date BETWEEN '2026-08-21' AND '2026-08-27'
              AND o.pay_time >= TIMESTAMP '2026-08-21 00:00:00'
              AND o.pay_time < TIMESTAMP '2026-08-28 00:00:00'
              AND o.pay_price > 0
              AND (
                  TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
                  OR o.iap_id IN ('130020','130021','1002001','207102','207104','207106','207108','207110','207112','280002','280004','280005')
                  OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022
              )
            GROUP BY 1,2
        )
        SELECT CASE
                   WHEN core_revenue > 0 AND child_revenue > 0 THEN '两模块都买'
                   WHEN core_revenue > 0 THEN '只买原模块'
                   ELSE '只买纪念卡子模块'
               END AS payer_segment,
               COUNT(*) AS payers,
               ROUND(SUM(core_revenue), 2) AS core_revenue_usd,
               ROUND(SUM(child_revenue), 2) AS child_revenue_usd,
               ROUND(SUM(core_revenue + child_revenue), 2) AS total_revenue_usd
        FROM user_pay
        GROUP BY 1
        ORDER BY 1
    """,
    "升级深度_D7": f"""
        WITH cohorts(activity, card_id, server_id, start_ts, max_day) AS (
            VALUES
                ('航海之路', '89', '2700', TIMESTAMP '2026-08-21 08:00:00', 5),
                ('航海之路', '89', '2710', TIMESTAMP '2026-08-23 08:00:00', 5),
                ('航海之路', '89', '2720', TIMESTAMP '2026-08-25 08:00:00', 3),
                ('航海之路', '89', '2730', TIMESTAMP '2026-08-27 08:00:00', 1),
                ('尼罗航海', '88', '2660', TIMESTAMP '2026-08-21 08:00:00', 7),
                ('尼罗航海', '88', '2670', TIMESTAMP '2026-08-21 08:00:00', 7),
                ('尼罗航海', '88', '2680', TIMESTAMP '2026-08-23 08:00:00', 5),
                ('尼罗航海', '88', '2690', TIMESTAMP '2026-08-25 08:00:00', 3),
                ('尼罗航海', '88', '2700', TIMESTAMP '2026-08-27 08:00:00', 1)
        ),
        levels AS (
            SELECT c.activity, c.card_id, e.server_id, e.user_id,
                   MAX(TRY_CAST(json_extract_scalar(e.event_paramter, '$.MemorialCardLevel') AS integer)) AS max_level
            FROM cohorts c
            JOIN v1090.ods_user_event e
              ON e.server_id = c.server_id
             AND e.event_name = 'MemorialCardLevelUp'
             AND json_extract_scalar(e.event_paramter, '$.MemorialCardID') = c.card_id
             AND e.created_at >= c.start_ts
             AND e.created_at < date_add('day', c.max_day, c.start_ts)
             AND e.created_at <= TIMESTAMP '{CUTOFF_TS}'
             AND e.partition_date BETWEEN '2026-08-21' AND '2026-08-28'
            GROUP BY 1,2,3,4
        )
        SELECT activity, card_id,
               COUNT(*) AS level1_users,
               COUNT_IF(max_level >= 2) AS upgraded_users,
               ROUND(100.0 * COUNT_IF(max_level >= 2) / NULLIF(COUNT(*), 0), 2) AS upgrade_rate_pct,
               ROUND(AVG(CAST(max_level AS double)), 2) AS avg_max_level,
               approx_percentile(max_level, 0.5) AS p50_level,
               approx_percentile(max_level, 0.9) AS p90_level,
               MAX(max_level) AS max_level
        FROM levels
        GROUP BY 1,2
        ORDER BY 1
    """,
    "UI兴趣代理_D7": """
        WITH clicks AS (
            SELECT json_extract_scalar(attribute1, '$.memorialCardID') AS card_id,
                   control_id,
                   CONCAT(COALESCE(server_id, ''), ':', user_id) AS user_key,
                   json_extract_scalar(attribute1, '$.locked') AS locked
            FROM v1090.ods_user_click
            WHERE partition_date BETWEEN '2026-08-21' AND '2026-08-27'
              AND created_at >= TIMESTAMP '2026-08-21 00:00:00'
              AND created_at < TIMESTAMP '2026-08-28 00:00:00'
              AND control_id IN ('UIMemorialCard.Open','UIMemorialCard.ContentAction')
              AND json_extract_scalar(attribute1, '$.memorialCardID') IN ('88','89')
        )
        SELECT card_id,
               COUNT(DISTINCT CASE WHEN control_id = 'UIMemorialCard.Open' THEN user_key END) AS ui_open_users,
               COUNT(DISTINCT CASE WHEN control_id = 'UIMemorialCard.ContentAction' THEN user_key END) AS ui_action_users,
               ROUND(
                   100.0 * COUNT(DISTINCT CASE WHEN control_id = 'UIMemorialCard.ContentAction' THEN user_key END)
                   / NULLIF(COUNT(DISTINCT CASE WHEN control_id = 'UIMemorialCard.Open' THEN user_key END), 0),
                   2
               ) AS ui_action_rate_pct,
               COUNT(DISTINCT CASE WHEN control_id = 'UIMemorialCard.ContentAction' AND locked = '1' THEN user_key END) AS locked_action_users,
               COUNT(DISTINCT CASE WHEN control_id = 'UIMemorialCard.ContentAction' AND locked = '0' THEN user_key END) AS unlocked_action_users
        FROM clicks
        GROUP BY 1
        ORDER BY 1
    """,
}


QUERIES["玩家7天总深度"] = f"""
    WITH cohorts(activity, version_cohort, cfg_id, card_id, asset_id, server_id, start_ts, participant_days) AS (
        VALUES
            {FULL_D7_COHORT_VALUES}
    ),
    participants AS (
        SELECT DISTINCT c.activity, c.version_cohort, c.card_id, c.asset_id,
               c.server_id, c.start_ts, a.user_id
        FROM cohorts c
        JOIN v1090.ods_user_activity a
          ON a.server_id = c.server_id
         AND a.activity_start_time = c.start_ts
         AND json_extract_scalar(a.attribute1, '$.activityCfgID') = c.cfg_id
         AND a.activity_type = '0'
         AND a.created_at >= c.start_ts
         AND a.created_at < date_add('day', c.participant_days, c.start_ts)
         AND a.partition_date BETWEEN '2026-07-31' AND '2026-08-31'
    ),
    asset_by_user AS (
        SELECT c.activity, c.version_cohort, c.card_id,
               c.server_id, c.start_ts, a.user_id,
               SUM(CAST(a.change_count AS double)) AS copies
        FROM cohorts c
        JOIN v1090.ods_user_asset a
          ON a.server_id = c.server_id
         AND a.asset_id = c.asset_id
         AND a.change_type = '1'
         AND a.created_at >= c.start_ts
         AND a.created_at < date_add('day', 7, c.start_ts)
         AND a.created_at <= TIMESTAMP '{FULL_D7_CUTOFF_TS}'
         AND a.partition_date BETWEEN '2026-07-31' AND '2026-08-31'
        GROUP BY 1,2,3,4,5,6
    ),
    player_depth AS (
        SELECT p.activity, p.version_cohort, p.card_id,
               p.server_id, p.user_id,
               COALESCE(a.copies, 0.0) AS copies
        FROM participants p
        LEFT JOIN asset_by_user a
          ON a.activity = p.activity
         AND a.version_cohort = p.version_cohort
         AND a.card_id = p.card_id
         AND a.server_id = p.server_id
         AND a.start_ts = p.start_ts
         AND a.user_id = p.user_id
    )
    SELECT activity, version_cohort, card_id,
           COUNT(DISTINCT server_id) AS available_servers,
           COUNT(*) AS participant_players,
           COUNT_IF(copies > 0) AS owner_players,
           ROUND(100.0 * COUNT_IF(copies > 0) / NULLIF(COUNT(*), 0), 2) AS acquisition_rate_pct,
           ROUND(SUM(copies), 2) AS total_copies,
           ROUND(AVG(copies), 3) AS avg_copies_per_participant,
           ROUND(AVG(CASE WHEN copies > 0 THEN copies END), 3) AS avg_copies_per_owner,
           approx_percentile(copies, 0.50) AS participant_p50_copies,
           approx_percentile(copies, 0.90) AS participant_p90_copies,
           approx_percentile(CASE WHEN copies > 0 THEN copies END, 0.50) AS owner_p50_copies,
           approx_percentile(CASE WHEN copies > 0 THEN copies END, 0.90) AS owner_p90_copies,
           MAX(copies) AS max_copies,
           COUNT_IF(copies = 0) AS depth_0_players,
           COUNT_IF(copies = 1) AS depth_1_players,
           COUNT_IF(copies BETWEEN 2 AND 3) AS depth_2_3_players,
           COUNT_IF(copies BETWEEN 4 AND 9) AS depth_4_9_players,
           COUNT_IF(copies >= 10) AS depth_10_plus_players
    FROM player_depth
    GROUP BY 1,2,3
    ORDER BY 1,2
"""

QUERIES["付费三指标_D3复核"] = (
    QUERIES["付费三指标_D7"]
    .replace("'2026-08-27'", "'2026-08-23'")
    .replace("TIMESTAMP '2026-08-28 00:00:00'", "TIMESTAMP '2026-08-24 00:00:00'")
    .replace("2026-08-21至2026-08-27去重累计", "2026-08-21至2026-08-23去重累计")
)


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8-sig")
        return
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


_SUPER_IDS: dict[str, set[str]] | None = None


def load_super_ids() -> dict[str, set[str]]:
    global _SUPER_IDS
    if _SUPER_IDS is not None:
        return _SUPER_IDS
    rows = execute_sql(
        """
        SELECT partition_date, user_id
        FROM v1090.dl_user_rlevel_all_info
        WHERE partition_date IN ('2026-07-31','2026-08-02','2026-08-04','2026-08-06',
                                 '2026-08-08','2026-08-10','2026-08-12','2026-08-14',
                                 '2026-08-20','2026-08-22','2026-08-24','2026-08-26')
          AND rlevel = 'chaoR'
        """.strip(),
        DATASOURCE,
    )
    result: dict[str, set[str]] = {}
    for row in rows:
        result.setdefault(str(row["partition_date"]), set()).add(str(row["user_id"]))
    _SUPER_IDS = result
    return result


def _dt(value: str) -> datetime:
    return datetime.fromisoformat(value)


def _pct(values: list[float], q: float):
    if not values:
        return None
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, int((len(ordered) * q + 0.999999)) - 1))
    return ordered[index]


def run_super_r_card_depth() -> list[dict]:
    new_values = cohort_values().splitlines()
    new_values_sql = "\n".join(line for line in new_values if "新服有新卡" in line)
    participants_sql = f"""
        WITH cohorts(activity, version_cohort, cfg_id, card_id, asset_id, server_id, start_ts, pre_date, max_day) AS (
            VALUES
                {new_values_sql}
        )
        SELECT c.activity, c.card_id, c.server_id, c.start_ts, c.pre_date, a.user_id,
               MIN(CAST(floor(date_diff('second', c.start_ts, a.created_at) / 86400.0) AS integer) + 1) AS first_day
        FROM cohorts c
        JOIN v1090.ods_user_activity a
          ON a.server_id = c.server_id
         AND a.activity_start_time = c.start_ts
         AND json_extract_scalar(a.attribute1, '$.activityCfgID') = c.cfg_id
         AND a.activity_type = '0'
         AND a.created_at >= c.start_ts
         AND a.created_at < LEAST(date_add('day', c.max_day, c.start_ts), TIMESTAMP '{CUTOFF_TS}')
         AND a.partition_date BETWEEN '2026-08-21' AND '2026-08-28'
        GROUP BY 1,2,3,4,5,6
    """
    cards_sql = f"""
        WITH cohorts(activity, version_cohort, cfg_id, card_id, asset_id, server_id, start_ts, pre_date, max_day) AS (
            VALUES
                {new_values_sql}
        )
        SELECT c.activity, c.card_id, c.server_id, c.start_ts, a.user_id,
               CAST(floor(date_diff('second', c.start_ts, a.created_at) / 86400.0) AS integer) + 1 AS asset_day,
               SUM(a.change_count) AS copies
        FROM cohorts c
        JOIN v1090.ods_user_asset a
          ON a.server_id = c.server_id
         AND a.asset_id = c.asset_id
         AND a.change_type = '1'
         AND a.created_at >= c.start_ts
         AND a.created_at < LEAST(date_add('day', c.max_day, c.start_ts), TIMESTAMP '{CUTOFF_TS}')
         AND a.partition_date BETWEEN '2026-08-21' AND '2026-08-28'
        GROUP BY 1,2,3,4,5,6
    """
    participant_rows = execute_sql(participants_sql.strip(), DATASOURCE)
    card_rows = execute_sql(cards_sql.strip(), DATASOURCE)
    super_ids = load_super_ids()

    metas = []
    for activity, card_id, max_day, values in [
        ("航海之路", "89", 5, VOYAGE_NEW),
        ("尼罗航海", "88", 7, NILE_NEW),
    ]:
        for server_id, start_ts, pre_date in values:
            metas.append(
                {
                    "activity": activity,
                    "card_id": card_id,
                    "server_id": server_id,
                    "start_ts": start_ts,
                    "pre_date": pre_date,
                    "max_day": max_day,
                }
            )

    cutoff = _dt(CUTOFF_TS)
    checkpoints = [("航海之路", 3), ("航海之路", 5), ("尼罗航海", 3), ("尼罗航海", 7)]
    results = []
    for activity, day in checkpoints:
        eligible = {
            (m["server_id"], m["start_ts"]): m
            for m in metas
            if m["activity"] == activity
            and day <= m["max_day"]
            and _dt(m["start_ts"]) + timedelta(days=day) <= cutoff
        }
        participants: set[tuple[str, str]] = set()
        for row in participant_rows:
            key = (str(row["server_id"]), str(row["start_ts"])[:19])
            meta = eligible.get(key)
            if not meta or int(row["first_day"]) > day:
                continue
            user_id = str(row["user_id"])
            if user_id in super_ids.get(meta["pre_date"], set()):
                participants.add((key[0], user_id))

        owner_copies: dict[tuple[str, str], float] = {}
        for row in card_rows:
            key = (str(row["server_id"]), str(row["start_ts"])[:19])
            if key not in eligible or int(row["asset_day"]) > day:
                continue
            owner = (key[0], str(row["user_id"]))
            if owner not in participants:
                continue
            owner_copies[owner] = owner_copies.get(owner, 0.0) + float(row["copies"])

        depths = list(owner_copies.values())
        participant_count = len(participants)
        results.append(
            {
                "activity": activity,
                "version_cohort": "新服有新卡",
                "card_id": "89" if activity == "航海之路" else "88",
                "lifecycle_day": f"D{day}",
                "server_count": len(eligible),
                "super_r_participants": participant_count,
                "super_r_owners": len(depths),
                "super_r_acquisition_rate_pct": round(100.0 * len(depths) / participant_count, 2) if participant_count else None,
                "acquired_copies": round(sum(depths), 2),
                "avg_copies_per_owner": round(sum(depths) / len(depths), 2) if depths else None,
                "median_copies": _pct(depths, 0.5),
                "p90_copies": _pct(depths, 0.9),
                "max_copies": max(depths) if depths else None,
            }
        )
    return results


def run_super_r_payment() -> list[dict]:
    sql = f"""
        WITH cohorts(activity, version_cohort, cfg_id, card_id, asset_id, server_id, start_ts, pre_date, max_day) AS (
            VALUES
                {COHORT_VALUES}
        ),
        checkpoints(activity, lifecycle_day) AS (
            VALUES ('航海之路', 3), ('航海之路', 5), ('尼罗航海', 3), ('尼罗航海', 7)
        ),
        eligible AS (
            SELECT c.*, x.lifecycle_day
            FROM cohorts c
            JOIN checkpoints x ON x.activity = c.activity
            WHERE x.lifecycle_day <= c.max_day
              AND date_add('day', x.lifecycle_day, c.start_ts) <= TIMESTAMP '{CUTOFF_TS}'
        )
        SELECT e.activity, e.version_cohort, e.lifecycle_day, e.pre_date,
               e.server_id, o.user_id, SUM(o.pay_price) AS revenue_usd
        FROM eligible e
        JOIN v1090.dl_user_order o
          ON o.server_id = e.server_id
         AND o.pay_time >= e.start_ts
         AND o.pay_time < date_add('day', e.lifecycle_day, e.start_ts)
         AND o.pay_price > 0
         AND o.partition_date BETWEEN '2026-08-01' AND '2026-08-28'
        WHERE (
            (e.activity = '航海之路' AND (
                o.iap_id IN ('207102','207104','207106','207108','207110','207112','280003','280006','280007')
                OR TRY_CAST(o.iap_id AS integer) BETWEEN 2804001 AND 2804011
            ))
            OR
            (e.activity = '尼罗航海' AND (
                TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
                OR o.iap_id IN ('130020','130021','1002001','207102','207104','207106','207108','207110','207112','280002','280004','280005')
                OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022
            ))
        )
        GROUP BY 1,2,3,4,5,6
    """
    rows = execute_sql(sql.strip(), DATASOURCE)
    super_ids = load_super_ids()
    grouped: dict[tuple[str, str, int], dict] = {}
    for row in rows:
        key = (str(row["activity"]), str(row["version_cohort"]), int(row["lifecycle_day"]))
        g = grouped.setdefault(
            key,
            {"module_revenue_usd": 0.0, "module_payers": set(), "super_r_revenue_usd": 0.0, "super_r_payers": set()},
        )
        user_key = (str(row["server_id"]), str(row["user_id"]))
        revenue = float(row["revenue_usd"])
        g["module_revenue_usd"] += revenue
        g["module_payers"].add(user_key)
        if str(row["user_id"]) in super_ids.get(str(row["pre_date"]), set()):
            g["super_r_revenue_usd"] += revenue
            g["super_r_payers"].add(user_key)

    results = []
    for (activity, version, day), g in sorted(grouped.items()):
        super_payers = len(g["super_r_payers"])
        total = g["module_revenue_usd"]
        super_total = g["super_r_revenue_usd"]
        results.append(
            {
                "activity": activity,
                "version_cohort": version,
                "lifecycle_day": f"D{day}",
                "module_revenue_usd": round(total, 2),
                "module_payers": len(g["module_payers"]),
                "super_r_revenue_usd": round(super_total, 2),
                "super_r_payers": super_payers,
                "super_r_arppu_usd": round(super_total / super_payers, 2) if super_payers else None,
                "super_r_revenue_share_pct": round(100.0 * super_total / total, 2) if total else None,
            }
        )
    return results


def main() -> int:
    manifest = {
        "datasource": DATASOURCE,
        "post_window": [POST_START, POST_END],
        "lifecycle_cutoff": CUTOFF_TS,
        "queries": {},
    }
    if os.environ.get("REBUILD_MANIFEST_ONLY") == "1":
        for name, sql in QUERIES.items():
            output_name = f"{name}.csv"
            output_path = SCRIPT_DIR / output_name
            if not output_path.exists():
                raise FileNotFoundError(f"缺少结果文件，无法重建清单: {output_name}")
            with output_path.open("r", encoding="utf-8-sig", newline="") as handle:
                row_count = sum(1 for _ in csv.DictReader(handle))
            if name == "超R卡片深度":
                executed_sql = "two-stage: rlevel名单 + 新卡服参与/资产聚合；本地集合交集，不落原始ID"
            elif name == "超R付费":
                executed_sql = "two-stage: rlevel名单 + 玩家级模块订单聚合；本地集合交集，不落原始ID"
            else:
                executed_sql = sql.strip()
            manifest["queries"][name] = {
                "rows": row_count,
                "output": output_name,
                "sql": executed_sql,
            }
        (SCRIPT_DIR / "查询清单.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2, default=str),
            encoding="utf-8",
        )
        print(f"[OK] 查询清单已由 {len(manifest['queries'])} 份现有结果重建", flush=True)
        return 0

    if not os.environ.get("DATAIN_API_KEY"):
        raise RuntimeError("DATAIN_API_KEY 未注入当前进程")

    start_at = os.environ.get("RUN_START_AT", "")
    run_only = os.environ.get("RUN_ONLY", "")
    started = not start_at
    for name, sql in QUERIES.items():
        if run_only and name != run_only:
            continue
        if not started:
            if name != start_at:
                continue
            started = True
        print(f"[RUN] {name}", flush=True)
        if name == "超R卡片深度":
            rows = run_super_r_card_depth()
            executed_sql = "two-stage: rlevel名单 + 新卡服参与/资产聚合；本地集合交集，不落原始ID"
        elif name == "超R付费":
            rows = run_super_r_payment()
            executed_sql = "two-stage: rlevel名单 + 玩家级模块订单聚合；本地集合交集，不落原始ID"
        else:
            rows = execute_sql(sql.strip(), DATASOURCE)
            executed_sql = sql.strip()
        output_name = f"{name}.csv"
        write_csv(SCRIPT_DIR / output_name, rows)
        manifest["queries"][name] = {
            "rows": len(rows),
            "output": output_name,
            "sql": executed_sql,
        }
        print(f"[OK] {name}: {len(rows)} rows", flush=True)

    (SCRIPT_DIR / "查询清单.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
