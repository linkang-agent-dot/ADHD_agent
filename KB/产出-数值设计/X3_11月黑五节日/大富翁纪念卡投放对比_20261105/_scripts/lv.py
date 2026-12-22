from common import *
import json
out={}
for c in [85,87,90,91,93,94,95,96]:
    r=q(f"""SELECT user_id, max(TRY_CAST(json_extract_scalar(event_paramter,'$.MemorialCardLevel') AS integer)) lv
FROM v1090.ods_user_event WHERE event_name='MemorialCardLevelUp' AND partition_date>='2026-08-25'
AND json_extract_scalar(event_paramter,'$.MemorialCardID')='{c}' GROUP BY 1""")
    print(c,len(r),flush=True); out[c]=r
json.dump(out,open('lv.json','w',encoding='utf-8'))
