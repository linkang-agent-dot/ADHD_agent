SELECT iap_id,max(iap_id_name) name,max(iap_price) price,max(iap_type) type
FROM v1090.dim_iap WHERE regexp_like(iap_id_name,'金字塔|柔情海湾|主城|岛屿|月影华裳|赛米拉|黑潮舰长')
GROUP BY 1 ORDER BY 1