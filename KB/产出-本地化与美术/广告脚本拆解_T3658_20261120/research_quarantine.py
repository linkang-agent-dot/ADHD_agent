"""Read-only quarantine reference retrieval; actual relevance is checked from video."""
from pathlib import Path
import concurrent.futures
import json
import re
import sys
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
root=Path(__file__).resolve().parent
base='https://demo.tap4fun.com/showcase_e0dcba6e/'
pattern=re.compile(r'检查|检疫|检测|查验|安检|证件|身份|放行|伪人|寄生|checkpoint|inspect|immigration|papers',re.I)
index=json.loads((root/'index_snapshot.json').read_text(encoding='utf-8-sig'))
keys={b['key'] for b in index['batches'] if any(pattern.search(str(i.get('name',''))+' '+str(i.get('full',''))) for i in b.get('scope_items',[]))}
keys.add('b99')
def fetch(key):
    with urllib.request.urlopen(base+'data/'+key+'.json',timeout=40) as response:
        data=json.load(response)
    assert isinstance(data,dict) and isinstance(data.get('items'),list), key
    assert data.get('key',key)==key,(key,data.get('key'))
    (root/(key+'.json')).write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
    return key,data
rows=[];errors=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
    futures={pool.submit(fetch,k):k for k in keys}
    for future in concurrent.futures.as_completed(futures):
        try:
            key,data=future.result()
            for item in data['items']:
                if pattern.search(str(item.get('name',''))+' '+str(item.get('full',''))) or item.get('id')=='T3820':
                    item=dict(item);item['batch_key']=key;rows.append(item)
        except Exception as exc:
            errors.append({'batch':futures[future],'error':str(exc)})
report={'goal':'检疫广告找原片：先检查/身份/感染检测/放行相关，再比较指标并目视确认','batches':len(keys),'count':len(rows),'errors':errors,'rows':rows}
(root/'检疫候选_专项.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:report[k] for k in ['batches','count','errors']},ensure_ascii=False))
valid=[r for r in rows if isinstance(r.get('cpi'),(float,int)) and r['cpi']>0 and r.get('mp4')]
for row in sorted(valid,key=lambda r:r['cpi'])[:32]:
    print(json.dumps({k:row.get(k) for k in ['batch_key','id','name','dur','cpi','ctr','ir','r3','r15','spend','sh_male','sh_m35']},ensure_ascii=False))
