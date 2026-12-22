-- X3 网页买金砖逐人 10 天累计 + R 级（TRINO_HF, v1090），用于套返利表估达成与成本。2026-10-23
SELECT a.user_id, sum(CAST(a.change_count AS double)) g, max(r.rlevel) rl
FROM v1090.ods_user_asset a
LEFT JOIN (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='2026-10-12') r ON r.user_id=a.user_id
WHERE a.partition_date BETWEEN '2026-10-13' AND '2026-10-22' AND a.change_type='1' AND a.asset_id='Item_1700' AND a.reason_id='web_charge'
GROUP BY 1;
-- 返利计算：按段 (门槛_k - 门槛_{k-1}) × 本段返利率 累加（见草案 §六）
