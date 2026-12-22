from pathlib import Path
import sys,json,os,winreg,datetime
ROOT=Path(__file__).parent
sys.path.insert(0,r'C:/ADHD_agent/.agents/skills/ai-to-sql/scripts')
from _datain_api import execute_sql
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
def run(name,sql):
    assert sql.lstrip().upper().startswith(('SELECT','DESCRIBE','SHOW'))
    (ROOT/(name+'.sql')).write_text(sql,encoding='utf-8')
    rows=execute_sql(sql,'TRINO_HF')
    result={'queried_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'datasource':'TRINO_HF','sql':sql,'rows':rows}
    (ROOT/(name+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
    print(name,'ROWS',len(rows));print(json.dumps(rows[:12],ensure_ascii=False,default=str)[:4500]);return rows
if __name__=='__main__':
    day=sys.argv[1]
    if sys.argv[2]=='orders':run(day+'_orders',f"SELECT order_id,user_id,server_id,iap_id,created_at,currency_type,pay_price,actual_charge,pay_status FROM v1090.ods_user_order WHERE partition_date='{day}' AND user_id='2489140' AND server_id='2590' ORDER BY created_at DESC LIMIT 1000")
    elif sys.argv[2]=='assets':run(day+'_coupon_assets',f"SELECT user_id,server_id,created_at,asset_id,change_type,change_count,balance,reason_id,reason_sub_id,reason_status FROM v1090.ods_user_asset WHERE partition_date='{day}' AND user_id='2489140' AND server_id='2590' AND (asset_id='Item_3740000' OR reason_sub_id='3740014') ORDER BY created_at LIMIT 1000")
