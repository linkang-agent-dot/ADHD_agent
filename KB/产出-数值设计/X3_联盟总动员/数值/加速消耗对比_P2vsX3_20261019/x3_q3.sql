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
eh AS (
 SELECT ev.user_id, date_diff('hour', TIMESTAMP '2026-10-06 00:00:00', ev.created_at) h,
  sum(ev.mins) tot,
  sum(CASE WHEN cat='gen' THEN mins ELSE 0 END) gen,
  sum(CASE WHEN cat='build' THEN mins ELSE 0 END) build,
  sum(CASE WHEN cat='research' THEN mins ELSE 0 END) research,
  sum(CASE WHEN cat='train' THEN mins ELSE 0 END) train,
  sum(CASE WHEN cat='heal' THEN mins ELSE 0 END) heal
 FROM ev JOIN c ON c.user_id=ev.user_id GROUP BY 1,2),
lh AS (SELECT DISTINCT l.user_id, date_diff('hour', TIMESTAMP '2026-10-06 00:00:00', CAST(l.login_hour AS timestamp)) h
 FROM v1090.dl_user_login_sum l JOIN c ON c.user_id=l.user_id WHERE l.partition_date BETWEEN '2026-10-06' AND '2026-10-18'),
Ls AS (SELECT * FROM UNNEST(ARRAY[8,12,24,48]) t(L)),
ab AS (SELECT DISTINCT lh.user_id, L, lh.h / L b FROM lh CROSS JOIN Ls WHERE lh.h BETWEEN 0 AND 311 AND lh.h / L < 312 / L),
sb AS (SELECT eh.user_id, L, eh.h / L b, sum(tot) tot, sum(gen) gen, sum(build) build, sum(research) research, sum(train) train, sum(heal) heal
 FROM eh CROSS JOIN Ls WHERE eh.h BETWEEN 0 AND 311 GROUP BY 1,2,3),
blk AS (SELECT ab.user_id, ab.L, ab.b, c.tier, c.pf,
  coalesce(tot,0) tot, coalesce(gen,0) gen, coalesce(build,0) build, coalesce(research,0) research, coalesce(train,0) train, coalesce(heal,0) heal
 FROM ab JOIN c ON c.user_id=ab.user_id LEFT JOIN sb ON sb.user_id=ab.user_id AND sb.L=ab.L AND sb.b=ab.b),
lb AS (SELECT blk.*, lab FROM blk CROSS JOIN UNNEST(ARRAY['0_ALL', tier, 'P_'||pf]) t(lab)),
sh AS (SELECT c.user_id,
  coalesce(sum(CASE WHEN cat='build' THEN mins END),0) b, coalesce(sum(CASE WHEN cat='research' THEN mins END),0) r,
  coalesce(sum(CASE WHEN cat='train' THEN mins END),0) t, coalesce(sum(CASE WHEN cat='heal' THEN mins END),0) hh
 FROM c LEFT JOIN ev ON ev.user_id=c.user_id AND ev.cat<>'gen' GROUP BY 1),
sh2 AS (SELECT user_id, IF(b+r+t+hh>0, b/(b+r+t+hh), 0.25) sb_, IF(b+r+t+hh>0, r/(b+r+t+hh), 0.25) sr, IF(b+r+t+hh>0, t/(b+r+t+hh), 0.25) st, IF(b+r+t+hh>0, hh/(b+r+t+hh), 0.25) shh FROM sh),
kv AS (SELECT lb.lab, lb.L, k.kk, k.mid, k.hi, lb.tot
 FROM lb JOIN sh2 ON sh2.user_id=lb.user_id
 CROSS JOIN UNNEST(ARRAY['build','research','train','heal'],
   ARRAY[lb.build+lb.gen*sh2.sb_, lb.research+lb.gen*sh2.sr, lb.train+lb.gen*sh2.st, lb.heal+lb.gen*sh2.shh],
   ARRAY[lb.build+lb.gen, lb.research+lb.gen, lb.train+lb.gen, lb.heal+lb.gen]) k(kk, mid, hi))
SELECT lab, L, count(*)/4 blocks,
 round(100.0*count_if(mid>=380)/count(*),1) mid380, round(100.0*count_if(mid>=1160)/count(*),1) mid1160, round(100.0*count_if(mid>=1900)/count(*),1) mid1900,
 round(100.0*count_if(mid>=1200)/count(*),1) mid1200, round(100.0*count_if(mid>=2400)/count(*),1) mid2400, round(100.0*count_if(mid>=4200)/count(*),1) mid4200, round(100.0*count_if(mid>=6000)/count(*),1) mid6000,
 transform(approx_percentile(mid, ARRAY[0.5,0.7,0.725,0.75,0.85,0.9]), x->round(x)) mid_q,
 transform(approx_percentile(hi, ARRAY[0.5,0.7,0.725,0.75,0.85,0.9]), x->round(x)) hi_q,
 transform(approx_percentile(tot, ARRAY[0.5,0.7,0.725,0.75,0.85,0.9]), x->round(x)) tot_q
FROM kv GROUP BY 1,2 ORDER BY 1,2
