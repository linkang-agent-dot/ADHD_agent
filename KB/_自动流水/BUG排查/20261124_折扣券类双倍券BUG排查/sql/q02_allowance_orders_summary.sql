SELECT iap_id, currency_type, pay_status, pay_price, count(*) orders, count(distinct user_id) users, sum(pay_price) sum_pay_price, min(created_at) first_at, max(created_at) last_at, max(attribute1) sample_attr1
FROM iceberg.v1090.ods_user_order
WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-24'
  AND iap_id IN ('130195','130196','130197','130198','130199','30001','207104','207106','207108','207110','207112','208503','208504','208505','208506','208507','280002','280004','280005','3791101','3791102','3791103','3791104','3791105')
GROUP BY 1,2,3,4 ORDER BY 1,2,3,4
