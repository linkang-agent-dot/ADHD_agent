import sys,json,collections
from pathlib import Path
p=Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_中R付费空间_20261030')
sys.stdout.reconfigure(encoding='utf-8');sys.path.insert(0,str(p))
from query_spend_baskets import ctes,SERVERS
from query_current_coverage import query
from concurrent.futures import ThreadPoolExecutor
jobs={}
for label,start,end,base in [('anniv28','2026-09-04','2026-10-02','2026-09-03'),('current28','2026-10-02','2026-10-30','2026-10-01')]:
 jobs[label+'_active_unique']=ctes(start,end,base)+f''' SELECT l.rb,l.level_source,count(distinct o.user_id) active_users,count(distinct CASE WHEN try_cast(o.server_id AS integer) IN ({SERVERS}) THEN o.user_id END) active_legacy96 FROM iceberg.v1090.ods_user_login o JOIN levels l ON o.user_id=l.user_id WHERE o.partition_date BETWEEN '{start}' AND '{end}' AND o.created_at>=TIMESTAMP '{start} 08:00:00' AND o.created_at<TIMESTAMP '{end} 08:00:00' AND l.rb IN ('中R','大R') GROUP BY 1,2'''
with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(lambda kv:query(*kv),jobs.items()))
d=json.loads((p/'iap_dictionary.json').read_text(encoding='utf-8'))['rows']
for field in ['iap_type','iap_type2','iap_type3','iap_type4']:
 print(field,collections.Counter(r[field] for r in d))
print('SKIN_SAMPLE',json.dumps([r for r in d if any('皮肤' in str(r.get(f,'')) for f in ['iap_type','iap_type2','iap_type3','iap_type6'])][:12],ensure_ascii=False))
