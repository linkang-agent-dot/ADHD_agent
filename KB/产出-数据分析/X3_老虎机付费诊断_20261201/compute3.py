# -*- coding: utf-8 -*-
"""星璃英雄拥有（皮肤前置）：窗口付费玩家里多少人在开场前拥有星璃（Item_50044 及晋升形态 Item_50044x 获得记录）。"""
import json
from compute2 import q, S82, T0
q("xingli_hero_owners", f"""SELECT DISTINCT a.user_id FROM v1090.ods_user_asset a
WHERE a.change_type='1' AND a.partition_date <= '{T0[:10]}' AND a.created_at < TIMESTAMP '{T0}'
AND substr(a.asset_id,1,10)='Item_50044' AND TRY_CAST(a.server_id AS INTEGER) IN ({S82})""")
