"""Print bounded registry/source candidates from observed directory responses."""
import csv,json,re
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
EV=ROOT/'evidence/20261116'
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
for game,file in [('last_war','tables_raw_last_war.json'),('lastz','package_tables_lastz.json'),('dark_war_survival','tables_raw_dark_war_survival.json'),('puzzles_and_survival','package_tables_puzzles_and_survival.json'),('Top-Force','package_tables_Top-Force.json')]:
    obj=json.loads((EV/file).read_text(encoding='utf-8'))
    names=[r['name'] for r in obj['items'] if not r.get('dir') and re.search('deco|dress|castle|exterior|coat|queue|march|car|skin|model|appearance',r.get('name',''),re.I)]
    print(json.dumps({'game':game,'registry_candidates':names},ensure_ascii=False))
for game in ['last_war','dark_war_survival','Top-Force','State_of_Survival']:
    path=CACHE/game/'art_index_entries.json'
    data=json.loads(path.read_text(encoding='utf-8'))
    print('ART_INDEX',game,[r['name'] for r in data['items']])
path=Path(r'D:\gamelab_cache\State_of_Survival\probe_20261116\tables\itemlist.csv')
with path.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
print('SS_ITEM_KEYS',list(rows[0]))
for r in rows:
    if r['InternalId'] in ['201744','224880','224881']:print('SS_ITEM',json.dumps(r,ensure_ascii=False)[:1500])
