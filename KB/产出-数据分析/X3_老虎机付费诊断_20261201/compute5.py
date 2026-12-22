# -*- coding: utf-8 -*-
"""分服触达：每服 登录活跃 / 拿到老虎机币 / 转过老虎机 人数（查是否有服整体没开 / 没进 DLC）。"""
from compute2 import q, S82, TW, SV
if __name__ == "__main__":
    q("by_server_reach", f"""
    WITH act AS (SELECT a.server_id s, count(distinct a.user_id) u FROM v1090.ods_user_login a WHERE {TW} AND {SV} GROUP BY 1),
    got AS (SELECT a.server_id s, count(distinct a.user_id) u FROM v1090.ods_user_asset a WHERE a.asset_id='Item_3791001' AND a.change_type='1' AND {TW} AND {SV} GROUP BY 1),
    spin AS (SELECT a.server_id s, count(distinct a.user_id) u FROM v1090.ods_user_asset a WHERE a.asset_id='Item_3791001' AND a.change_type='2' AND a.reason_id='slot_machine' AND {TW} AND {SV} GROUP BY 1)
    SELECT act.s, act.u active, coalesce(got.u,0) got, coalesce(spin.u,0) spin FROM act LEFT JOIN got ON act.s=got.s LEFT JOIN spin ON act.s=spin.s ORDER BY 1""")
