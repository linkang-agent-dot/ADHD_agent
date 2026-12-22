import sys,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
p=Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_中R付费空间_20261030');sys.path.insert(0,str(p))
from query_spend_baskets import ctes
from query_current_coverage import query
h=ctes('2026-10-23','2026-10-30','2026-10-22').replace('JOIN levels l ON o.user_id=l.user_id','LEFT JOIN levels l ON o.user_id=l.user_id').replace(" AND l.rb IN ('中R','大R')",'')
d=json.loads((p/'iap_dictionary.json').read_text(encoding='utf-8'))['rows'];ids=[x['iap_id'] for x in d if x.get('iap_type2')=='通行证BP' or '手册' in x.get('iap_id_name','') or '通行证' in x.get('iap_id_name','')];inlist=','.join("'"+i+"'" for i in ids)
jobs={'allR_current7_payers':h+" SELECT coalesce(rb,'非R') rb,count(distinct user_id) buyers,count(*) orders,round(sum(pay_price),2) gmv FROM purchases GROUP BY 1",'allR_current7_manuals':h+f" SELECT coalesce(rb,'非R') rb,iap_id,round(pay_price,2) price,count(distinct user_id) buyers,count(*) orders,round(sum(pay_price),2) gmv FROM purchases WHERE iap_id IN ({inlist}) GROUP BY 1,2,3"}
with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(lambda kv:query(*kv),jobs.items()))
