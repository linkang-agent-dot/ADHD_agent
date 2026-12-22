import json,sys
from query import ROOT,query,git
sys.stdout.reconfigure(encoding='utf-8')
rs=json.loads((ROOT/'rank_reach_summary.json').read_text(encoding='utf-8'))['rows']
ids=','.join("'"+r['user_id']+"'" for r in rs)
txt=git('gdconfig/tsv/Hero__HeroSkin.tsv')
(ROOT/'Hero__HeroSkin.tsv').write_text(txt,encoding='utf-8')
query('rank_skin_unlocks',f"SELECT user_id,server_id,created_at,asset_id,change_type,change_count,balance,reason_id,reason_sub_id FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-01' AND '2026-11-23' AND user_id IN ({ids}) AND asset_id IN ('HeroSkin_104702','HeroSkin_104703','Item_5304703','Item_5304711') ORDER BY user_id,created_at")
