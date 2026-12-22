import sys
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
print(execute_sql("SELECT * FROM v1090.dl_active_user_asset_balance_d WHERE partition_date='2026-11-04' LIMIT 3", 'TRINO_HF'))
