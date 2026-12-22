WITH m(asset_id, mins, cat) AS (VALUES ('Item_11001',1,'gen'),('Item_11002',5,'gen'),('Item_11003',30,'gen'),('Item_11004',60,'gen'),('Item_11005',180,'gen'),('Item_11006',480,'gen'),('Item_11011',1,'build'),('Item_11012',5,'build'),('Item_11013',30,'build'),('Item_11014',60,'build'),('Item_11015',180,'build'),('Item_11016',480,'build'),('Item_11021',1,'train'),('Item_11022',5,'train'),('Item_11023',30,'train'),('Item_11024',60,'train'),('Item_11025',180,'train'),('Item_11026',480,'train'),('Item_11031',1,'research'),('Item_11032',5,'research'),('Item_11033',30,'research'),('Item_11034',60,'research'),('Item_11035',180,'research'),('Item_11036',480,'research'),('Item_11041',1,'heal'),('Item_11042',5,'heal'),('Item_11043',30,'heal'),('Item_11044',60,'heal'),('Item_11045',180,'heal'),('Item_11046',480,'heal')),
gm(reason_id, cat) AS (VALUES ('UpgradeBuilding','build'),('FinishUpgradeBuilding','build'),('tech_research','research'),('tech_speed_up_research','research'),('start_recruit_soldier','train'),('finish_recruit_soldier','train'),('start_cure_soldier','heal'),('speed_up_cure_soldier','heal')),
ev AS (
 SELECT a.user_id, a.created_at, m.cat, 'item' src,
  CASE WHEN a.change_type='2' THEN 1 ELSE -1 END * TRY_CAST(a.change_count AS bigint) * m.mins AS mins
 FROM v1090.ods_user_asset a JOIN m ON a.asset_id=m.asset_id
 WHERE a.partition_date BETWEEN '2026-10-06' AND '2026-10-18'
  AND ((a.change_type='2' AND a.reason_id='speed_up') OR (a.change_type='1' AND a.reason_id='speed_up_return'))
 UNION ALL
 SELECT a.user_id, a.created_at, gm.cat, 'gem', TRY_CAST(a.change_count AS bigint)/13.333333
 FROM v1090.ods_user_asset a JOIN gm ON a.reason_id=gm.reason_id
 WHERE a.partition_date BETWEEN '2026-10-06' AND '2026-10-18' AND a.asset_id='Item_1002' AND a.change_type='2'
),
gain AS (
 SELECT a.user_id, sum(TRY_CAST(a.change_count AS bigint)*m.mins) g
 FROM v1090.ods_user_asset a JOIN m ON a.asset_id=m.asset_id
 WHERE a.partition_date BETWEEN '2026-10-06' AND '2026-10-18' AND a.change_type='1' AND a.reason_id NOT IN ('speed_up_return','ItemOPSpeedUpFailedReturn')
 GROUP BY 1),
stock AS (
 SELECT b.user_id, sum(TRY_CAST(b.balance AS bigint)*m.mins) s
 FROM v1090.dl_active_user_asset_balance_d b JOIN m ON b.asset_id=m.asset_id
 WHERE b.partition_date='2026-10-18' GROUP BY 1),
act AS (SELECT user_id, count(distinct partition_date) ad FROM v1090.dl_user_login_sum WHERE partition_date BETWEEN '2026-10-06' AND '2026-10-18' GROUP BY 1),
lv AS (SELECT user_id, max_by(base_level, partition_date) bl FROM v1090.dl_user_basic_info_d WHERE partition_date BETWEEN '2026-10-06' AND '2026-10-18' GROUP BY 1),
gd AS (SELECT DISTINCT user_id FROM v1090.dl_guild_info_sum WHERE partition_date BETWEEN '2026-10-06' AND '2026-10-18'),
pay AS (SELECT user_id, pay_price FROM v1090.dl_user_pay_info WHERE partition_date='2026-10-18'),
c AS (
 SELECT act.user_id, act.ad, lv.bl,
  CASE WHEN lv.bl BETWEEN 10 AND 17 THEN 'A_HQ10-17' WHEN lv.bl BETWEEN 18 AND 22 THEN 'B_HQ18-22' ELSE 'C_HQ23+' END tier,
  CASE WHEN coalesce(pay.pay_price,0)>0 THEN 'paid' ELSE 'free' END pf
 FROM act JOIN lv ON act.user_id=lv.user_id JOIN gd ON gd.user_id=act.user_id LEFT JOIN pay ON pay.user_id=act.user_id
 WHERE lv.bl>=10),
u AS (
 SELECT c.user_id, c.tier, c.pf, c.ad,
  coalesce(sum(ev.mins),0) tot,
  coalesce(sum(CASE WHEN ev.src='item' THEN ev.mins END),0) tot_item,
  coalesce(sum(CASE WHEN ev.cat='gen' THEN ev.mins END),0) gen,
  coalesce(sum(CASE WHEN ev.cat='build' THEN ev.mins END),0) build,
  coalesce(sum(CASE WHEN ev.cat='research' THEN ev.mins END),0) research,
  coalesce(sum(CASE WHEN ev.cat='train' THEN ev.mins END),0) train,
  coalesce(sum(CASE WHEN ev.cat='heal' THEN ev.mins END),0) heal,
  coalesce(sum(CASE WHEN ev.src='gem' THEN ev.mins END),0) gem
 FROM c LEFT JOIN ev ON ev.user_id=c.user_id GROUP BY 1,2,3,4),
u2 AS (SELECT u.*, coalesce(gain.g,0) g, coalesce(stock.s,0) s FROM u LEFT JOIN gain ON gain.user_id=u.user_id LEFT JOIN stock ON stock.user_id=u.user_id),
l AS (SELECT u2.*, lab FROM u2 CROSS JOIN UNNEST(ARRAY['0_ALL', tier, tier||'_'||pf, 'P_'||pf]) t(lab))
SELECT lab, count(*) n, round(avg(ad),1) ad,
 round(count_if(tot>0)*1.0/count(*),3) consumer_rate,
 round(avg(tot/ad)) tot_d, round(avg(tot_item/ad)) item_d, round(avg(gem/ad)) gem_d,
 round(avg(gen/ad)) gen_d, round(avg(build/ad)) build_d, round(avg(research/ad)) res_d, round(avg(train/ad)) train_d, round(avg(heal/ad)) heal_d,
 round(approx_percentile(IF(tot>0, tot/ad, NULL),0.5)) p50, round(approx_percentile(IF(tot>0, tot/ad, NULL),0.75)) p75, round(approx_percentile(IF(tot>0, tot/ad, NULL),0.9)) p90,
 round(approx_percentile(IF(tot_item>0, tot_item/ad, NULL),0.5)) ip50, round(approx_percentile(IF(tot_item>0, tot_item/ad, NULL),0.9)) ip90,
 round(avg(g/ad)) gain_d, round(approx_percentile(g/ad,0.5)) gain_p50,
 round(avg(s)) stock_avg, round(approx_percentile(s,0.5)) stock_p50, round(approx_percentile(s,0.9)) stock_p90,
 round(avg(s)/nullif(avg(tot_item/ad),0),1) runway_d
FROM l GROUP BY 1 ORDER BY 1
