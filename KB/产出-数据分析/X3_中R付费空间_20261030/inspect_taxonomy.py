from pathlib import Path
import sys
sys.path.insert(0,r'C:\ADHD_agent\KB\产出-数据分析\X3_中R付费空间_20261030')
from query_current_coverage import query
query('current_iap_taxonomy', '''SELECT iap_type,iap_type2,iap_type3,iap_type4,iap_type5,iap_type6,count(*) n, min(iap_id_name) example FROM iceberg.v1090.dim_iap GROUP BY 1,2,3,4,5,6 ORDER BY n DESC LIMIT 180''')
