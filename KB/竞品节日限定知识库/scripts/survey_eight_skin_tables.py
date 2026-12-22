"""Inspect newly obtained decoration registries and image index schemas."""
import csv,json
from collections import Counter
from pathlib import Path
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
for game in ['last_war','lastz','dark_war_survival']:
    for p in (CACHE/game/'tables').glob('*.csv'):
        with p.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
        groups={k:dict(Counter(r[k] for r in rows)) for k in ['type','Type','sort','decoration_type'] if rows and k in rows[0]}
        print(json.dumps({'game':game,'file':p.name,'rows':len(rows),'keys':list(rows[0]) if rows else [],'first':rows[:1],'groups':groups},ensure_ascii=False)[:3500])
for game,name in [('last_war','art_index.csv'),('dark_war_survival','assets_index.csv'),('Top-Force','assets_index.csv'),('State_of_Survival','assets_index.csv')]:
    p=CACHE/game/'art_index'/name
    with p.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        first=next(reader)
    print(json.dumps({'image_index':game,'bytes':p.stat().st_size,'keys':list(first),'first':first},ensure_ascii=False)[:2000])
