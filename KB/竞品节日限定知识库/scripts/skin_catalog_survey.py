"""Survey existing skin-table schemas before choosing per-game registry adapters."""
import csv
import json
from pathlib import Path

CACHE=Path(r'D:\gamelab_cache')
GAMES=['wos','last_war','lastz','dark_war_survival','last_asylum','puzzles_and_survival','Top-Force','State_of_Survival']
for game in GAMES:
    base=CACHE/game/'probe_20261116'
    tables=base/'tables'
    selected=[p for p in tables.glob('*.csv') if any(k in p.stem.lower() for k in ['skin','dress','surface','decorate','appearance','world','march'])]
    result=[]
    for p in selected:
        with p.open(encoding='utf-8-sig',newline='') as f:
            rows=list(csv.DictReader(f))
        result.append({'file':p.name,'rows':len(rows),'keys':list(rows[0]) if rows else [],'first':dict(list(rows[0].items())[:18]) if rows else {}})
    print(json.dumps({'game':game,'files':[p.name for p in base.iterdir() if p.is_file()],
                      'schema':result},ensure_ascii=False))
