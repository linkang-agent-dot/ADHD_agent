WITH s AS (SELECT DISTINCT server_id FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-11-25' AND '2026-11-26' AND activity_type='0' AND try(json_extract_scalar(attribute1,'$.activityCfgID'))='10072106' AND activity_start_time=TIMESTAMP '2026-11-25 08:00:00'),
w(play,d,t0,t1,p0,p1) AS (VALUES
 ('fish',1,TIMESTAMP '2026-11-25 08:00:00',TIMESTAMP '2026-11-26 08:00:00','2026-11-24','2026-11-27'),
 ('fish',2,TIMESTAMP '2026-11-26 08:00:00',TIMESTAMP '2026-11-27 08:00:00','2026-11-25','2026-11-28'),
 ('voyage',1,TIMESTAMP '2026-11-25 08:00:00',TIMESTAMP '2026-11-26 08:00:00','2026-11-24','2026-11-27'),
 ('voyage',2,TIMESTAMP '2026-11-26 08:00:00',TIMESTAMP '2026-11-27 08:00:00','2026-11-25','2026-11-28'),
 ('box',1,TIMESTAMP '2026-11-13 08:00:00',TIMESTAMP '2026-11-14 08:00:00','2026-11-12','2026-11-15'),
 ('box',2,TIMESTAMP '2026-11-14 08:00:00',TIMESTAMP '2026-11-15 08:00:00','2026-11-13','2026-11-16'),
 ('dig',1,TIMESTAMP '2026-11-23 08:00:00',TIMESTAMP '2026-11-24 08:00:00','2026-11-22','2026-11-25'),
 ('dig',2,TIMESTAMP '2026-11-24 08:00:00',TIMESTAMP '2026-11-25 08:00:00','2026-11-23','2026-11-26')),
k(play,iap) AS (SELECT 'fish',x FROM UNNEST(ARRAY['4903063','4903064','4903065','4903066','4903067','4903068','4903069','4903070','4903077','4903078','4903079','4903080','4903081','4903082','4903083','4903084','4903086','4903087','4903088','4903089','4903120','4903121','4903122','4903123','4903124','4903130','4903131']) t(x)
 UNION ALL SELECT 'box',x FROM UNNEST(ARRAY['212140','212142','212144','212146','212148','212150','130109','130110','130111','130112','130113','130114','130115']) t(x)
 UNION ALL SELECT 'dig',x FROM UNNEST(ARRAY['13701','13702','13703','13704','13705','208501','208502','208503','208504','208505','208506','208507','208511','208512','208513','208514','208515','208516','208517','208518','208519','208520','208521','208522','208523','208524','208525','208531','208532','208533','208561','208562']) t(x)
 UNION ALL SELECT 'voyage',x FROM UNNEST(ARRAY['13017','13018','13019','13020','13039','207104','207106','207108','207110','207112','207130','280002','280004','280005','130120','130121','2801137','2801138','2801139','2801140','2801141','2801142']) t(x)),
o AS (SELECT w.play,w.d,o.server_id,o.user_id,o.iap_id,(CASE WHEN o.currency_type='usd' THEN o.actual_charge ELSE o.pay_price END) amt FROM w JOIN v1090.ods_user_order o ON o.partition_date BETWEEN w.p0 AND w.p1 AND o.created_at>=w.t0 AND o.created_at<w.t1 WHERE o.pay_status=1 AND o.server_id IN (SELECT server_id FROM s)),
tot AS (SELECT play,d,count(DISTINCT server_id||'_'||user_id) payers,sum(amt) rev FROM o GROUP BY 1,2),
m AS (SELECT o.play,o.d,server_id,user_id,sum(amt) spend,count(*) n FROM o JOIN k ON k.play=o.play AND k.iap=o.iap_id GROUP BY 1,2,3,4),
r AS (SELECT a.play,count(*) d2_buyers,count_if(b.user_id IS NOT NULL) d2_repeat FROM m a LEFT JOIN m b ON b.play=a.play AND b.d=1 AND b.server_id=a.server_id AND b.user_id=a.user_id WHERE a.d=2 GROUP BY 1)
SELECT m.play,m.d,count(*) buyers,round(sum(spend),2) mod_rev,sum(n) orders,round(max(spend),2) max_spend,round(approx_percentile(spend,0.5),2) med,
 count_if(spend>=100) b100,round(sum(CASE WHEN spend>=100 THEN spend END),2) rev100,max(tot.payers) all_payers,round(max(tot.rev),2) all_rev,max(r.d2_repeat) d2_repeat
FROM m JOIN tot ON tot.play=m.play AND tot.d=m.d LEFT JOIN r ON r.play=m.play AND m.d=2 GROUP BY 1,2 ORDER BY 1,2