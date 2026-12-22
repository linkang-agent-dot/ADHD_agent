from get import *
import re
more=[]
for f in FESTS:
 for r in json.loads(P(f+'.json').read_text()):
  if re.fullmatch('activity_crafting|activity_voyage|actv_marble|wine_cup|circus_gacha|.*treasure.*|.*gashapon.*|.*capsule.*',r['reason_id']) and r['asset_id']!='Item_1058':
   print(f,r,flush=True)
   n=(datetime.date.fromisoformat(r['en'])-datetime.date.fromisoformat(r['st'])).days+1
   if n>=4:more.append([f+r['asset_id'][5:],f,r['st'][5:],n,r['asset_id'][5:],r['reason_id']])
P('jobs.json').write_text(json.dumps(jobs+more))
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(job,more))
