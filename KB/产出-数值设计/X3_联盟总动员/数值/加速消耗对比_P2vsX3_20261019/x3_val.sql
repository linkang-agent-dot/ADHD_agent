WITH m(asset_id, mins, cat) AS (VALUES ('Item_11001',1,'gen'),('Item_11002',5,'gen'),('Item_11003',30,'gen'),('Item_11004',60,'gen'),('Item_11005',180,'gen'),('Item_11006',480,'gen'),('Item_11011',1,'build'),('Item_11012',5,'build'),('Item_11013',30,'build'),('Item_11014',60,'build'),('Item_11015',180,'build'),('Item_11016',480,'build'),('Item_11021',1,'train'),('Item_11022',5,'train'),('Item_11023',30,'train'),('Item_11024',60,'train'),('Item_11025',180,'train'),('Item_11026',480,'train'),('Item_11031',1,'research'),('Item_11032',5,'research'),('Item_11033',30,'research'),('Item_11034',60,'research'),('Item_11035',180,'research'),('Item_11036',480,'research'),('Item_11041',1,'heal'),('Item_11042',5,'heal'),('Item_11043',30,'heal'),('Item_11044',60,'heal'),('Item_11045',180,'heal'),('Item_11046',480,'heal')),
o AS (SELECT iap_id, count(*) n_ord, avg(pay_price) price, sum(pay_price) rev FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-10-06' AND '2026-10-18' AND pay_status=1 GROUP BY 1),
g AS (SELECT a.reason_sub_id iap_id,
  sum(CASE WHEN m.asset_id IS NOT NULL THEN TRY_CAST(a.change_count AS bigint)*m.mins ELSE 0 END) spd_min,
  sum(CASE WHEN a.asset_id='Item_1002' THEN TRY_CAST(a.change_count AS bigint) ELSE 0 END) gems,
  count(distinct a.asset_id) n_assets
 FROM v1090.ods_user_asset a LEFT JOIN m ON m.asset_id=a.asset_id
 WHERE a.partition_date BETWEEN '2026-10-06' AND '2026-10-18' AND a.change_type='1' AND a.reason_id='buy_gift'
 GROUP BY 1)
SELECT g.iap_id, o.n_ord, round(o.price,2) price, round(o.rev) rev, g.n_assets, round(g.spd_min*1.0/o.n_ord) spd_min_per, round(g.gems*1.0/o.n_ord) gems_per,
 round(g.spd_min/60.0/o.rev,2) h_per_usd, round(g.gems/o.rev) gems_per_usd
FROM g JOIN o ON o.iap_id=g.iap_id WHERE g.spd_min>0 ORDER BY o.rev DESC
