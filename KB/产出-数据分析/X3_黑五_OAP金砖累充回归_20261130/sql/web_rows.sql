-- 网页到账逐单（P0 起到最新），带「礼包闭环」配对标记 paired：同玩家同价 TOKEN 礼包单落在到账前 60s ~ 后 3s
WITH t AS (SELECT user_id, server_id, order_id, created_at, pay_price, CAST(token_amount AS bigint) g, pay_channel, currency_type
  FROM v1090.ods_user_token_money_charge
  WHERE partition_date>='{PD0}' AND created_at>=TIMESTAMP '{P0}' AND created_at<TIMESTAMP '{XE}' AND shop_type='oap' AND pay_status=1),
o AS (SELECT user_id, created_at, pay_price FROM v1090.ods_user_order
  WHERE partition_date>='{PD0}' AND pay_status=1 AND currency_type='TOKEN'
    AND created_at>=TIMESTAMP '{P0}' - interval '2' minute AND created_at<TIMESTAMP '{XE}')
SELECT t.user_id, t.server_id, t.order_id, CAST(t.created_at AS varchar) ts, t.pay_price, t.g, t.pay_channel, t.currency_type,
  max(CASE WHEN o.user_id IS NOT NULL THEN 1 ELSE 0 END) paired
FROM t LEFT JOIN o ON o.user_id=t.user_id AND abs(o.pay_price-t.pay_price)<0.001
  AND o.created_at BETWEEN t.created_at - interval '60' second AND t.created_at + interval '3' second
GROUP BY 1,2,3,4,5,6,7,8
