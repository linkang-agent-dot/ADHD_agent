import json,sys,subprocess,shutil
from query import ROOT,query
sys.stdout.reconfigure(encoding='utf-8')
rs=json.loads((ROOT/'rank_interact_unlock_summary.json').read_text(encoding='utf-8'))['rows']
ids=','.join("'"+r['user_id']+"'" for r in rs if r['supreme_skin_confirmed'])
query('bf_owner_token_ledger',f"SELECT user_id,created_at,change_type,change_count,balance,reason_id,reason_sub_id FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-01' AND '2026-11-23' AND created_at<TIMESTAMP '2026-11-23 16:34:44' AND user_id IN ({ids}) AND asset_id='Item_1230' ORDER BY user_id,created_at")
exe=shutil.which('logcli');assert exe
expr='{env="prod",type="app/v1",module="PlayService",serverid="1910"} |= "UID[1687265]" |= "HeroClubInteractLayerUnlock success"'
r=subprocess.run([exe,'query','--addr=http://47.254.84.111:3100','--org-id=1090-x3-9a0d24f0','--from=2026-11-20T22:40:00Z','--to=2026-11-20T23:10:00Z','--limit=100','--output=jsonl','--quiet',expr],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=120)
(ROOT/'rank3_prior_unlock.jsonl').write_text(r.stdout,encoding='utf-8');(ROOT/'rank3_prior_unlock.stderr.txt').write_text(r.stderr,encoding='utf-8')
print('RANK3_PRIOR_UNLOCK',r.returncode,r.stdout[:2500],r.stderr[:200])
