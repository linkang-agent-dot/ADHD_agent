# -*- coding: utf-8 -*-
"""对照期触达：W1 福箱（钥匙 1242 消耗人数）/ 万圣段3 弹弹乐（弹珠 1214 消耗人数）/ W2 挖孔（铲 8501001）+ 各窗口登录活跃。"""
from compute2 import q
from compute import WINDOWS, PAID
ITEM = {"W1_福箱": "Item_1242", "万圣段3_弹珠": "Item_1214", "W2_挖孔": "Item_8501001"}
if __name__ == "__main__":
    for k, it in ITEM.items():
        t0, t1, _, sv = WINDOWS[k]
        TW = f"a.partition_date BETWEEN '{t0[:10]}' AND '{t1[:10]}' AND a.created_at >= TIMESTAMP '{t0}' AND a.created_at < TIMESTAMP '{t1}' AND TRY_CAST(a.server_id AS INTEGER) IN ({sv})"
        q(f"use_{k}", f"SELECT a.change_type, a.reason_id, count(distinct a.user_id) u, sum(a.change_count) n FROM v1090.ods_user_asset a WHERE a.asset_id='{it}' AND {TW} GROUP BY 1,2")
        q(f"active_{k}", f"SELECT count(distinct a.user_id) u FROM v1090.ods_user_login a WHERE {TW}")
    # 万圣弹弹乐整周逐日（北京 08:00 切日）
    t0, t1, _, sv = WINDOWS["万圣段3_弹珠"]
    HW_IDS = ",".join("'%s'" % i for i in ['212102','212104','212106','212108','212110','212112','130096','130097','130098','130099','130100'])
    q("pinball_full_by_day", f"""SELECT date_format(o.created_at - INTERVAL '8' HOUR,'%Y-%m-%d') d, round(sum(o.pay_price),2) rev, count(distinct o.user_id) u
    FROM v1090.ods_user_order o WHERE {PAID} AND o.partition_date BETWEEN '{t0[:10]}' AND '{t1[:10]}'
    AND o.created_at >= TIMESTAMP '{t0}' AND o.created_at < TIMESTAMP '{t1}' AND TRY_CAST(o.server_id AS INTEGER) IN ({sv})
    AND o.iap_id IN ({HW_IDS}) GROUP BY 1 ORDER BY 1""")

