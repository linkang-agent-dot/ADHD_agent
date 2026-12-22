from dw_native_fetch import fetch
from concurrent.futures import ThreadPoolExecutor
import json
paths=['lua_src','assets','raw','sf']
def one(p):
 d=fetch('entries','directories/'+p+'.json',path=p);return {'path':p,'items':[(x['name'],x['dir']) for x in d['items'][:45]],'total':len(d['items'])}
with ThreadPoolExecutor(max_workers=4) as pool:
 for r in pool.map(one,paths):print(json.dumps(r,ensure_ascii=False))
