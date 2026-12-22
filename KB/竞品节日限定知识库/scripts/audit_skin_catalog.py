"""Bounded QA report: preview reuse, custom appearances and source effect candidates."""
import csv,json,re
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
obj=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
images=defaultdict(list)
for r in obj['records']:
    if r.get('preview_image'):images[r['preview_image']['path']].append(r['name'])
print(json.dumps({'image_reuse_over_3':[{'names':names[:6],'count':len(names)} for names in images.values() if len(names)>3],
 'sets':len(obj['special_sets']),'custom':sum(r.get('special_type')=='定制外显' for r in obj['records'])},ensure_ascii=False))
items=[]
for p in (CACHE/'last_war/vfx').glob('catalog_p*.json'):
    if re.fullmatch(r'catalog_p\d+\.json',p.name):items.extend(json.loads(p.read_text(encoding='utf-8'))['items'])
for term in ['doomsday','valentine','easter2024','newvip17','music2024','yundong2024','halloween2024','christmas2025','siyecao']:
    matches=[a for a in items if term in a['name'].lower()]
    print(json.dumps({'term':term,'matches':len(matches),'names':[a['name'] for a in matches[:5]]},ensure_ascii=False))
base=Path(r'D:\gamelab_cache\State_of_Survival\probe_20261116\tables')
with (base/'dress_up_main.csv').open(encoding='utf-8-sig',newline='') as f:dress={r['InternalId']:r for r in csv.DictReader(f)}
with (base/'itemlist.csv').open(encoding='utf-8-sig',newline='') as f:items=list(csv.DictReader(f))
suit=next(s for s in obj['special_sets'] if s['key']=='SS-SUIT-281000046')
print(json.dumps({'anniversary_members':[{'name':m['name'],'dress_type':dress[m['id']].get('Type'),'item_types':sorted({r['Type'] for r in items if r['Para1']==dress[m['id']]['Id']})} for m in suit['members']]},ensure_ascii=False))
