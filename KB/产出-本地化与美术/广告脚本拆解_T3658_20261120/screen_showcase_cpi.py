"""Audit all listed showcase batches for a CPI ceiling, then flag review candidates."""
from pathlib import Path
import concurrent.futures
import json
import math
import re
import sys
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
root=Path(__file__).resolve().parent
base='https://demo.tap4fun.com/showcase_e0dcba6e/'
ceiling=float(sys.argv[1]) if len(sys.argv)>1 else .55
def get(path):
    with urllib.request.urlopen(base+path,timeout=45) as response:
        return json.load(response)
index=get('data/index.json')
(root/'index_snapshot_CPI055.json').write_text(json.dumps(index,ensure_ascii=False),encoding='utf-8')
keys={b['key'] for b in index['batches']}
def fetch(key):
    data=get('data/'+key+'.json')
    assert isinstance(data,dict) and isinstance(data.get('items'),list),key
    assert data.get('key',key)==key,(key,data.get('key'))
    (root/(key+'.json')).write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
    return key,data
pattern=re.compile(r'审查|筛查|审问|检疫|检测|检查|查验|安检|证件|身份|放行|拒绝|感染|隔离|体温|入境|边境|边检|门卫|守门|僵尸|丧尸|伪人|寄生|收容|甄别|通行|识别|checkpoint|quarant|inspect|passport|papers|border|night.?shift|gate|scan|not.?my|not.?a.?human|doppel|infect|identity',re.I)
low=[];errors=[];total=0
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
    futures={pool.submit(fetch,k):k for k in keys}
    for future in concurrent.futures.as_completed(futures):
        try:
            key,data=future.result()
            total+=len(data['items'])
            for item in data['items']:
                value=item.get('cpi')
                if not isinstance(value,(float,int)) or not math.isfinite(value) or not 0<value<=ceiling+1e-9:
                    continue
                row=dict(item);row['batch_key']=key
                semantic=' '.join(str(item.get(k,'')) for k in ['name','full','gtags','aplay_why','aplay_sig'])
                row['review_relevance_hint']=bool(pattern.search(semantic))
                row['source_url']=base+'?batch='+key+'&video='+urllib.parse.quote(item.get('mp4') or '',safe='')
                low.append(row)
        except Exception as exc:
            errors.append({'batch':futures[future],'error':str(exc)})
low.sort(key=lambda r:(not r['review_relevance_hint'],r['cpi']))
report={'ceiling':ceiling,'batch_count':len(keys),'loaded_records':total,'low_cpi_count':len(low),'relevance_hint_count':sum(r['review_relevance_hint'] for r in low),'errors':errors,'rows':low}
(root/'全站CPI055_原始候选.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='rows'},ensure_ascii=False))
for row in low:
    print(json.dumps({k:row.get(k) for k in ['batch_key','id','name','cpi','ctr','ir','r3','r15','spend','sh_male','sh_m35','review_relevance_hint','gtags','mp4']},ensure_ascii=False))
