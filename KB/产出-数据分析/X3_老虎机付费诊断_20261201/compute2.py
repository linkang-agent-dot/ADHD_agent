# -*- coding: utf-8 -*-
"""老虎机诊断 资产/触达取数：星璃皮拥有、老虎机币流水、转动分布、活跃。"""
from q import q as _q
def q(name, sql):
    try:
        r = _q(name, sql); print(name, "rows", len(r["rows"]), flush=True)
    except Exception as e:
        print(name, "FAILED", repr(e)[:200], flush=True)
from compute import S82, WINDOWS, PAID, ACT_END
T0, T1 = WINDOWS["W3_老虎机"][:2]
SV = f"TRY_CAST(a.server_id AS INTEGER) IN ({S82})"
TW = f"a.partition_date BETWEEN '{T0[:10]}' AND '{T1[:10]}' AND a.created_at >= TIMESTAMP '{T0}' AND a.created_at < TIMESTAMP '{T1}'"
# 1) 星璃黑五外显：11-01~开场前获得，按 reason（这三件是黑五新外显，11 月前不存在）
if __name__ == "__main__":
    q("skin_before", f"""SELECT a.asset_id, a.reason_id, count(distinct a.user_id) u, sum(a.change_count) n
    FROM v1090.ods_user_asset a WHERE a.change_type='1' AND a.partition_date BETWEEN '2026-11-01' AND '{T0[:10]}' AND a.created_at < TIMESTAMP '{T0}'
    AND a.asset_id IN ('Item_5304403','Item_5304405','Item_5304412') AND {SV}
    GROUP BY 1,2""")
    # 1b) 窗口内获得
    q("skin_in_window", f"""SELECT a.asset_id, a.reason_id, count(distinct a.user_id) u, sum(a.change_count) n
    FROM v1090.ods_user_asset a WHERE a.change_type='1' AND {TW}
    AND a.asset_id IN ('Item_5304403','Item_5304405','Item_5304412') AND {SV} GROUP BY 1,2""")
    # 2) 老虎机币流水
    q("coin_flow", f"""SELECT a.change_type, a.reason_id, count(distinct a.user_id) u, sum(a.change_count) n
    FROM v1090.ods_user_asset a WHERE a.asset_id='Item_3791001' AND {TW} AND {SV} GROUP BY 1,2""")
    # 3) 每人消耗币数（转动次数代理）
    q("coin_spend_user", f"""SELECT a.user_id, sum(a.change_count) n FROM v1090.ods_user_asset a
    WHERE a.asset_id='Item_3791001' AND a.change_type='2' AND a.reason_id='slot_machine' AND {TW} AND {SV} GROUP BY 1""")
    # 4) 窗口活跃（登录）
    q("active_users", f"""SELECT count(distinct a.user_id) u FROM v1090.ods_user_login a WHERE {TW} AND {SV}""")
    # 5) 活动日志参与（rank 积分事件）
    q("actv_rank_users", f"""SELECT count(distinct a.user_id) u, count(*) n FROM v1090.ods_user_activity a
    WHERE a.activity_type='103791' AND {TW}""")
    # 6) 老虎机核心 SKU 逐小时收入（整期版起进脚本；期中版是临时查询）
    SLOT_IDS = ",".join("'%d'" % i for i in list(range(3791100, 3791114)) + list(range(3791121, 3791126)))
    OW = TW.replace("a.", "o.")
    q("slot_by_hour", f"""SELECT date_format(o.created_at,'%Y-%m-%d %H') h, round(sum(o.pay_price),2) rev, count(distinct o.user_id) u
    FROM v1090.ods_user_order o WHERE {PAID} AND {OW} AND TRY_CAST(o.server_id AS INTEGER) IN ({S82}) AND o.iap_id IN ({SLOT_IDS}) GROUP BY 1 ORDER BY 1""")
    # 7) 老虎机核心 SKU 逐活动日（北京 08:00 切日）收入 / 买家
    q("slot_by_day", f"""SELECT date_format(o.created_at - INTERVAL '8' HOUR,'%Y-%m-%d') d, round(sum(o.pay_price),2) rev, count(distinct o.user_id) u
    FROM v1090.ods_user_order o WHERE {PAID} AND {OW} AND TRY_CAST(o.server_id AS INTEGER) IN ({S82}) AND o.iap_id IN ({SLOT_IDS}) GROUP BY 1 ORDER BY 1""")
    # 8) 跨服榜结算：活动结束后 48h 内外显发放（5304411 至尊皮=榜前 20；5304403/05 阶段奖；5304412 头像框）
    E = ACT_END["W3_老虎机"]
    q("skin_after_end", f"""SELECT a.asset_id, a.reason_id, count(distinct a.user_id) u, sum(a.change_count) n
    FROM v1090.ods_user_asset a WHERE a.change_type='1' AND a.partition_date BETWEEN '{E[:10]}' AND '2026-12-09'
    AND a.created_at >= TIMESTAMP '{E}' AND a.created_at < TIMESTAMP '{E}' + INTERVAL '48' HOUR
    AND a.asset_id IN ('Item_5304403','Item_5304405','Item_5304411','Item_5304412') AND {SV} GROUP BY 1,2""")
    # 9) 至尊皮整窗+结算后获得者名单（对榜前 20）
    q("supreme_skin_users", f"""SELECT a.user_id, a.server_id, a.reason_id, min(a.created_at) t FROM v1090.ods_user_asset a
    WHERE a.change_type='1' AND a.partition_date BETWEEN '{T0[:10]}' AND '2026-12-09' AND a.created_at >= TIMESTAMP '{T0}'
    AND a.asset_id='Item_5304411' AND {SV} GROUP BY 1,2,3""")

