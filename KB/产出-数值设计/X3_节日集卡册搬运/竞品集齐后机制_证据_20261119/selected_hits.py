import csv,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
csv.field_size_limit(10000000)
for p in sorted(ROOT.glob('*/selected/*')):
    if p.suffix not in ('.jsonl','.csv','.json') or p.name.startswith('souvenir_'):continue
    if p.suffix=='.jsonl': rows=[json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l]
    elif p.suffix=='.csv':rows=list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')))
    else:
        ob=json.loads(p.read_text(encoding='utf-8'));print(p.parent.parent.name,p.name,'JSON shape',type(ob).__name__,str(ob)[:300]);continue
    print(p.parent.parent.name,p.name,'ROWS',len(rows),'SCHEMA',list(rows[0]) if rows else [])
    hits=[]
    for i,r in enumerate(rows,1):
        s=' '.join(str(v) for v in r.values())
        if re.search(r'卡册|集卡|收藏册|集齐|集满|album|收集.{0,20}重置|重置.{0,20}收集',s,re.I):hits.append({'record':i,**r})
    (p.parent/(p.stem+'_hits.json')).write_text(json.dumps(hits,ensure_ascii=False,indent=2),encoding='utf-8')
    for r in hits[:25]:print(json.dumps(r,ensure_ascii=False)[:3200])
print('TopForce README', (ROOT/'Top-Force/selected/README.md').read_text(encoding='utf-8'))
for name in ['souvenir_card_collection.csv','souvenir_card_main_series.csv','souvenir_card_sub_series.csv','souvenir_card_rarity.csv']:
    p=ROOT/'State_of_Survival/selected'/name
    with p.open(encoding='utf-8-sig') as f:
        print(name,'\n',''.join([next(f) for _ in range(3)]))
