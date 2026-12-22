-- 往期钓鱼参照（3749 唯一一期 = 黑五W2，AO10072106，11-25 08:00 开，82 服）：逐日（北京 08:00→次日08:00）钓鱼收入/买家、全游戏收入/付费人数、DAU、钓鱼参与（消耗鱼饵 Item_9201070 reason=FishingGame change_type=2）
-- 服段=11-25 08:00 实例开启的 82 服（与首日回归 first_day_kpi.sql 同法）；收入口径与首日回归一致：usd 单取 actual_charge，其余取 pay_price；另列 sum(pay_price)+actual_charge>0 口径
WITH s AS (SELECT DISTINCT server_id FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-11-25' AND '2026-11-26' AND activity_type='0' AND try(json_extract_scalar(attribute1,'$.activityCfgID'))='10072106' AND activity_start_time=TIMESTAMP '2026-11-25 08:00:00'),
w(d,t0,t1,p0,p1) AS (VALUES
 (-7,TIMESTAMP '2026-11-18 08:00:00',TIMESTAMP '2026-11-19 08:00:00','2026-11-18','2026-11-19'),
 (-6,TIMESTAMP '2026-11-19 08:00:00',TIMESTAMP '2026-11-20 08:00:00','2026-11-19','2026-11-20'),
 (-5,TIMESTAMP '2026-11-20 08:00:00',TIMESTAMP '2026-11-21 08:00:00','2026-11-20','2026-11-21'),
 (-4,TIMESTAMP '2026-11-21 08:00:00',TIMESTAMP '2026-11-22 08:00:00','2026-11-21','2026-11-22'),
 (-3,TIMESTAMP '2026-11-22 08:00:00',TIMESTAMP '2026-11-23 08:00:00','2026-11-22','2026-11-23'),
 (-2,TIMESTAMP '2026-11-23 08:00:00',TIMESTAMP '2026-11-24 08:00:00','2026-11-23','2026-11-24'),
 (-1,TIMESTAMP '2026-11-24 08:00:00',TIMESTAMP '2026-11-25 08:00:00','2026-11-24','2026-11-25'),
 (1,TIMESTAMP '2026-11-25 08:00:00',TIMESTAMP '2026-11-26 08:00:00','2026-11-25','2026-11-26'),
 (2,TIMESTAMP '2026-11-26 08:00:00',TIMESTAMP '2026-11-27 08:00:00','2026-11-26','2026-11-27')),
k(iap) AS (SELECT x FROM UNNEST(ARRAY['4903063','4903064','4903065','4903066','4903067','4903068','4903069','4903070','4903077','4903078','4903079','4903080','4903081','4903082','4903083','4903084','4903086','4903087','4903088','4903089','4903120','4903121','4903122','4903123','4903124','4903130','4903131']) t(x)),
o AS (SELECT w.d, o.server_id, o.user_id, o.iap_id, (CASE WHEN o.currency_type='usd' THEN o.actual_charge ELSE o.pay_price END) amt, o.pay_price, o.actual_charge
      FROM w JOIN v1090.ods_user_order o ON o.partition_date BETWEEN w.p0 AND w.p1 AND o.created_at>=w.t0 AND o.created_at<w.t1
      WHERE o.pay_status=1 AND o.server_id IN (SELECT server_id FROM s)),
tot AS (SELECT d, count(DISTINCT server_id||'_'||user_id) payers, round(sum(amt),2) rev, round(sum(CASE WHEN actual_charge>0 THEN pay_price END),2) rev_pp FROM o GROUP BY 1),
fish AS (SELECT d, count(DISTINCT server_id||'_'||user_id) buyers, round(sum(amt),2) rev, round(sum(CASE WHEN actual_charge>0 THEN pay_price END),2) rev_pp FROM o WHERE iap_id IN (SELECT iap FROM k) GROUP BY 1),
dau AS (SELECT w.d, count(DISTINCT l.server_id||'_'||l.user_id) dau FROM w JOIN v1090.ods_user_login l ON l.partition_date BETWEEN w.p0 AND w.p1 AND l.created_at>=w.t0 AND l.created_at<w.t1 WHERE l.server_id IN (SELECT server_id FROM s) GROUP BY 1),
bait AS (SELECT w.d, count(DISTINCT a.server_id||'_'||a.user_id) players FROM w JOIN v1090.ods_user_asset a ON a.partition_date BETWEEN w.p0 AND w.p1 AND a.created_at>=w.t0 AND a.created_at<w.t1
         WHERE a.asset_id='Item_9201070' AND a.change_type='2' AND a.reason_id='FishingGame' AND a.server_id IN (SELECT server_id FROM s) GROUP BY 1)
SELECT w.d, (SELECT count(*) FROM s) servers, dau.dau, tot.payers, tot.rev all_rev, tot.rev_pp all_rev_pp, fish.buyers fish_buyers, fish.rev fish_rev, fish.rev_pp fish_rev_pp, bait.players fish_players
FROM w LEFT JOIN dau ON dau.d=w.d LEFT JOIN tot ON tot.d=w.d LEFT JOIN fish ON fish.d=w.d LEFT JOIN bait ON bait.d=w.d ORDER BY w.d
