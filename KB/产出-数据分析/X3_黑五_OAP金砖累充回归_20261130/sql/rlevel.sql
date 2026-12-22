-- 官方 R 级快照：活动开始前一天（11-22），只取 P0 以来有真金付费（订单或网页到账）的人
SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info
WHERE partition_date=CAST(date(TIMESTAMP '{S}') - interval '1' day AS varchar)
  AND user_id IN (
    SELECT DISTINCT user_id FROM v1090.ods_user_token_money_charge
      WHERE partition_date>='{PD0}' AND shop_type='oap' AND pay_status=1 AND created_at>=TIMESTAMP '{P0}' AND created_at<TIMESTAMP '{E}'
    UNION
    SELECT DISTINCT user_id FROM v1090.ods_user_order
      WHERE partition_date>='{PD0}' AND pay_status=1 AND actual_charge>0 AND currency_type<>'TOKEN' AND created_at>=TIMESTAMP '{P0}' AND created_at<TIMESTAMP '{E}')
