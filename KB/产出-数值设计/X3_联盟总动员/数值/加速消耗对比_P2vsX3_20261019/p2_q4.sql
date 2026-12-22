WITH m(asset_id, mins, cat) AS (VALUES ('11111101',1,'gen'),('11111102',5,'gen'),('11111103',10,'gen'),('11111104',15,'gen'),('11111105',60,'gen'),('11111106',120,'gen'),('11111107',480,'gen'),('11111108',720,'gen'),('11111109',1440,'gen'),('11111110',4320,'gen'),('11111111',10080,'gen'),('11111121',1,'build'),('11111122',5,'build'),('11111123',10,'build'),('11111124',15,'build'),('11111125',30,'build'),('11111126',60,'build'),('11111127',120,'build'),('11111128',480,'build'),('11111129',720,'build'),('11111130',1440,'build'),('11111131',1,'research'),('11111132',5,'research'),('11111133',10,'research'),('11111134',15,'research'),('11111135',30,'research'),('11111136',60,'research'),('11111137',120,'research'),('11111138',480,'research'),('11111139',720,'research'),('11111140',1440,'research'),('11111141',1,'heal'),('11111142',5,'heal'),('11111143',10,'heal'),('11111144',15,'heal'),('11111145',30,'heal'),('11111146',60,'heal'),('11111147',120,'heal'),('11111148',480,'heal'),('11111149',720,'heal'),('11111150',1440,'heal'),('11111151',1,'train'),('11111152',5,'train'),('11111153',10,'train'),('11111154',15,'train'),('11111155',30,'train'),('11111156',60,'train'),('11111157',120,'train'),('11111158',480,'train'),('11111159',720,'train'),('11111160',1440,'train'),('11111165',4320,'build'),('11111166',10080,'build'),('11111167',4320,'research'),('11111168',10080,'research'),('11111169',4320,'heal'),('11111170',10080,'heal'),('11111171',4320,'train'),('11111172',10080,'train'),('11111173',1,'gene'),('11111174',5,'gene'),('11111175',10,'gene'),('11111176',15,'gene'),('11111177',30,'gene'),('11111178',60,'gene'),('11111179',120,'gene'),('11111180',480,'gene'),('11111181',720,'gene'),('11111182',1440,'gene')),
rm(reason_id, cat) AS (VALUES ('building_upgrade','build'),('research_upgrade','research'),('troop_train','train'),('troop_heal','heal'),('mecha_cure','heal'),('auto_acceleration_cost','auto')),
ev AS (
 SELECT a.user_id, a.created_at, rm.cat, 'item' src, TRY_CAST(a.change_count AS bigint) * m.mins AS mins
 FROM v1041.ods_user_asset a JOIN m ON a.asset_id=m.asset_id JOIN rm ON rm.reason_id=a.reason_id
 WHERE a.partition_date BETWEEN '2026-10-06' AND '2026-10-18' AND a.change_type='2'
),
gain AS (
 SELECT a.user_id, sum(TRY_CAST(a.change_count AS bigint)*m.mins) g
 FROM v1041.ods_user_asset a JOIN m ON a.asset_id=m.asset_id
 WHERE a.partition_date BETWEEN '2026-10-06' AND '2026-10-18' AND a.change_type='1'
 GROUP BY 1),
stock AS (
 SELECT b.user_id, sum(TRY_CAST(b.balance AS bigint)*m.mins) s
 FROM v1041.dl_active_user_asset_balance_d b JOIN m ON b.asset_id=m.asset_id
 WHERE b.partition_date='2026-10-18' GROUP BY 1),
act AS (SELECT user_id, count(distinct partition_date) ad FROM v1041.dl_user_login_sum WHERE partition_date BETWEEN '2026-10-06' AND '2026-10-18' GROUP BY 1),
lv AS (SELECT user_id, max_by(base_level, partition_date) bl FROM v1041.dl_user_basic_info_d WHERE partition_date BETWEEN '2026-10-06' AND '2026-10-18' GROUP BY 1),
gd AS (SELECT DISTINCT user_id FROM v1041.dl_guild_info_sum WHERE partition_date BETWEEN '2026-10-06' AND '2026-10-18'),
pay AS (SELECT user_id, pay_price FROM v1041.dl_user_pay_info WHERE partition_date='2026-10-18'),
c AS (
 SELECT act.user_id, act.ad, lv.bl,
  CASE WHEN lv.bl BETWEEN 10 AND 24 THEN 'A_HQ10-24' WHEN lv.bl BETWEEN 25 AND 34 THEN 'B_HQ25-34' ELSE 'C_HQ35' END tier,
  CASE WHEN coalesce(pay.pay_price,0)>0 THEN 'paid' ELSE 'free' END pf
 FROM act JOIN lv ON act.user_id=lv.user_id JOIN gd ON gd.user_id=act.user_id LEFT JOIN pay ON pay.user_id=act.user_id
 WHERE lv.bl>=10),
u AS (SELECT c.user_id, c.tier, c.pf, coalesce(sum(ev.mins),0) tot, coalesce(sum(CASE WHEN ev.cat IN ('build','research','train') THEN ev.mins END),0) brt FROM c LEFT JOIN ev ON ev.user_id=c.user_id GROUP BY 1,2,3),
l AS (SELECT u.*, lab FROM u CROSS JOIN UNNEST(ARRAY['0_ALL', tier, tier||'_'||pf, 'P_'||pf]) t(lab))
SELECT lab, count(*) n, count_if(tot>0) n_cons, count_if(brt>0) n_brt FROM l GROUP BY 1 ORDER BY 1
