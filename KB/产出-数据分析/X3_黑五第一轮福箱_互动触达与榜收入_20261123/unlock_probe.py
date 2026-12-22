import json,sys,csv,io
from query import ROOT,batch
sys.stdout.reconfigure(encoding='utf-8')
rs=json.loads((ROOT/'rank_reach_summary.json').read_text(encoding='utf-8'))['rows']
ids=','.join("'"+r['user_id']+"'" for r in rs)
rows=list(csv.reader(io.StringIO((ROOT/'HeroClubInteract__HeroClubInteract.tsv').read_text(encoding='utf-8')),delimiter='\t'))
print('BASE_CFG',[r for r in rows if len(r)>23 and r[1]=='1047' and r[2] in ('0','')],flush=True)
batch({
 'rank_daily_probe':f"SELECT snapshot_type,count(*) n,min(substr(snapshot_value,1,1800)) example,max(created_at) latest FROM iceberg.v1090.ods_user_daily WHERE partition_date BETWEEN '2026-11-22' AND '2026-11-23' AND user_id IN ({ids}) GROUP BY 1",
 'rank_unlock_assets':f"SELECT user_id,server_id,created_at,asset_id,change_type,change_count,reason_id,reason_sub_id,attribute1 FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-01' AND '2026-11-23' AND user_id IN ({ids}) AND (lower(reason_id) LIKE '%interact%' OR (asset_id IN ('Item_5304703','Item_5304711','Item_1230') AND change_type='2')) ORDER BY user_id,created_at",
 'rank_hero_events_probe':f"SELECT change_type,count(*) n,min(attribute1) a1,min(attribute2) a2,min(attribute3) a3 FROM iceberg.v1090.ods_user_hero WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-23' AND user_id IN ({ids}) AND hero_id LIKE '1047%' GROUP BY 1"
})
