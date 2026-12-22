SELECT discount,shop_type,count(*) n FROM iceberg.v1090.ods_user_order
 WHERE partition_date BETWEEN '2026-10-03' AND '2026-11-01' AND pay_status=1 AND actual_charge>0 GROUP BY 1,2