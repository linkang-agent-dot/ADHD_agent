import sys,datetime,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import query_evidence as Q
for day in ['2026-11-22','2026-11-23']:
 Q.run(day+'_orders',f"SELECT order_id,user_id,server_id,iap_id,created_at,currency_type,pay_price,actual_charge,pay_status FROM v1090.ods_user_order WHERE partition_date='{day}' AND user_id='2489140' AND server_id='2590' ORDER BY created_at LIMIT 1000")
 Q.run(day+'_gold_coupon_assets',f"SELECT user_id,server_id,created_at,asset_id,change_type,change_count,balance,reason_id,reason_sub_id,reason_status FROM v1090.ods_user_asset WHERE partition_date='{day}' AND user_id='2489140' AND server_id='2590' AND asset_id IN ('Item_3740000','Item_1700') ORDER BY created_at LIMIT 1000")
