"""Print named samples per explicit registry type to keep category mapping evidence-based."""
import csv,json
from collections import defaultdict
from pathlib import Path
CACHE=Path(r'D:\gamelab_cache')
NEW=CACHE/'skin_catalog_8games_20261117'
for game,name,langfile in [('last_war','lw_decoration.csv',None),('lastz','decoration.csv','zh_CN.json'),('dark_war_survival','decoration.csv','ChineseSimplified.json')]:
    with (NEW/game/'tables'/name).open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    lang=json.loads((CACHE/game/'probe_20261116/lang'/(langfile or 'zh_CN.json')).read_text(encoding='utf-8'))
    groups=defaultdict(list)
    for r in rows:
        if len(groups[r['type']])<2:groups[r['type']].append({k:lang.get(v,v) if k=='name' else v for k,v in r.items() if k in ['id','name','icon','model','model_world','image']})
    print(json.dumps({'game':game,'samples':groups},ensure_ascii=False))
for game,name in [('puzzles_and_survival','marchmodel.csv'),('puzzles_and_survival','playerexterior.csv'),('Top-Force','MapMarchConf.csv')]:
    p=NEW/game/'tables'/name
    if not p.exists():continue
    with p.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    print(json.dumps({'game':game,'table':name,'rows':len(rows),'keys':list(rows[0]) if rows else [],'samples':rows[:2]},ensure_ascii=False)[:2400])
with (CACHE/'Top-Force/probe_20261116/tables/SkinConf.csv').open(encoding='utf-8-sig',newline='') as f:rs=list(csv.DictReader(f))
print('TOPFORCE',json.dumps([{k:r[k] for k in ['ID','Name__CN','Icon','ModelWorld','ItemShowType']} for r in rs[:8]],ensure_ascii=False))
print('TOPFORCE_ICON_PREFIXES',[(r['ID'],r['Icon'],r['Name__CN']) for r in rs if r['ItemShowType']=='True'])
