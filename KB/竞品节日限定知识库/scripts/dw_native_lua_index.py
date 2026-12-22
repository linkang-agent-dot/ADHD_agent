from dw_native_fetch import fetch,ROOT
import json,csv
r=json.loads((ROOT/'directories/lua_src.json').read_text(encoding='utf-8'));f=next(x for x in r['items'] if x['name']=='index.csv');p=fetch('download','lua/index.csv',parse=False,url=f['url']);rows=list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')));print('rows',len(rows),'keys',list(rows[0]));a=[x for x in rows if any(t in str(x).lower() for t in ['worldtroop','troopskin','marchskin','worldcamera','troopanimation','decoration'])];print(json.dumps(a[:50],ensure_ascii=False)[:5500])
r=fetch('entries','directories/lua_src_listing.json',path='lua_src/listing');print('listing',[(x['name'],x['dir']) for x in r['items']])
