"""折扣券一期回归取数（只读）。换期复跑：改 W0/W1/PRE0/AO/SKU 价表。北京时间。"""
from q import q
AO = '103745'
W0, W1 = '2026-11-26 08:00:00', '2026-11-29 08:00:00'      # 本期窗口（北京）= iGame UTC 11-26 00:00~11-28 23:59:59
PRE0 = '2026-11-23 08:00:00'                                # 同长前窗 3 天
# 挂券 SKU：(pack, 原价, 折后价, 券)  —— 真源 PackAllowance + Pack.Allowance @master 5eb3d0f2c07
SKU = [('207104',4.99,3.99,1278),('207106',9.99,7.99,1278),('207108',19.99,14.99,1279),('207110',49.99,34.99,1279),('207112',99.99,74.99,1279),
       ('208503',4.99,3.99,1278),('208504',9.99,7.99,1278),('208505',19.99,14.99,1279),('208506',49.99,34.99,1279),('208507',99.99,74.99,1279),
       ('280002',19.99,14.99,1279),('280004',49.99,34.99,1279),('280005',99.99,74.99,1279)]
skuv = ",".join(f"('{p}',{lp},{dp},{c})" for p,lp,dp,c in SKU)
SRV = f"""srv AS (SELECT DISTINCT server_id FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-26' AND '2026-11-29'
   AND asset_id='Item_1278' AND reason_id='activity_reward' AND change_type='1' AND created_at>=TIMESTAMP '{W0}' AND created_at<TIMESTAMP '{W1}')"""
ORD = f"""ord AS (SELECT o.user_id,o.server_id,o.iap_id,o.pay_price,o.created_at,lower(o.currency_type) cur FROM v1090.ods_user_order o JOIN srv s ON o.server_id=s.server_id
   WHERE o.partition_date BETWEEN '2026-11-12' AND '2026-11-30' AND o.pay_status=1 AND o.actual_charge>0)"""
SKUT = f"sku AS (SELECT * FROM (VALUES {skuv}) AS t(pack,lp,dp,cp))"

def main():
    # 1) 挂券 SKU 逐游戏日（北京 08:00 切日）销量：原价单 vs 折后单
    q(f"""WITH {SRV},{ORD},{SKUT}
    SELECT date(o.created_at - INTERVAL '8' HOUR) gd, o.iap_id, count(*) n, count(DISTINCT o.user_id) u, sum(o.pay_price) rev,
      sum(CASE WHEN o.pay_price < s.lp-0.01 THEN 1 ELSE 0 END) n_disc, sum(CASE WHEN o.pay_price < s.lp-0.01 THEN o.pay_price ELSE 0 END) rev_disc,
      sum(CASE WHEN o.pay_price < s.lp-0.01 THEN s.lp-o.pay_price ELSE 0 END) give
    FROM ord o JOIN sku s ON o.iap_id=s.pack WHERE o.created_at>=TIMESTAMP '2026-11-12 08:00:00'
    GROUP BY 1,2 ORDER BY 1,2""", "sku_daily")

    # 2) 逐人：前窗/本窗总付费、挂券SKU、折后单、领券/用券/返券、段前累计付费（固定档 R 级用）
    q(f"""WITH {SRV},{ORD},{SKUT},
    w AS (SELECT o.user_id, max(o.server_id) server_id,
      sum(CASE WHEN o.created_at>=TIMESTAMP '{W0}' AND o.created_at<TIMESTAMP '{W1}' THEN o.pay_price ELSE 0 END) win_pay,
      sum(CASE WHEN o.created_at>=TIMESTAMP '{PRE0}' AND o.created_at<TIMESTAMP '{W0}' THEN o.pay_price ELSE 0 END) pre_pay,
      sum(CASE WHEN o.created_at>=TIMESTAMP '{W0}' AND o.created_at<TIMESTAMP '{W1}' AND s.pack IS NOT NULL THEN o.pay_price ELSE 0 END) win_cov,
      sum(CASE WHEN o.created_at>=TIMESTAMP '{PRE0}' AND o.created_at<TIMESTAMP '{W0}' AND s.pack IS NOT NULL THEN o.pay_price ELSE 0 END) pre_cov,
      sum(CASE WHEN o.created_at>=TIMESTAMP '{W0}' AND o.created_at<TIMESTAMP '{W1}' AND o.pay_price < s.lp-0.01 THEN 1 ELSE 0 END) n_disc,
      sum(CASE WHEN o.created_at>=TIMESTAMP '{W0}' AND o.created_at<TIMESTAMP '{W1}' AND o.pay_price < s.lp-0.01 THEN o.pay_price ELSE 0 END) rev_disc,
      sum(CASE WHEN o.created_at>=TIMESTAMP '{W0}' AND o.created_at<TIMESTAMP '{W1}' AND o.pay_price < s.lp-0.01 THEN s.lp-o.pay_price ELSE 0 END) give,
      sum(CASE WHEN o.created_at>=TIMESTAMP '{W0}' AND o.created_at<TIMESTAMP '{W1}' AND s.pack IS NOT NULL AND o.pay_price >= s.lp-0.01 THEN 1 ELSE 0 END) n_full_cov,
      sum(CASE WHEN o.created_at>=TIMESTAMP '{W0}' AND o.created_at<TIMESTAMP '{W1}' AND o.cur='token' THEN o.pay_price ELSE 0 END) win_token
      FROM ord o LEFT JOIN sku s ON o.iap_id=s.pack GROUP BY 1),
    a AS (SELECT user_id,
      max(CASE WHEN reason_id='activity_reward' AND change_type='1' THEN 1 ELSE 0 END) claimed,
      sum(CASE WHEN reason_id='buy_gift' AND change_type='2' AND asset_id='Item_1278' THEN cast(change_count AS bigint) ELSE 0 END) use78,
      sum(CASE WHEN reason_id='buy_gift' AND change_type='2' AND asset_id='Item_1279' THEN cast(change_count AS bigint) ELSE 0 END) use79,
      sum(CASE WHEN reason_id='coupon_rebate' THEN cast(change_count AS bigint) ELSE 0 END) rebate,
      sum(CASE WHEN reason_id='item_op_activity_close_item_recycle' THEN cast(change_count AS bigint) ELSE 0 END) recyc
      FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-26' AND '2026-11-30' AND asset_id IN ('Item_1278','Item_1279')
      AND created_at>=TIMESTAMP '{W0}' AND created_at<TIMESTAMP '2026-11-30 08:00:00' GROUP BY 1),
    life AS (SELECT o.user_id, sum(o.pay_price) ltv FROM v1090.ods_user_order o WHERE o.partition_date<='2026-11-26' AND o.pay_status=1 AND o.actual_charge>0
      AND o.created_at<TIMESTAMP '{W0}' GROUP BY 1),
    u AS (SELECT user_id FROM w WHERE win_pay>0 OR pre_pay>0 UNION SELECT user_id FROM a)
    SELECT u.user_id, coalesce(w.win_pay,0) win_pay, coalesce(w.pre_pay,0) pre_pay, coalesce(w.win_cov,0) win_cov, coalesce(w.pre_cov,0) pre_cov,
      coalesce(w.n_disc,0) n_disc, coalesce(w.rev_disc,0) rev_disc, coalesce(w.give,0) give, coalesce(w.n_full_cov,0) n_full_cov, coalesce(w.win_token,0) win_token,
      coalesce(a.claimed,0) claimed, coalesce(a.use78,0) use78, coalesce(a.use79,0) use79, coalesce(a.rebate,0) rebate, coalesce(a.recyc,0) recyc, coalesce(l.ltv,0) ltv
    FROM u LEFT JOIN w ON u.user_id=w.user_id LEFT JOIN a ON u.user_id=a.user_id LEFT JOIN life l ON u.user_id=l.user_id""", "user_panel", limit=60000)

    # 3) 活跃（同 82 服，两窗）
    q(f"""WITH {SRV}
    SELECT CASE WHEN l.created_at>=TIMESTAMP '{W0}' THEN 'win' ELSE 'pre' END wk, count(DISTINCT l.user_id) dau_u
    FROM v1090.ods_user_login l JOIN srv s ON l.server_id=s.server_id
    WHERE l.partition_date BETWEEN '2026-11-23' AND '2026-11-29' AND l.created_at>=TIMESTAMP '{PRE0}' AND l.created_at<TIMESTAMP '{W1}' GROUP BY 1""", "active")
    q(f"WITH {SRV} SELECT count(*) n FROM srv", "srv_count")

if __name__=="__main__":
    main()
