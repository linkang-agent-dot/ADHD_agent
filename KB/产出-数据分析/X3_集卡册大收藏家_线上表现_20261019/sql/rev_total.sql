SELECT count(distinct user_id) payers, sum(pay_price) rev FROM v1090.ods_user_order WHERE pay_status=1 AND partition_date BETWEEN '2026-09-21' AND '2026-10-18'
