SELECT user_id, server_id, locale_language, country, created_at FROM (
 SELECT user_id, server_id, locale_language, country, created_at,
  row_number() over (partition by user_id order by created_at desc) rn
 FROM iceberg.v1090.ods_user_login
 WHERE user_id IN ('2410187','1859440') AND created_at >= timestamp '2026-11-20 00:00:00'
) t WHERE rn=1
