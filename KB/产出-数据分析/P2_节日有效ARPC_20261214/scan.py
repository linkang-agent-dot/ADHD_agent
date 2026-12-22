from api import *
import concurrent.futures
dates='03-29 04-16 06-13 06-20 06-26 07-23 08-15 08-22 09-10 09-25 10-06 10-25 11-05 11-20 12-03'.split()
def scan(d):
 a=q('scan'+d,f"""select reason_id,asset_id,count(*) n from v1041.ods_user_asset where partition_date='2026-{d}' and change_type='2' group by 1,2 having count(*)>1500 order by 3 desc""")
 print(d,len(a),flush=True)
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(scan,dates))
