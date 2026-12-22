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
eh AS (
 SELECT ev.user_id, date_diff('hour', TIMESTAMP '2026-10-06 00:00:00', ev.created_at) h,
  sum(ev.mins) tot,
  sum(CASE WHEN cat IN ('build','research','train') THEN mins ELSE 0 END) gen,
  sum(CASE WHEN cat='build' THEN mins ELSE 0 END) build,
  sum(CASE WHEN cat='research' THEN mins ELSE 0 END) research,
  sum(CASE WHEN cat='train' THEN mins ELSE 0 END) train,
  sum(CASE WHEN cat='heal' THEN mins ELSE 0 END) heal
 FROM ev JOIN c ON c.user_id=ev.user_id GROUP BY 1,2),
lh AS (SELECT DISTINCT l.user_id, date_diff('hour', TIMESTAMP '2026-10-06 00:00:00', CAST(l.login_hour AS timestamp)) h
 FROM v1041.dl_user_login_sum l JOIN c ON c.user_id=l.user_id WHERE l.partition_date BETWEEN '2026-10-06' AND '2026-10-18'),
Ls AS (SELECT * FROM UNNEST(ARRAY[8,12,24,48]) t(L)),
ab AS (SELECT DISTINCT lh.user_id, L, lh.h / L b FROM lh CROSS JOIN Ls WHERE lh.h BETWEEN 0 AND 311 AND lh.h / L < 312 / L),
sb AS (SELECT eh.user_id, L, eh.h / L b, sum(tot) tot, sum(gen) gen, sum(build) build, sum(research) research, sum(train) train, sum(heal) heal
 FROM eh CROSS JOIN Ls WHERE eh.h BETWEEN 0 AND 311 GROUP BY 1,2,3),
blk AS (SELECT ab.user_id, ab.L, ab.b, c.tier, c.pf,
  coalesce(tot,0) tot, coalesce(gen,0) gen, coalesce(build,0) build, coalesce(research,0) research, coalesce(train,0) train, coalesce(heal,0) heal
 FROM ab JOIN c ON c.user_id=ab.user_id LEFT JOIN sb ON sb.user_id=ab.user_id AND sb.L=ab.L AND sb.b=ab.b),
lb AS (SELECT blk.*, lab FROM blk CROSS JOIN UNNEST(ARRAY['0_ALL', tier, 'P_'||pf]) t(lab)),
lp AS (SELECT lb.*, per FROM lb CROSS JOIN UNNEST(ARRAY['all', IF(lb.b*lb.L+lb.L<=168,'off', IF(lb.b*lb.L>=168,'on','mix'))]) t(per))
SELECT lab, per, L, count(*) blocks,
 round(100.0*count_if(gen>=1200)/count(*),1) brt1200, round(100.0*count_if(gen>=2400)/count(*),1) brt2400, round(100.0*count_if(gen>=4800)/count(*),1) brt4800, round(100.0*count_if(gen>=7200)/count(*),1) brt7200,
 round(100.0*count_if(train>=1200)/count(*),1) tr1200, round(100.0*count_if(train>=2400)/count(*),1) tr2400, round(100.0*count_if(train>=4200)/count(*),1) tr4200, round(100.0*count_if(train>=6000)/count(*),1) tr6000,
 round(100.0*count_if(gen>=380)/count(*),1) brt380,
 transform(approx_percentile(gen, ARRAY[0.5,0.7,0.725,0.75,0.85,0.9]), x->round(x)) brt_q,
 transform(approx_percentile(train, ARRAY[0.5,0.7,0.725,0.75,0.85,0.9]), x->round(x)) tr_q
FROM lp GROUP BY 1,2,3 ORDER BY 1,2,3
