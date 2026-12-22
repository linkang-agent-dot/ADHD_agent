"""固定已结束万圣P2的唯一服窗，圈全实际售卖的大富翁供给，再生成到档累计实付查询。"""
from pathlib import Path
import json,csv
R=Path(__file__).resolve().parents[1]
def read(n):return json.loads((R/n).read_text('utf-8'))
def table(n):
    a=list(csv.reader((R/'sources'/n).open(encoding='utf-8-sig',newline=''),delimiter='\t'))
    h=next(i for i,x in enumerate(a) if x and x[0]=='ID')
    return [dict(zip(a[h],x)) for x in a[h+1:] if x and x[0].isdigit()]
c=read('sources/cohort.json');assert not c['overlap']
packs={x['ID']:x for x in table('Pack__Pack.tsv')}
candidates={x['ID'] for x in read('sources/voyage_sku_candidates.json')}
inventory=read('evidence/orders_inventory.json')['data']
sku=[]
for x in inventory:
    if x['iap_id'] not in candidates:continue
    p=packs[x['iap_id']]
    # BP只接受本期轨道，不把其他期BP算进本期；成就同理。
    if p['PackType']=='18' and p['ID'] not in ('130103','130104'):continue
    if p['PackType']=='26' and p['ID'] not in [str(y) for y in range(2801107,2801113)]:continue
    if not (float(x['usd'])>0):continue
    kind='BP' if p['PackType']=='18' else '成就' if p['PackType']=='26' else '存钱罐' if p['ID'] in ('280002','280004','280005') else '罗盘及混合礼包'
    sku.append({**x,'name':p['列1'],'kind':kind,'reward':p['Content']})
assert len(sku)>20
(R/'sources/paid_sku.json').write_text(json.dumps(sku,ensure_ascii=False,indent=2),encoding='utf-8')
sv=','.join("'"+x+"'" for x in c['servers']);sk=','.join("'"+x['iap_id']+"'" for x in sku)
win=f"partition_date>='2026-10-24' AND partition_date<='2026-10-29' AND created_at>=TIMESTAMP '{c['start']}' AND created_at<=TIMESTAMP '{c['end']}' AND server_id IN ({sv})"
common=f"""WITH raw_orders AS (
 SELECT *,row_number() OVER(PARTITION BY server_id,user_id,COALESCE(NULLIF(order_id,''),concat(cast(created_at AS varchar),':',iap_id,':',cast(pay_price AS varchar))) ORDER BY etl_time DESC) rn
 FROM iceberg.v1090.ods_user_order WHERE {win} AND pay_status=1
), orders AS (
 SELECT server_id,user_id,created_at,cast(pay_price AS double) all_usd,
 CASE WHEN iap_id IN ({sk}) THEN cast(pay_price AS double) ELSE 0.0 END line_usd,
 CASE WHEN iap_id IN ({sk}) THEN 1 ELSE 0 END line_orders
 FROM raw_orders WHERE rn=1
), dice AS (
 SELECT server_id,user_id,created_at,sum(change_count) dice
 FROM iceberg.v1090.ods_user_asset WHERE {win}
 AND asset_id IN ('Item_1057','Item_1058') AND change_type='2' AND reason_id='activity_voyage'
 GROUP BY 1,2,3
), stream AS (
 SELECT server_id,user_id,created_at,sum(dice) dice,sum(line_usd) line_usd,sum(all_usd) all_usd,sum(line_orders) line_orders
 FROM (
 SELECT server_id,user_id,created_at,dice,0.0 line_usd,0.0 all_usd,0 line_orders FROM dice
 UNION ALL SELECT server_id,user_id,created_at,0 dice,line_usd,all_usd,line_orders FROM orders
 ) GROUP BY 1,2,3
), running AS (
 SELECT *,sum(dice) OVER w cum_dice,sum(line_usd) OVER w cum_line_usd,
 sum(all_usd) OVER w cum_all_usd,sum(line_orders) OVER w cum_line_orders,
 sum(all_usd) OVER(PARTITION BY server_id,user_id) end_all_usd,
 sum(line_usd) OVER(PARTITION BY server_id,user_id) end_line_usd
 FROM stream WINDOW w AS(PARTITION BY server_id,user_id ORDER BY created_at ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
), reaches AS (
 SELECT server_id,user_id,threshold,min(created_at) reach_at,
 min_by(cum_line_usd,created_at) reach_usd,min_by(cum_all_usd,created_at) reach_all_usd,
 min_by(cum_line_orders,created_at) reach_orders,max(end_all_usd) end_all_usd,max(end_line_usd) end_line_usd
 FROM running CROSS JOIN (VALUES 20,50,100,150,250,350,500,600,700,1000,1500,1800) t(threshold)
 WHERE cum_dice>=threshold GROUP BY 1,2,3
)
"""
sql=common+"""SELECT threshold,count(*) reached_users,count_if(reach_usd>0) line_buyers,
count_if(end_all_usd>0) period_payers_reached,sum(reach_usd) revenue_before_reach,
avg(reach_usd) mean_usd,approx_percentile(reach_usd,0.5) p50_usd,approx_percentile(reach_usd,0.9) p90_usd,
avg(reach_usd) FILTER(WHERE reach_usd>0) paid_mean_usd,
approx_percentile(reach_usd,0.5) FILTER(WHERE reach_usd>0) paid_p50_usd,
approx_percentile(reach_usd,0.9) FILTER(WHERE reach_usd>0) paid_p90_usd,
max(reach_usd) max_usd,count_if(reach_orders>1) repeat_buyers,
avg(end_line_usd) end_line_mean_usd,avg(reach_all_usd) all_game_mean_usd,
min(reach_at) first_reach,max(reach_at) last_reach
FROM reaches GROUP BY 1 ORDER BY 1"""
(R/'sql/stage_cost.sql').write_text(sql,encoding='utf-8')
sql=common+"""SELECT count(DISTINCT concat(server_id,':',user_id)) active_stream_users,
count(DISTINCT concat(server_id,':',user_id)) FILTER(WHERE cum_dice>0) dice_users,
count(DISTINCT concat(server_id,':',user_id)) FILTER(WHERE end_all_usd>0) game_payers,
sum(line_usd) line_revenue,sum(all_usd) game_revenue,sum(dice) consumed_dice
FROM running"""
(R/'sql/cohort_totals.sql').write_text(sql,encoding='utf-8')
print('sku',len(sku),'raw sku revenue',sum(float(x['usd']) for x in sku),'servers',len(c['servers']))
