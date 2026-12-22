import json,collections,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
P=Path(__file__).resolve().parent
gt=json.loads((P/'blackfriday_ground_truth.json').read_text(encoding='utf-8'))
cfg=json.loads((P/'config.json').read_text(encoding='utf-8'))['tables']
star={r['Id']:r['Star'] for r in cfg['CardGallary__CardGallary']}
own=set(); agg=collections.defaultdict(collections.Counter); out=[]
for o in gt['opens']:
    if not o['cards']:continue
    new=collections.Counter(); total=collections.Counter(); details=[]
    for c in o['card_ids']:
        s=star[c['id']]; total[s]+=c['qty']; n=int(c['id'] not in own)
        new[s]+=n; details.append(dict(**c,star=s,first=n,repeats=c['qty']-n));own.add(c['id'])
    row=dict(time=o['time'],item=o['item'],used=o['used'],total=dict(total),new=dict(new),repeats={s:total[s]-new[s] for s in total},details=details,collection=len(own))
    out.append(row)
    for s in total:
        agg[o['item']][f'total_{s}']+=total[s];agg[o['item']][f'new_{s}']+=new[s]
    print({k:v for k,v in row.items() if k!='details'})
print('SUMMARY',{k:dict(v) for k,v in agg.items()})
(P/'repeats.json').write_text(json.dumps(dict(events=out,summary={k:dict(v) for k,v in agg.items()}),ensure_ascii=False,indent=2),encoding='utf-8')
