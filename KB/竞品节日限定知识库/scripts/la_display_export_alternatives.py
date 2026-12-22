from la_display_fetch import fetch
from concurrent.futures import ThreadPoolExecutor
import json
paths=['art_extracted','deliverable','art','_local_variant_20260927']
def one(p):
 d=fetch('entries','directories/'+p+'.json',path=p);return {'path':p,'total':len(d['items']),'items':[(x['name'],x['dir']) for x in d['items'][:45]]}
with ThreadPoolExecutor(max_workers=4) as pool:
 for row in pool.map(one,paths):print(json.dumps(row,ensure_ascii=False))
