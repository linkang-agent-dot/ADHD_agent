"""万圣同周期对照（只读）。
1) 万圣节日窗内有没有券：券道具流水 + 挂 Allowance 的包是否有折后价单 + 13 个挂券 SKU 是否有低于原价的单。
2) 同周期对齐：黑五 D13~D15（11-26~28，周四~周六）↔ 万圣 D13~D15（10-29~31，周四~周六）；节日 D0 = 黑五 11-13 / 万圣 10-16（北京 08:00 起算）。
   各节日自己的前 3 天（D10~D12）作窗前对照。服段：各自全服段（黑五 82 服 / 万圣 102 服清单）+ 共同服段。
"""
import json, os
from q import q, HERE
from q1_fetch import SKU, SRV
SKUS = ",".join(f"'{p}'" for p, *_ in SKU)
skuv = ",".join(f"('{p}',{lp})" for p, lp, dp, c in SKU)
HW102 = json.load(open(os.path.join(HERE, 'hw_servers_102.json')))
HWV = ",".join(f"'{s}'" for s in HW102)

WINS = {  # 名称: (开始, 结束, 分区起, 分区止)
    'bf_win': ('2026-11-26 08:00:00', '2026-11-29 08:00:00', '2026-11-26', '2026-11-29'),
    'bf_pre': ('2026-11-23 08:00:00', '2026-11-26 08:00:00', '2026-11-23', '2026-11-26'),
    'hw_win': ('2026-10-29 08:00:00', '2026-11-01 08:00:00', '2026-10-29', '2026-11-01'),
    'hw_pre': ('2026-10-26 08:00:00', '2026-10-29 08:00:00', '2026-10-26', '2026-10-29'),
}


def main():
    # 1) 万圣有没有券
    q(f"""SELECT asset_id, reason_id, change_type, count(*) n, count(DISTINCT user_id) u FROM v1090.ods_user_asset
      WHERE partition_date BETWEEN '2026-10-16' AND '2026-11-07' AND asset_id IN ('Item_999998','Item_1277','Item_1278','Item_1279','Item_3740000')
      GROUP BY 1,2,3""", 'hw_coupon_assets')
    q(f"""SELECT o.iap_id, o.pay_price, count(*) n FROM v1090.ods_user_order o JOIN (VALUES {skuv}) AS s(pack,lp) ON o.iap_id=s.pack
      WHERE o.partition_date BETWEEN '2026-10-16' AND '2026-11-07' AND o.pay_status=1 AND o.actual_charge>0 GROUP BY 1,2 ORDER BY 1,2""", 'hw_sku_prices')
    q(f"""SELECT o.iap_id, o.pay_price, count(*) n FROM v1090.ods_user_order o
      WHERE o.partition_date BETWEEN '2026-10-16' AND '2026-11-07' AND o.pay_status=1 AND o.actual_charge>0 AND o.iap_id='30001' GROUP BY 1,2""", 'hw_30001_prices')
    q(f"""SELECT json_extract_scalar(attribute1,'$.activityCfgID') cfg, count(DISTINCT user_id) u, min(created_at) mn, max(created_at) mx
      FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-10-16' AND '2026-11-07'
      AND json_extract_scalar(attribute1,'$.activityCfgID') IN ('101024','103740','103741','103745') GROUP BY 1""", 'hw_coupon_actv')
    # 2) 同周期：各窗 × 服段
    bf82 = [r['server_id'] for r in q(f"WITH {SRV} SELECT server_id FROM srv", 'bf82_list')]
    common = sorted(set(bf82) & set(HW102))
    json.dump(dict(bf82=sorted(bf82), hw102=HW102, common=common), open(os.path.join(HERE, 'raw', 'server_sets.json'), 'w'), indent=1)
    sets = {'bf82': bf82, 'hw102': HW102, 'common': common}
    plan = [('bf_win', 'bf82'), ('bf_pre', 'bf82'), ('hw_win', 'hw102'), ('hw_pre', 'hw102'),
            ('bf_win', 'common'), ('bf_pre', 'common'), ('hw_win', 'common'), ('hw_pre', 'common')]
    sel = []
    for w, ss in plan:
        a, b, p0, p1 = WINS[w]
        sv = ",".join(f"'{s}'" for s in sets[ss])
        sel.append(f"""SELECT '{w}' wk, '{ss}' ss,
          (SELECT count(DISTINCT user_id) FROM v1090.ods_user_login WHERE partition_date BETWEEN '{p0}' AND '{p1}' AND created_at>=TIMESTAMP '{a}' AND created_at<TIMESTAMP '{b}' AND server_id IN ({sv})) active,
          count(DISTINCT o.user_id) payers, sum(o.pay_price) rev,
          count(DISTINCT CASE WHEN s.pack IS NOT NULL THEN o.user_id END) cov_buyers,
          sum(CASE WHEN s.pack IS NOT NULL THEN o.pay_price ELSE 0 END) cov_rev,
          sum(CASE WHEN s.pack IS NOT NULL THEN 1 ELSE 0 END) cov_orders,
          sum(CASE WHEN s.pack IS NOT NULL THEN s.lp ELSE 0 END) cov_listval
        FROM v1090.ods_user_order o LEFT JOIN (VALUES {skuv}) AS s(pack,lp) ON o.iap_id=s.pack
        WHERE o.partition_date BETWEEN '{p0}' AND '{p1}' AND o.pay_status=1 AND o.actual_charge>0
          AND o.created_at>=TIMESTAMP '{a}' AND o.created_at<TIMESTAMP '{b}' AND o.server_id IN ({sv})""")
    q(" UNION ALL ".join(sel), 'hw_compare')
    # 逐 SKU（万圣同周期 vs 黑五，各自全服段）
    sel = []
    for w, ss in [('bf_win', 'bf82'), ('hw_win', 'hw102'), ('hw_pre', 'hw102')]:
        a, b, p0, p1 = WINS[w]
        sv = ",".join(f"'{s}'" for s in sets[ss])
        sel.append(f"""SELECT '{w}' wk, o.iap_id, count(*) n, count(DISTINCT o.user_id) u, sum(o.pay_price) rev FROM v1090.ods_user_order o
          WHERE o.partition_date BETWEEN '{p0}' AND '{p1}' AND o.pay_status=1 AND o.actual_charge>0 AND o.iap_id IN ({SKUS})
          AND o.created_at>=TIMESTAMP '{a}' AND o.created_at<TIMESTAMP '{b}' AND o.server_id IN ({sv}) GROUP BY 1,2""")
    q(" UNION ALL ".join(sel), 'hw_sku_window')
    # 同周期在开的玩法（参与口径，用于说明可比性）：大富翁 / 挖孔 / 猜酒杯 / 弹珠
    q(f"""SELECT json_extract_scalar(attribute1,'$.activityCfgID') cfg, min(created_at) mn, max(created_at) mx, count(DISTINCT user_id) u
      FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-10-26' AND '2026-11-01'
      AND json_extract_scalar(attribute1,'$.activityCfgID') IN ('102814','102815','102816','102817','102813','102812','108501','108502','101042','106031')
      GROUP BY 1""", 'hw_modules')


if __name__ == '__main__':
    main()
