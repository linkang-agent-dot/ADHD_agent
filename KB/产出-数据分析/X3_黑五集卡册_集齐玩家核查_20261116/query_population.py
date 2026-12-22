import sys,json,concurrent.futures,time
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
P=Path(__file__).resolve().parent
PREV=P.parent/'X3_玩家2234406_集卡核查_20261116'
cfg=json.loads((PREV/'config.json').read_text(encoding='utf-8'))['tables']
CARDS=[r for r in cfg['CardGallary__CardGallary'] if int(r['Id'])>=11232601]
ASSETS=','.join("'Card_"+r['Id']+"'" for r in CARDS)
MAP=','.join("('Card_"+r['Id']+"',"+r['Star']+")" for r in CARDS)
START="2026-11-13 08:00:00"
def run(name,sql):
    (P/(name+'.sql')).write_text(sql,encoding='utf-8')
    t=time.time(); rows=execute_sql(sql,'TRINO_HF')
    if len(rows)>=50000:raise ValueError('Possible API 50000 row truncation: '+name)
    (P/(name+'.json')).write_text(json.dumps(rows,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
    print(name,len(rows),'rows',round(time.time()-t,1),'seconds',flush=True)
    return rows
def initial():
    jobs=[
    ('progress',f"""WITH f AS (
      SELECT user_id,asset_id,min(created_at) first_at,max_by(server_id,created_at) server_id
      FROM iceberg.v1090.ods_user_asset
      WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-16'
      AND created_at>=TIMESTAMP '{START}' AND change_type='1' AND asset_id IN ({ASSETS})
      GROUP BY 1,2)
      SELECT user_id,max_by(server_id,first_at) server_id,count(*) n_cards,min(first_at) first_card_at,max(first_at) latest_new_at
      FROM f GROUP BY 1 ORDER BY n_cards DESC,latest_new_at"""),
    ('claimed',"""SELECT user_id,max_by(server_id,created_at) server_id,min(created_at) first_claim_at,
       array_agg(DISTINCT asset_id) assets,count(*) reward_rows
       FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-16'
       AND created_at>=TIMESTAMP '2026-11-13 08:00:00' AND change_type='1'
       AND asset_id IN ('Item_151110','Item_82050') AND reason_id='card_gallary_book_reward'
       GROUP BY 1 ORDER BY first_claim_at"""),
    ('snapshot_completed_1115',f"""SELECT user_id,count(DISTINCT asset_id) n_cards FROM iceberg.v1090.dl_active_user_asset_balance_d
       WHERE partition_date='2026-11-15' AND asset_id IN ({ASSETS}) AND try_cast(balance AS bigint)>0
       GROUP BY 1 HAVING count(DISTINCT asset_id)=54"""),
    ('watermark',"SELECT max(created_at) latest_at FROM iceberg.v1090.ods_user_asset WHERE partition_date='2026-11-16'")]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        fs=[pool.submit(run,*job) for job in jobs]
        for f in concurrent.futures.as_completed(fs):f.result()
def baseline():
    run('baseline_1112',f"SELECT user_id,count(DISTINCT asset_id) n_cards FROM iceberg.v1090.dl_active_user_asset_balance_d WHERE partition_date='2026-11-12' AND asset_id IN ({ASSETS}) AND try_cast(balance AS bigint)>0 GROUP BY 1")
def paid_paths():
    run('all_cardbook_orders',"SELECT created_at,user_id,server_id,iap_id,pay_price,pay_status,currency_type,order_id FROM iceberg.v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-16' AND created_at>=TIMESTAMP '2026-11-13 08:00:00' AND pay_status=1 AND iap_id IN ('2081001','2081002','2081003','2081004','2081005','2081006','2081007')")
if __name__=='__main__':
    {'initial':initial,'baseline':baseline,'paid_paths':paid_paths}[sys.argv[1] if len(sys.argv)>1 else 'initial']()
