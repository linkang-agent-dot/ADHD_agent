import sys, os, json, time, concurrent.futures
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
ROOT = Path(__file__).resolve().parent
def run(name, sql):
    (ROOT / (name+'.sql')).write_text(sql, encoding='utf-8')
    t=time.time()
    rows=execute_sql(sql, 'TRINO_HF')
    if len(rows)>=50000: raise RuntimeError('Possible API truncation')
    (ROOT / (name+'.json')).write_text(json.dumps(rows, ensure_ascii=False, indent=2, default=str),encoding='utf-8')
    print(name,len(rows),round(time.time()-t,1),flush=True)
    return rows
if __name__=='__main__':
    jobs=[]
    for month,end in [('06','30'),('07','31'),('08','31'),('09','30'),('10','31'),('11','16')]:
        jobs.append(('assets_'+month, f"SELECT created_at,server_id,asset_id,change_type,change_count,balance,reason_id,reason_sub_id FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '2026-{month}-01' AND '2026-{month}-{end}' AND user_id='2234406' AND (asset_id LIKE 'Card_%' OR asset_id BETWEEN 'Item_230000' AND 'Item_230015' OR reason_id LIKE '%card_gallary%') ORDER BY created_at"))
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures=[pool.submit(run,*job) for job in jobs]
        for future in concurrent.futures.as_completed(futures): future.result()
