# 生成本案全部 SQL（窗口常量改这里即可换期复跑）：python gen_sql.py && python q.py <name...>
import json
from pathlib import Path
P = Path(__file__).resolve().parent
S0 = '2026-11-13 08:00:00'   # 卡册解锁（随 106911 预购开）= 兑换箱开始（北京时间）
S  = '2026-11-16 08:00:00'   # 节日册界面 / 920 每日礼包 / 1602·1603 货架首单（北京）= 11-16 00:00 UTC
E  = '2026-11-19 08:00:00'   # 11-19 用户要更新到 18 号全天：北京 11-19 08:00 = 11-19 00:00 UTC（原 11-18 13:00 北京）
cards = json.load(open(P / 'cfg_cards.json', encoding='utf-8'))
CMAP = ','.join(f"('Card_{c['Id']}',{c['Star']},{c['Category']})" for c in cards)
# 自定义 R 级：dl_user_pay_info@11-15 的累计付费（官方 dl_user_rlevel_all_info 本次无权限）
RL = ("rl AS (SELECT user_id, CASE WHEN pay_price>=1000 THEN '1超R' WHEN pay_price>=200 THEN '2大R' "
      "WHEN pay_price>=50 THEN '3中R' WHEN pay_price>0 THEN '4小R' ELSE '5非R' END r "
      "FROM v1090.dl_user_pay_info WHERE partition_date='2026-11-15')")
CB = "('2081001','2081002','2081003','2081004','2081005','2081006','2081007')"
WIN = f"created_at>=TIMESTAMP '{S}' AND created_at<TIMESTAMP '{E}'"
WIN0 = f"created_at>=TIMESTAMP '{S0}' AND created_at<TIMESTAMP '{E}'"
PD = "partition_date BETWEEN '2026-11-13' AND '2026-11-19'"
PDM = "partition_date BETWEEN '2026-11-16' AND '2026-11-19'"
CARD = "asset_id BETWEEN 'Card_11232601' AND 'Card_11233109'"
BOX = "('Item_230012','Item_230013','Item_230014','Item_230016','Item_230017','Item_230015')"
Q = {}
Q['q_payers'] = f"""WITH {RL},
o AS (SELECT user_id, sum(pay_price) rev FROM v1090.ods_user_order WHERE {PDM} AND {WIN} AND pay_status=1 AND actual_charge>0 GROUP BY 1),
l AS (SELECT DISTINCT user_id FROM v1090.ods_user_login WHERE {PDM} AND {WIN}),
a AS (SELECT user_id FROM l UNION SELECT user_id FROM o)
SELECT COALESCE(rl.r,'5非R') r, count(l.user_id) actives, count(o.user_id) payers, sum(o.rev) rev
FROM a LEFT JOIN l ON a.user_id=l.user_id LEFT JOIN o ON a.user_id=o.user_id LEFT JOIN rl ON a.user_id=rl.user_id
GROUP BY 1 ORDER BY 1"""
Q['q_cb_orders'] = f"""WITH {RL}
SELECT COALESCE(rl.r,'5非R') r, o.iap_id, count(*) orders, count(DISTINCT o.user_id) buyers, sum(o.pay_price) rev,
 sum(CASE WHEN o.actual_charge>0 THEN 0 ELSE 1 END) zero_charge, min(o.created_at) first_at
FROM v1090.ods_user_order o LEFT JOIN rl ON o.user_id=rl.user_id
WHERE o.{PD} AND o.{WIN0} AND o.pay_status=1 AND o.iap_id IN {CB}
GROUP BY 1,2 ORDER BY 2,1"""
Q['q_cb_users'] = f"""WITH {RL},
o AS (SELECT user_id, min(created_at) first_at,
 sum(CASE WHEN iap_id<>'2081007' THEN pay_price ELSE 0 END) rev_cb, sum(pay_price) rev_all,
 max(CASE WHEN iap_id='2081006' THEN 1 ELSE 0 END) pass, max(CASE WHEN iap_id='2081007' THEN 1 ELSE 0 END) skin,
 max(CASE WHEN iap_id IN ('2081001','2081002','2081003','2081004','2081005') THEN 1 ELSE 0 END) daily,
 count(DISTINCT CASE WHEN iap_id IN ('2081001','2081002','2081003','2081004','2081005') THEN substr(cast(created_at - INTERVAL '8' HOUR AS varchar),1,10) END) daily_days,
 min(actual_charge) min_ac
 FROM v1090.ods_user_order WHERE {PD} AND {WIN0} AND pay_status=1 AND iap_id IN {CB} GROUP BY 1)
SELECT o.*, COALESCE(rl.r,'5非R') r FROM o LEFT JOIN rl ON o.user_id=rl.user_id"""
Q['q_box_src'] = f"""SELECT asset_id, change_type, reason_id, reason_sub_id, CASE WHEN created_at<TIMESTAMP '{S}' THEN 'pre' ELSE 'main' END ph,
 count(*) n, count(DISTINCT user_id) u, sum(cast(change_count AS bigint)) c
FROM v1090.ods_user_asset WHERE {PD} AND {WIN0} AND asset_id IN {BOX}
GROUP BY 1,2,3,4,5 ORDER BY 1,2,3,4,5"""
Q['q_dau'] = f"""SELECT partition_date d, count(DISTINCT user_id) dau FROM v1090.ods_user_login WHERE {PD} AND created_at<TIMESTAMP '{E}' GROUP BY 1 ORDER BY 1"""
Q['q_ui_day'] = f"""SELECT partition_date d, json_extract_scalar(json_attrs,'$.win') win, count(*) n, count(DISTINCT user_id) u
FROM v1090.ods_pb_user_event WHERE {PD} AND event_name='ui_win' AND created_at<TIMESTAMP '{E}'
AND json_extract_scalar(json_attrs,'$.win') IN ('UICardBookFestival','UICardBookHandbook','UICardBookDailyPack','UICardPackFestival','UICardOptional','UICardBookEntrance','UIActvMainPanel')
GROUP BY 1,2 ORDER BY 2,1"""
Q['q_ui_cov'] = f"""SELECT partition_date d, count(DISTINCT user_id) u_any FROM v1090.ods_pb_user_event WHERE {PD} AND event_name='ui_win' AND created_at<TIMESTAMP '{E}' GROUP BY 1 ORDER BY 1"""
Q['q_open_r'] = f"""WITH {RL},
l AS (SELECT DISTINCT user_id FROM v1090.ods_user_login WHERE {PDM} AND {WIN}),
ui AS (SELECT DISTINCT user_id FROM v1090.ods_pb_user_event WHERE {PDM} AND event_name='ui_win' AND {WIN}),
op AS (SELECT DISTINCT user_id FROM v1090.ods_pb_user_event WHERE {PDM} AND event_name='ui_win' AND {WIN} AND json_extract_scalar(json_attrs,'$.win')='UICardBookFestival'),
o AS (SELECT DISTINCT user_id FROM v1090.ods_user_order WHERE {PDM} AND {WIN} AND pay_status=1 AND actual_charge>0),
h AS (SELECT DISTINCT user_id FROM v1090.ods_user_asset WHERE {PD} AND {WIN0} AND change_type='1' AND {CARD})
SELECT COALESCE(rl.r,'5非R') r, count(*) actives, count(ui.user_id) ui_cov, count(op.user_id) openers, count(o.user_id) payers,
 count(CASE WHEN o.user_id IS NOT NULL AND op.user_id IS NOT NULL THEN 1 END) payer_openers,
 count(CASE WHEN o.user_id IS NOT NULL AND ui.user_id IS NOT NULL THEN 1 END) payer_uicov,
 count(h.user_id) holders, count(CASE WHEN o.user_id IS NOT NULL AND h.user_id IS NOT NULL THEN 1 END) payer_holders
FROM l LEFT JOIN ui ON l.user_id=ui.user_id LEFT JOIN op ON l.user_id=op.user_id LEFT JOIN o ON l.user_id=o.user_id
LEFT JOIN h ON l.user_id=h.user_id LEFT JOIN rl ON l.user_id=rl.user_id GROUP BY 1 ORDER BY 1"""
Q['q_card_own'] = f"""WITH m(asset_id,star,grp) AS (VALUES {CMAP}),
f AS (SELECT DISTINCT user_id, asset_id FROM v1090.ods_user_asset WHERE {PD} AND {WIN0} AND change_type='1' AND {CARD})
SELECT m.asset_id, m.star, m.grp, count(f.user_id) owners FROM m LEFT JOIN f ON m.asset_id=f.asset_id GROUP BY 1,2,3 ORDER BY 1"""
Q['q_card_user'] = f"""WITH {RL}, m(asset_id,star,grp) AS (VALUES {CMAP}),
f AS (SELECT DISTINCT user_id, asset_id FROM v1090.ods_user_asset WHERE {PD} AND {WIN0} AND change_type='1' AND {CARD}),
u AS (SELECT f.user_id, count(*) n,
 sum(CASE WHEN m.grp=11071017 THEN 1 ELSE 0 END) g1, sum(CASE WHEN m.grp=11071018 THEN 1 ELSE 0 END) g2, sum(CASE WHEN m.grp=11071019 THEN 1 ELSE 0 END) g3,
 sum(CASE WHEN m.grp=11071020 THEN 1 ELSE 0 END) g4, sum(CASE WHEN m.grp=11071021 THEN 1 ELSE 0 END) g5, sum(CASE WHEN m.grp=11071022 THEN 1 ELSE 0 END) g6,
 sum(CASE WHEN m.star=5 THEN 1 ELSE 0 END) s5, sum(CASE WHEN m.star=6 THEN 1 ELSE 0 END) s6
 FROM f JOIN m ON f.asset_id=m.asset_id GROUP BY 1)
SELECT u.*, COALESCE(rl.r,'5非R') r FROM u LEFT JOIN rl ON u.user_id=rl.user_id"""
Q['q_opt'] = f"""WITH g AS (SELECT user_id, sum(cast(change_count AS bigint)) got, min(created_at) first_got, max(created_at) last_got,
  sum(CASE WHEN created_at<TIMESTAMP '2026-11-14 00:00:00' THEN cast(change_count AS bigint) ELSE 0 END) got_early
 FROM v1090.ods_user_asset WHERE {PD} AND {WIN0} AND change_type='1' AND asset_id='Item_230014' GROUP BY 1),
u AS (SELECT user_id, count(*) used, max(created_at) last_used FROM v1090.ods_user_asset WHERE {PD} AND {WIN0} AND change_type='1' AND reason_id='card_gallary_limit_time_use' AND {CARD} GROUP BY 1)
SELECT g.user_id, g.got, g.got_early, g.first_got, g.last_got, COALESCE(u.used,0) used, u.last_used FROM g LEFT JOIN u ON g.user_id=u.user_id"""
Q['q_opt_pick'] = f"""WITH m(asset_id,star,grp) AS (VALUES {CMAP})
SELECT m.star, count(*) n, count(DISTINCT a.user_id) u FROM v1090.ods_user_asset a JOIN m ON a.asset_id=m.asset_id
WHERE a.{PD} AND a.{WIN0} AND a.change_type='1' AND a.reason_id='card_gallary_limit_time_use' GROUP BY 1 ORDER BY 1"""
Q['q_social'] = f"""WITH m(asset_id,star,grp) AS (VALUES {CMAP})
SELECT a.reason_id, a.change_type, m.star, CASE WHEN a.created_at<TIMESTAMP '{S}' THEN 'pre' ELSE 'main' END ph, count(*) n, count(DISTINCT a.user_id) u, sum(cast(a.change_count AS bigint)) c
FROM v1090.ods_user_asset a JOIN m ON a.asset_id=m.asset_id
WHERE a.{PD} AND a.{WIN0}
GROUP BY 1,2,3,4 ORDER BY 1,2,3,4"""
Q['q_social_u'] = f"""SELECT reason_id, change_type, count(DISTINCT user_id) u, count(*) n FROM v1090.ods_user_asset
WHERE {PD} AND {WIN0} AND {CARD} AND reason_id IN ('card_gallary_donate','card_gallary_recycle') GROUP BY 1,2"""
Q['q_starshop'] = f"""SELECT reason_id, reason_sub_id, change_type, count(*) n, count(DISTINCT user_id) u, sum(cast(change_count AS bigint)) c
FROM v1090.ods_user_asset WHERE {PD} AND {WIN0} AND asset_id='Item_230015' GROUP BY 1,2,3 ORDER BY 1,2"""
Q['q_bal'] = f"""SELECT asset_id, count(DISTINCT user_id) u, sum(try_cast(balance AS bigint)) bal FROM v1090.dl_active_user_asset_balance_d
WHERE partition_date='2026-11-18' AND asset_id IN {BOX} AND try_cast(balance AS bigint)>0 GROUP BY 1"""
Q['p_catreward'] = f"""SELECT asset_id, reason_sub_id, count(*) n, count(DISTINCT user_id) u, sum(cast(change_count AS bigint)) c
FROM v1090.ods_user_asset WHERE {PD} AND created_at<TIMESTAMP '{E}' AND reason_id IN ('card_gallary_category_reward','card_gallary_book_reward') AND change_type='1'
GROUP BY 1,2 ORDER BY 2,1"""
Q['q_daily_curve'] = f"""SELECT substr(cast(created_at AS varchar),1,10) d, count(DISTINCT user_id) u_new_card FROM v1090.ods_user_asset
WHERE {PD} AND {WIN0} AND change_type='1' AND {CARD} GROUP BY 1 ORDER BY 1"""
Q['q_book_done_day'] = f"""SELECT substr(cast(created_at AS varchar),1,10) d, count(DISTINCT user_id) u FROM v1090.ods_user_asset
WHERE {PD} AND {WIN0} AND change_type='1' AND reason_id='card_gallary_book_reward' AND asset_id='Item_82050' GROUP BY 1 ORDER BY 1"""
Q['q_diamond'] = f"""WITH {RL}
SELECT COALESCE(rl.r,'5非R') r, split_part(a.reason_sub_id,'_',1) shop, count(DISTINCT a.user_id) u, sum(cast(a.change_count AS bigint)) gems
FROM v1090.ods_user_asset a LEFT JOIN rl ON a.user_id=rl.user_id
WHERE a.{PDM} AND a.{WIN} AND a.asset_id='Item_1002' AND a.change_type='2' AND a.reason_id='shopitem_buy_item'
AND (a.reason_sub_id LIKE '1602%' OR a.reason_sub_id LIKE '1603%') GROUP BY 1,2 ORDER BY 2,1"""
Q['q_diamond_u'] = f"""SELECT count(DISTINCT user_id) u, sum(cast(change_count AS bigint)) gems FROM v1090.ods_user_asset
WHERE {PDM} AND {WIN} AND asset_id='Item_1002' AND change_type='2' AND reason_id='shopitem_buy_item' AND (reason_sub_id LIKE '1602%' OR reason_sub_id LIKE '1603%')"""
# 11-19 用户要：各 R 级卡册钻石占比 —— 同窗口该档全部钻石消耗（Item_1002 change_type=2 任意 reason）vs 卡册货架 1602/1603
Q['q_diamond_r'] = f"""WITH {RL},
a AS (SELECT user_id, cast(change_count AS bigint) g,
  CASE WHEN reason_id='shopitem_buy_item' AND (reason_sub_id LIKE '1602%' OR reason_sub_id LIKE '1603%') THEN 1 ELSE 0 END cb
  FROM v1090.ods_user_asset WHERE {PDM} AND {WIN} AND asset_id='Item_1002' AND change_type='2')
SELECT COALESCE(rl.r,'5非R') r, count(DISTINCT a.user_id) u_all, sum(a.g) gems_all,
  count(DISTINCT CASE WHEN a.cb=1 THEN a.user_id END) u_cb, sum(CASE WHEN a.cb=1 THEN a.g ELSE 0 END) gems_cb
FROM a LEFT JOIN rl ON a.user_id=rl.user_id GROUP BY 1 ORDER BY 1"""
Q['q_cb_day'] = f"""SELECT substr(cast(created_at - INTERVAL '8' HOUR AS varchar),1,10) d_utc, iap_id, count(*) orders, count(DISTINCT user_id) buyers, sum(pay_price) rev
FROM v1090.ods_user_order WHERE {PDM} AND {WIN} AND pay_status=1 AND iap_id IN {CB} GROUP BY 1,2 ORDER BY 1,2"""
Q['q_diamond_day'] = f"""SELECT substr(cast(created_at - INTERVAL '8' HOUR AS varchar),1,10) d_utc, count(DISTINCT user_id) u, sum(cast(change_count AS bigint)) gems FROM v1090.ods_user_asset
WHERE {PDM} AND {WIN} AND asset_id='Item_1002' AND change_type='2' AND reason_id='shopitem_buy_item' AND (reason_sub_id LIKE '1602%' OR reason_sub_id LIKE '1603%') GROUP BY 1 ORDER BY 1"""
Q['q_payers_day'] = f"""SELECT substr(cast(created_at - INTERVAL '8' HOUR AS varchar),1,10) d_utc, count(DISTINCT user_id) payers, sum(pay_price) rev
FROM v1090.ods_user_order WHERE {PDM} AND {WIN} AND pay_status=1 AND actual_charge>0 GROUP BY 1 ORDER BY 1"""
Q['q_cb_day_u'] = f"""SELECT substr(cast(created_at - INTERVAL '8' HOUR AS varchar),1,10) d_utc, count(DISTINCT user_id) buyers, sum(pay_price) rev
FROM v1090.ods_user_order WHERE {PDM} AND {WIN} AND pay_status=1 AND iap_id IN ('2081001','2081002','2081003','2081004','2081005','2081006') GROUP BY 1 ORDER BY 1"""
for k, v in Q.items():
    (P / 'sql' / (k + '.sql')).write_text(v, encoding='utf-8')
print(' '.join(Q))
