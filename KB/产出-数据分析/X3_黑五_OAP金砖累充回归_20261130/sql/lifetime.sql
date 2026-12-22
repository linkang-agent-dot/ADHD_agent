-- 段前（活动开始前）终身真金 = 非 TOKEN 订单 + 网页到账（礼包/金砖/月卡），用于 R 级兜底（官方快照里没有的人）
WITH u AS (
  SELECT DISTINCT user_id FROM v1090.ods_user_token_money_charge
    WHERE partition_date>='{PD0}' AND shop_type='oap' AND pay_status=1 AND created_at>=TIMESTAMP '{P0}' AND created_at<TIMESTAMP '{E}'
  UNION
  SELECT DISTINCT user_id FROM v1090.ods_user_order
    WHERE partition_date>='{PD0}' AND pay_status=1 AND actual_charge>0 AND currency_type<>'TOKEN' AND created_at>=TIMESTAMP '{P0}' AND created_at<TIMESTAMP '{E}'),
a AS (SELECT user_id, sum(pay_price) v FROM v1090.ods_user_order
  WHERE pay_status=1 AND actual_charge>0 AND currency_type<>'TOKEN' AND created_at<TIMESTAMP '{S}' AND user_id IN (SELECT user_id FROM u) GROUP BY 1),
b AS (SELECT user_id, sum(pay_price) v FROM v1090.ods_user_token_money_charge
  WHERE partition_date>='2026-05-01' AND shop_type='oap' AND pay_status=1 AND created_at<TIMESTAMP '{S}' AND user_id IN (SELECT user_id FROM u) GROUP BY 1)
SELECT COALESCE(a.user_id, b.user_id) user_id, COALESCE(a.v, 0) iap, COALESCE(b.v, 0) web
FROM a FULL OUTER JOIN b ON a.user_id=b.user_id
