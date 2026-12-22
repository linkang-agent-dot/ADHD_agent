import sys,json
sys.path.insert(0,r'C:\ADHD_agent\skills\ai-to-sql\scripts')
sys.stdout.reconfigure(encoding='utf-8')
from _datain_api import execute_sql
def q(sql):
    r=execute_sql(sql,'TRINO_HF')
    return r
CARDS="'Item_180085','Item_180087','Item_180090','Item_180091','Item_180093','Item_180094','Item_180095','Item_180096'"
