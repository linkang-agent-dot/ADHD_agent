"""券 SKU 调整空间取数（只读，北京时间，2026-11-30 跑）。
Q1 双倍券 19 对（原包+双倍包）逐 SKU × 窗口（win/c1/c2/分段），服段=双倍券参与口径 82 服（同 双倍券回归 query.py）。
Q2 双倍券逐对逐人（win）→ 复购。
Q3 候选：折扣券参与口径 82 服，近 14 天（11-16 08:00~11-30 08:00）全部 iap 逐 SKU 收入/买家/复购/在售天数 + dim_iap。
"""
from q import q
ORIG = ['19220','19221','2810042','2810043','2810045','2810002','2810006','2810016','2810077','2810025','2810030','2810037','2810040','11600','11601','11602','4903005','4903006','4903007']
CPN = [str(3740001+i) for i in range(19)]
PAIR = dict(zip(CPN, ORIG))
inl = lambda xs: ",".join(f"'{x}'" for x in xs)
pairv = ",".join(f"('{c}','{o}'),('{o}','{o}')" for c, o in PAIR.items())
SRV_DBL = """srv AS (SELECT DISTINCT server_id FROM iceberg.v1090.ods_user_asset
 WHERE partition_date BETWEEN '2026-11-21' AND '2026-11-30' AND asset_id='Item_3740000' AND change_type='1'
 AND reason_id='activity_reward' AND created_at>=TIMESTAMP '2026-11-21 08:00:00' AND created_at<TIMESTAMP '2026-11-30 00:00:00')"""
SRV_DIS = """srv AS (SELECT DISTINCT server_id FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-26' AND '2026-11-29'
   AND asset_id='Item_1278' AND reason_id='activity_reward' AND change_type='1' AND created_at>=TIMESTAMP '2026-11-26 08:00:00' AND created_at<TIMESTAMP '2026-11-29 08:00:00')"""

def main():
    q(f"""WITH {SRV_DBL}, ord AS (SELECT o.user_id,o.iap_id,o.created_at,o.pay_price FROM iceberg.v1090.ods_user_order o JOIN srv ON o.server_id=srv.server_id
      WHERE o.partition_date BETWEEN '2026-11-07' AND '2026-11-30' AND o.pay_status=1 AND o.actual_charge>0
      AND o.iap_id IN ({inl(ORIG+CPN)})),
    x AS (SELECT CASE WHEN created_at>=TIMESTAMP '2026-11-21 08:00:00' AND created_at<TIMESTAMP '2026-11-26 08:00:00' THEN 'win_s1'
                      WHEN created_at>=TIMESTAMP '2026-11-26 08:00:00' AND created_at<TIMESTAMP '2026-11-30 00:00:00' THEN 'win_s2'
                      WHEN created_at>=TIMESTAMP '2026-11-17 08:00:00' AND created_at<TIMESTAMP '2026-11-21 08:00:00' THEN 'c1'
                      WHEN created_at>=TIMESTAMP '2026-11-08 08:00:00' AND created_at<TIMESTAMP '2026-11-13 08:00:00' THEN 'c2' END w, * FROM ord)
    SELECT w, iap_id, count(*) n, count(DISTINCT user_id) u, round(sum(pay_price),2) usd FROM x WHERE w IS NOT NULL GROUP BY 1,2 ORDER BY 1,2""", "dbl_sku_win")

    q(f"""WITH {SRV_DBL}, pr AS (SELECT * FROM (VALUES {pairv}) AS t(iap,orig)),
    ord AS (SELECT o.user_id,o.iap_id,o.pay_price FROM iceberg.v1090.ods_user_order o JOIN srv ON o.server_id=srv.server_id
      WHERE o.partition_date BETWEEN '2026-11-21' AND '2026-11-30' AND o.pay_status=1 AND o.actual_charge>0
      AND o.created_at>=TIMESTAMP '2026-11-21 08:00:00' AND o.created_at<TIMESTAMP '2026-11-30 00:00:00')
    SELECT pr.orig, o.user_id, count(*) n, sum(CASE WHEN o.iap_id<>pr.orig THEN 1 ELSE 0 END) n_cpn, round(sum(o.pay_price),2) usd
    FROM ord o JOIN pr ON o.iap_id=pr.iap GROUP BY 1,2""", "dbl_pair_user", limit=50000)

    q(f"""WITH {SRV_DIS}, ord AS (SELECT o.user_id,o.iap_id,o.created_at,o.pay_price FROM iceberg.v1090.ods_user_order o JOIN srv ON o.server_id=srv.server_id
      WHERE o.partition_date BETWEEN '2026-11-15' AND '2026-11-30' AND o.pay_status=1 AND o.actual_charge>0
      AND o.created_at>=TIMESTAMP '2026-11-16 08:00:00' AND o.created_at<TIMESTAMP '2026-11-30 08:00:00'),
    uu AS (SELECT iap_id,user_id,count(*) n FROM ord GROUP BY 1,2),
    rep AS (SELECT iap_id, count(*) buyers, sum(CASE WHEN n>=2 THEN 1 ELSE 0 END) rep_buyers FROM uu GROUP BY 1),
    agg AS (SELECT iap_id, count(*) n, round(sum(pay_price),2) usd, count(DISTINCT date(created_at - INTERVAL '8' HOUR)) days,
      round(sum(CASE WHEN created_at>=TIMESTAMP '2026-11-27 08:00:00' THEN pay_price ELSE 0 END),2) usd_l3,
      round(sum(CASE WHEN created_at<TIMESTAMP '2026-11-23 08:00:00' THEN pay_price ELSE 0 END),2) usd_f7,
      round(sum(CASE WHEN created_at>=TIMESTAMP '2026-11-23 08:00:00' THEN pay_price ELSE 0 END),2) usd_l7,
      min(created_at) first_at, max(created_at) last_at FROM ord GROUP BY 1)
    SELECT a.*, r.buyers, r.rep_buyers, d.iap_id_name, d.iap_price, d.iap_type, d.iap_type2, d.iap_type3, d.iap_type4, d.iap_type8
    FROM agg a JOIN rep r ON a.iap_id=r.iap_id LEFT JOIN v1090.dim_iap d ON a.iap_id=d.iap_id ORDER BY a.usd DESC""", "cand_14d", limit=20000)
    q(f"""WITH {SRV_DIS}, ord AS (SELECT o.user_id FROM iceberg.v1090.ods_user_order o JOIN srv ON o.server_id=srv.server_id
      WHERE o.partition_date BETWEEN '2026-11-15' AND '2026-11-30' AND o.pay_status=1 AND o.actual_charge>0
      AND o.created_at>=TIMESTAMP '2026-11-16 08:00:00' AND o.created_at<TIMESTAMP '2026-11-30 08:00:00')
    SELECT count(DISTINCT user_id) payers, (SELECT count(*) FROM srv) n_srv FROM ord""", "cand_14d_payers")

if __name__ == "__main__":
    main()
