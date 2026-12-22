"""补：族/整链去重买家（task-checker 三件套）。折扣券三族从 cov_orders 去重；赛季链/集卡册链 14 天去重买家走 Datain。写回 gt。"""
import json
from q import q
B = r"C:\ADHD_agent\KB\产出-数据分析\X3_黑五_折扣券一期回归_20261130\sql\raw\cov_orders.json"
rows = json.load(open(B, encoding='utf-8'))['rows']
fam = {}
for r in rows:
    t = r['created_at'][:19]
    if not ('2026-11-26 08:00:00' <= t < '2026-11-29 08:00:00'):
        continue
    k = {'2071': '罗盘2071', '2085': '挖孔2085', '2800': '珍宝罐2800'}[r['iap_id'][:4]]
    fam.setdefault(k, set()).add(r['user_id'])
SRV = """srv AS (SELECT DISTINCT server_id FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-26' AND '2026-11-29'
   AND asset_id='Item_1278' AND reason_id='activity_reward' AND change_type='1' AND created_at>=TIMESTAMP '2026-11-26 08:00:00' AND created_at<TIMESTAMP '2026-11-29 08:00:00')"""
ch = q(f"""WITH {SRV} SELECT CASE WHEN o.iap_id LIKE '58222%' THEN 'S2' WHEN o.iap_id LIKE '58212%' THEN 'S1' ELSE 'CB' END c, count(DISTINCT o.user_id) u
FROM iceberg.v1090.ods_user_order o JOIN srv ON o.server_id=srv.server_id
WHERE o.partition_date BETWEEN '2026-11-15' AND '2026-11-30' AND o.pay_status=1 AND o.actual_charge>0
AND o.created_at>=TIMESTAMP '2026-11-16 08:00:00' AND o.created_at<TIMESTAMP '2026-11-30 08:00:00'
AND o.iap_id IN ('5822201','5822203','5822205','5822207','5822209','5821201','5821203','5821205','5821207','5821209','2081001','2081002','2081003','2081004','2081005')
GROUP BY 1""", "chain_buyers")
P = r"C:\ADHD_agent\KB\产出-数据分析\X3_黑五_W2四项回归汇总_20261130\券SKU调整_gt.json"
G = json.load(open(P, encoding='utf-8'))
for k, v in G['dis']['sum']['fam'].items():
    v['buyers'] = len(fam[k]); v['payrate_pct'] = round(len(fam[k]) / G['dis']['payers_win'] * 100, 2)
    v['arpu_payer'] = round(v['win_usd'] / G['dis']['payers_win'], 3)
cm = {x['c']: x['u'] for x in ch}
pay = G['cand']['payers_14d']
for k, v in G['cand']['chain_fam'].items():
    key = 'S2' if 'S2' in k else ('S1' if 'S1' in k else 'CB')
    v['buyers'] = cm[key]; v['payrate_pct'] = round(cm[key] / pay * 100, 2); v['arpu_payer'] = round(v['usd_14d'] / pay, 3)
for r in G['dbl']['rows']:
    r['arpu_payer'] = round(r['win_pair_usd'] / G['dbl']['payers'], 3)
for r in G['dis']['rows']:
    r['arpu_payer'] = round(r['win_usd'] / G['dis']['payers_win'], 3)
for b in G['cand']['pass']:
    b['arpu_payer'] = round(b['usd_14d'] / pay, 3)
json.dump(G, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print({k: (v['buyers'], v['payrate_pct']) for k, v in G['dis']['sum']['fam'].items()}, cm)
