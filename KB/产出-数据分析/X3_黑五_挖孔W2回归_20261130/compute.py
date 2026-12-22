# -*- coding: utf-8 -*-
"""取数：所有 SQL 落 sql/，结果落 data/。python compute.py [name...]（不带参数=全跑；有缓存则跳过）"""
import sys
from common import *
import q

Q = {}
# 1 分母：82服窗口付费玩家 / 收入 / DAU
Q['c01_denom'] = f"""
WITH o AS ({ORD}),
l AS (SELECT partition_date d, count(DISTINCT user_id) dau FROM v1090.ods_user_login
      WHERE partition_date BETWEEN '2026-11-23' AND '2026-11-29' AND server_id IN ({SRV_SQL}) GROUP BY 1)
SELECT (SELECT count(DISTINCT user_id) FROM o) payers, (SELECT round(sum(pay_price),2) FROM o) rev,
       (SELECT count(*) FROM o) orders, (SELECT round(avg(dau),0) FROM l) avg_dau,
       (SELECT count(DISTINCT user_id) FROM v1090.ods_user_login WHERE partition_date BETWEEN '2026-11-23' AND '2026-11-29' AND server_id IN ({SRV_SQL})) login_users"""

# 2 SKU 逐包
Q['c02_sku'] = f"""
WITH o AS ({ORD})
SELECT o.iap_id, max(d.iap_id_name) name, count(*) orders, count(DISTINCT user_id) buyers, round(sum(pay_price),2) rev,
       round(min(pay_price),2) pmin, round(max(pay_price),2) pmax, min(created_at) t0, max(created_at) t1
FROM o LEFT JOIN v1090.dim_iap d ON d.iap_id=o.iap_id
WHERE o.iap_id IN ({inlist(ALL_IAPS)}) GROUP BY 1 ORDER BY 5 DESC"""

# 3 开放式扫描①：dim_iap.iap_type8 含铲 8501001 的全部包在窗口成交
Q['c03_scan_t8'] = f"""
WITH o AS ({ORD})
SELECT o.iap_id, max(d.iap_id_name) name, max(d.iap_type8) t8, count(*) orders, count(DISTINCT user_id) buyers, round(sum(pay_price),2) rev
FROM o JOIN v1090.dim_iap d ON d.iap_id=o.iap_id WHERE d.iap_type8 LIKE '%8501001%' GROUP BY 1 ORDER BY 6 DESC"""

# 4 开放式扫描②：挖孔参与者(耗过铲)窗口内全部 iap，按收入排
Q['c04_scan_open'] = f"""
WITH p AS (SELECT DISTINCT user_id FROM v1090.ods_user_asset WHERE partition_date BETWEEN '{PD0}' AND '{PD1}'
           AND asset_id='Item_8501001' AND change_type='2' AND reason_id='dig_keys'),
o AS ({ORD})
SELECT o.iap_id, max(d.iap_id_name) name, max(d.iap_type2) t2, max(d.iap_type8) t8, count(*) orders, count(DISTINCT o.user_id) buyers, round(sum(pay_price),2) rev
FROM o JOIN p ON p.user_id=o.user_id LEFT JOIN v1090.dim_iap d ON d.iap_id=o.iap_id GROUP BY 1 ORDER BY 7 DESC LIMIT 400"""

# 5 每人画像（挖孔参与者 ∪ 挖孔买家）
Q['c05_user'] = f"""
WITH o AS ({ORD}),
dig AS (SELECT user_id, max(server_id) sid, sum(change_count) used FROM v1090.ods_user_asset
        WHERE partition_date BETWEEN '{PD0}' AND '{PD1}' AND asset_id='Item_8501001' AND change_type='2' AND reason_id='dig_keys'
          AND server_id IN ({SRV_SQL}) GROUP BY 1),
rec AS (SELECT user_id, sum(change_count) rec, min(created_at) rec_t, max(reason_sub_id) rec_sub, count(*) rec_n FROM v1090.ods_user_asset
        WHERE partition_date BETWEEN '2026-11-30' AND '2026-12-01' AND asset_id='Item_8501001' AND change_type='2'
          AND reason_id='item_op_activity_close_item_recycle' GROUP BY 1),
lv AS (SELECT user_id, max(try_cast(json_extract_scalar(attribute1,'$.levelId') AS integer)) maxlv FROM v1090.ods_user_activity
       WHERE partition_date BETWEEN '{PD0}' AND '{PD1}' AND activity_type='19' AND json_extract_scalar(attribute1,'$.activityCfgID')='108502' GROUP BY 1),
sc AS (SELECT user_id, max(activity_score) score, max(created_at) sc_t FROM v1090.ods_user_activity
       WHERE partition_date BETWEEN '{PD0}' AND '2026-12-01' AND activity_type='3' AND json_extract_scalar(attribute1,'$.activityCfgID')='106031' GROUP BY 1),
bp AS (SELECT user_id, max(activity_step) bplv FROM v1090.ods_user_activity
       WHERE partition_date BETWEEN '{PD0}' AND '{PD1}' AND activity_type='5' AND json_extract_scalar(attribute1,'$.activityCfgID')='102278' GROUP BY 1),
ds AS (SELECT user_id, round(sum(pay_price),2) dig_spend, count(*) dig_orders,
         round(sum(CASE WHEN iap_id IN ({inlist(FAM['直售连锁(ChainPack 859)'])}) THEN pay_price ELSE 0 END),2) s_chain,
         round(sum(CASE WHEN iap_id IN ({inlist(FAM['成就礼包(AchievePack)'])}) THEN pay_price ELSE 0 END),2) s_ach,
         round(sum(CASE WHEN iap_id IN ('208561','208562') THEN pay_price ELSE 0 END),2) s_bp,
         max(CASE WHEN iap_id='208562' THEN 1 ELSE 0 END) bp_sup, max(CASE WHEN iap_id='208561' THEN 1 ELSE 0 END) bp_adv,
         round(sum(CASE WHEN iap_id IN ({inlist(MIXED['黑五每日礼包P2(混合,送15铲+10罗盘)'])}) THEN pay_price ELSE 0 END),2) s_mixed
       FROM o WHERE iap_id IN ({inlist(ALL_IAPS)}) GROUP BY 1),
tot AS (SELECT user_id, max(server_id) sid, round(sum(pay_price),2) win_spend FROM o GROUP BY 1),
pre AS (SELECT user_id, round(sum(pay_price),2) pre_spend FROM v1090.ods_user_order
        WHERE created_at < TIMESTAMP '{W0}' AND pay_status=1 AND actual_charge>0 GROUP BY 1),
u AS (SELECT user_id FROM dig UNION SELECT user_id FROM ds)
SELECT u.user_id, coalesce(dig.sid,tot.sid) sid, coalesce(dig.used,0) used, coalesce(rec.rec,0) rec, rec.rec_t, rec.rec_sub, coalesce(lv.maxlv,0) maxlv,
       coalesce(sc.score,0) score, sc.sc_t, coalesce(bp.bplv,0) bplv,
       coalesce(ds.dig_spend,0) dig_spend, coalesce(ds.dig_orders,0) dig_orders, coalesce(s_chain,0) s_chain, coalesce(s_ach,0) s_ach, coalesce(s_bp,0) s_bp,
       coalesce(bp_sup,0) bp_sup, coalesce(bp_adv,0) bp_adv, coalesce(s_mixed,0) s_mixed,
       coalesce(tot.win_spend,0) win_spend, coalesce(pre.pre_spend,0) pre_spend
FROM u LEFT JOIN dig ON dig.user_id=u.user_id LEFT JOIN rec ON rec.user_id=u.user_id LEFT JOIN lv ON lv.user_id=u.user_id
LEFT JOIN sc ON sc.user_id=u.user_id LEFT JOIN bp ON bp.user_id=u.user_id LEFT JOIN ds ON ds.user_id=u.user_id
LEFT JOIN tot ON tot.user_id=u.user_id LEFT JOIN pre ON pre.user_id=u.user_id"""

# 6 窗口付费玩家 R 分层（段前累计 pay_price 固定档）
Q['c06_rden'] = f"""
WITH o AS ({ORD}),
tot AS (SELECT user_id, sum(pay_price) s FROM o GROUP BY 1),
pre AS (SELECT user_id, sum(pay_price) p FROM v1090.ods_user_order WHERE created_at < TIMESTAMP '{W0}' AND pay_status=1 AND actual_charge>0 GROUP BY 1)
SELECT CASE WHEN coalesce(p,0)>=1000 THEN '超R' WHEN p>=200 THEN '大R' WHEN p>=50 THEN '中R' WHEN p>0 THEN '小R' ELSE '非R' END r,
       count(*) payers, round(sum(s),2) rev FROM tot LEFT JOIN pre USING(user_id) GROUP BY 1"""

# 7 榜结算指纹：11-30 07:59 后到账的 3h 加速/头衔/皮肤/卡
Q['c07_rank_fp'] = f"""
SELECT user_id, server_id, asset_id, change_count, reason_id, min(created_at) t, count(*) n FROM v1090.ods_user_asset
WHERE partition_date BETWEEN '2026-11-30' AND '2026-12-01' AND created_at >= TIMESTAMP '2026-11-30 07:59:00' AND change_type='1'
  AND asset_id IN ('Item_11015','Item_11025','Item_11035','Item_54005','Item_82051','Item_82052','Item_82053','Item_54007','Item_54008','Item_180111')
  AND server_id IN ({SRV_SQL})
GROUP BY 1,2,3,4,5"""

# 8 阶段奖到账（窗口内+结算补发），皮肤/纪念卡/头衔
Q['c08_stage'] = f"""
SELECT asset_id, reason_id, change_count, count(*) n, count(DISTINCT user_id) users, min(created_at) t0, max(created_at) t1 FROM v1090.ods_user_asset
WHERE partition_date BETWEEN '2026-11-23' AND '2026-12-01' AND created_at >= TIMESTAMP '{W0}' AND change_type='1'
  AND asset_id IN ('Item_54005','Item_54007','Item_54008','Item_180111','Item_82051','Item_82052','Item_82053') AND server_id IN ({SRV_SQL})
GROUP BY 1,2,3 ORDER BY 1,2,3"""

# 9 逐日：挖孔线收入/买家 vs 窗口日付费人数（北京日）
Q['c09_daily'] = f"""
WITH o AS ({ORD}),
a AS (SELECT date_format(created_at - INTERVAL '8' HOUR,'%m-%d') d, count(DISTINCT user_id) payers, round(sum(pay_price),2) rev FROM o GROUP BY 1),
b AS (SELECT date_format(created_at - INTERVAL '8' HOUR,'%m-%d') d, count(DISTINCT user_id) dig_buyers, round(sum(pay_price),2) dig_rev,
        round(sum(CASE WHEN iap_id IN ({inlist(FAM['直售连锁(ChainPack 859)'])}) THEN pay_price ELSE 0 END),2) chain,
        round(sum(CASE WHEN iap_id IN ({inlist(FAM['成就礼包(AchievePack)'])}) THEN pay_price ELSE 0 END),2) ach,
        round(sum(CASE WHEN iap_id IN ('208561','208562') THEN pay_price ELSE 0 END),2) bp
      FROM o WHERE iap_id IN ({inlist(DIG_IAPS)}) GROUP BY 1)
SELECT a.d, payers, rev, dig_buyers, dig_rev, chain, ach, bp FROM a LEFT JOIN b ON a.d=b.d ORDER BY 1"""

# 10 拼图 / 累充 / 每日豪礼 / 阶段奖 领奖（activity_result）
Q['c10_result'] = f"""
SELECT json_extract_scalar(attribute1,'$.activityCfgID') cfg, count(*) n, count(DISTINCT user_id) users, min(created_at) t0, max(created_at) t1
FROM v1090.ods_user_activity_result
WHERE partition_date BETWEEN '2026-11-23' AND '2026-12-01' AND json_extract_scalar(attribute1,'$.activityCfgID') IN ('101845','101048','103913','106031','102278','108502')
GROUP BY 1"""

if __name__ == "__main__" and (len(sys.argv) < 2 or sys.argv[1] not in ("batch2","batch3","batch4","batch5")):
    names = sys.argv[1:] or list(Q)
    for n in names:
        rows = q.run(n, Q[n])
        print(n, len(rows))

# ---- 第二批 ----
WL = ['208501','208502','208503','208504','208505','208506','208507'] + [str(x) for x in range(208511,208526)] + ['208531','208532','208533','208561','208562','13701','13702','13703','13704','13705','800055','800056','800057','800058','800059']
Q['c11_puzzle'] = f"""
WITH x AS (SELECT user_id, count(*) n FROM v1090.ods_user_activity_result
  WHERE partition_date BETWEEN '2026-11-23' AND '2026-12-01' AND json_extract_scalar(attribute1,'$.activityCfgID')='101845' GROUP BY 1)
SELECT n, count(*) users FROM x GROUP BY 1 ORDER BY 1"""
Q['c12_recharge'] = f"""
WITH o AS ({ORD}), p AS (SELECT user_id, sum(round(pay_price*10)) pts FROM o WHERE iap_id IN ({inlist(WL)}) GROUP BY 1)
SELECT sum(CASE WHEN pts>=50 THEN 1 ELSE 0 END) t1, sum(CASE WHEN pts>=150 THEN 1 ELSE 0 END) t2, sum(CASE WHEN pts>=500 THEN 1 ELSE 0 END) t3,
 sum(CASE WHEN pts>=1000 THEN 1 ELSE 0 END) t4, sum(CASE WHEN pts>=2000 THEN 1 ELSE 0 END) t5, sum(CASE WHEN pts>=5000 THEN 1 ELSE 0 END) t6,
 sum(CASE WHEN pts>=10000 THEN 1 ELSE 0 END) t7, sum(CASE WHEN pts>=15000 THEN 1 ELSE 0 END) t8, sum(CASE WHEN pts>=20000 THEN 1 ELSE 0 END) t9, count(*) any_buyer FROM p"""
Q['c13_daily_task'] = f"""
WITH o AS ({ORD}), d AS (SELECT user_id, date_format(created_at - INTERVAL '8' HOUR,'%m-%d') d, max(pay_price) mx FROM o GROUP BY 1,2)
SELECT d, count(*) payer_days, sum(CASE WHEN mx>=4.99 THEN 1 ELSE 0 END) q499 FROM d GROUP BY 1 ORDER BY 1"""
ANNIV_IAPS = DIG_IAPS + ['2108501']
Q['c14_anniv'] = f"""
WITH o AS (SELECT server_id, user_id, iap_id, pay_price FROM v1090.ods_user_order
  WHERE partition_date BETWEEN '2026-09-27' AND '2026-10-05' AND created_at >= TIMESTAMP '2026-09-28 08:00:00' AND created_at < TIMESTAMP '2026-10-05 08:00:00'
    AND pay_status=1 AND actual_charge>0 AND user_id<>'2105947'),
srv AS (SELECT DISTINCT server_id FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-09-27' AND '2026-10-05'
        AND activity_type='19' AND json_extract_scalar(attribute1,'$.activityCfgID')='108501')
SELECT CASE WHEN o.server_id IN ({SRV_SQL}) THEN 'common82' ELSE 'other' END seg,
  count(DISTINCT o.server_id) servers, count(DISTINCT o.user_id) payers, round(sum(pay_price),2) rev,
  count(DISTINCT CASE WHEN iap_id IN ({inlist(ANNIV_IAPS)}) THEN o.user_id END) dig_buyers,
  round(sum(CASE WHEN iap_id IN ({inlist(ANNIV_IAPS)}) THEN pay_price ELSE 0 END),2) dig_rev,
  round(sum(CASE WHEN iap_id IN ({inlist(FAM['直售连锁(ChainPack 859)'])}) THEN pay_price ELSE 0 END),2) chain,
  round(sum(CASE WHEN iap_id IN ({inlist(FAM['成就礼包(AchievePack)'])}) THEN pay_price ELSE 0 END),2) ach,
  round(sum(CASE WHEN iap_id IN ('208561','208562') THEN pay_price ELSE 0 END),2) bp,
  count(DISTINCT CASE WHEN iap_id IN ('208561','208562') THEN o.user_id END) bp_buyers
FROM o WHERE o.server_id IN (SELECT server_id FROM srv) GROUP BY 1"""
Q['c15_anniv_user'] = f"""
WITH dig AS (SELECT user_id, sum(change_count) used FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-09-27' AND '2026-10-05'
   AND created_at >= TIMESTAMP '2026-09-28 08:00:00' AND created_at < TIMESTAMP '2026-10-05 08:00:00'
   AND asset_id='Item_8501001' AND change_type='2' AND reason_id='dig_keys' AND user_id<>'2105947' GROUP BY 1),
lv AS (SELECT user_id, max(server_id) sid, max(try_cast(json_extract_scalar(attribute1,'$.levelId') AS integer)) maxlv FROM v1090.ods_user_activity
   WHERE partition_date BETWEEN '2026-09-27' AND '2026-10-05' AND activity_type='19' AND json_extract_scalar(attribute1,'$.activityCfgID')='108501' GROUP BY 1),
o AS (SELECT user_id, sum(pay_price) s FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-09-27' AND '2026-10-05'
   AND created_at >= TIMESTAMP '2026-09-28 08:00:00' AND created_at < TIMESTAMP '2026-10-05 08:00:00' AND pay_status=1 AND actual_charge>0
   AND iap_id IN ({inlist(ANNIV_IAPS)}) GROUP BY 1)
SELECT lv.user_id, lv.sid, coalesce(dig.used,0) used, lv.maxlv, coalesce(o.s,0) dig_spend FROM lv LEFT JOIN dig ON dig.user_id=lv.user_id LEFT JOIN o ON o.user_id=lv.user_id"""
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'batch2':
    for n in ['c11_puzzle','c12_recharge','c13_daily_task','c14_anniv','c15_anniv_user']:
        print(n, len(q.run(n, Q[n])))
Q['c16_bf_common'] = f"""
WITH o AS ({ORD}),
srv AS (SELECT DISTINCT server_id FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-09-27' AND '2026-10-05'
        AND activity_type='19' AND json_extract_scalar(attribute1,'$.activityCfgID')='108501')
SELECT CASE WHEN o.server_id IN (SELECT server_id FROM srv) THEN 'common' ELSE 'bf_only' END seg,
  count(DISTINCT o.server_id) servers, count(DISTINCT o.user_id) payers, round(sum(pay_price),2) rev,
  count(DISTINCT CASE WHEN iap_id IN ({inlist(DIG_IAPS)}) THEN o.user_id END) dig_buyers,
  round(sum(CASE WHEN iap_id IN ({inlist(DIG_IAPS)}) THEN pay_price ELSE 0 END),2) dig_rev
FROM o GROUP BY 1"""
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'batch3':
    print('c16', len(q.run('c16_bf_common', Q['c16_bf_common'])))
Q['c19_ach_user'] = f"""
WITH o AS ({ORD}) SELECT user_id, iap_id, count(*) n FROM o WHERE iap_id IN ({inlist(FAM['成就礼包(AchievePack)'] + FAM['直售连锁(ChainPack 859)'])}) GROUP BY 1,2"""
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'batch4':
    print('c19', len(q.run('c19_ach_user', Q['c19_ach_user'])))
Q['c20_discount'] = f"""
WITH o AS ({ORD}) SELECT iap_id, pay_price, count(*) n, count(DISTINCT user_id) u, min(created_at) t0, max(created_at) t1
FROM o WHERE iap_id IN ({inlist(FAM['直售连锁(ChainPack 859)'])}) GROUP BY 1,2 ORDER BY 1,2"""
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'batch5':
    print('c20', len(q.run('c20_discount', Q['c20_discount'])))
