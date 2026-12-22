import json,sys
from query import ROOT,query
sys.stdout.reconfigure(encoding='utf-8')
rs=json.loads((ROOT/'rank_interact_unlock_summary.json').read_text(encoding='utf-8'))['rows']
ids=','.join("'"+r['user_id']+"'" for r in rs if r['supreme_skin_confirmed'])
query('bf_owner_login_dlc',f"SELECT user_id,created_at,platform,device_name,app_version,attribute4 patch_ver,attribute1,to_hex(sha256(to_utf8(coalesce(device_id,'')))) device_hash FROM iceberg.v1090.ods_user_login WHERE partition_date BETWEEN '2026-11-22' AND '2026-11-23' AND created_at<TIMESTAMP '2026-11-23 16:34:44' AND user_id IN ({ids}) ORDER BY user_id,created_at")
