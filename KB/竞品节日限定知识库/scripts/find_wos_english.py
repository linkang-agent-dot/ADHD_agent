"""Locate an observed English localization table for exact public-gallery name matching."""
import json,re
from pathlib import Path
from collect_eight_game_assets import get,CACHE
BASE=Path(r'D:\gamelab_cache\art_inventory_20261117')
for name in ['wos_tables_current.json','wos_ripped_entries.json','wos_reference_current.json']:
    p=BASE/name
    if not p.is_file():continue
    data=json.loads(p.read_text(encoding='utf-8'))
    print(json.dumps({'file':name,'path':data.get('path'),'language_names':[r['name'] for r in data.get('items',[]) if re.search('lang|locale|en',r['name'],re.I)][:20]},ensure_ascii=False))
listing=get('wos','entries','public_locale_directory.json',path='locale')
print(json.dumps({'locale_names':[r['name'] for r in listing['items'][:20]]},ensure_ascii=False))
listing=get('wos','entries','public_package_tables.json',path='package_tables')
langs=[r for r in listing['items'] if re.search(r'lang.*en|english|en_us|en-us',r['name'],re.I) and not r['dir']]
print(json.dumps({'english_tables':[r['name'] for r in langs]},ensure_ascii=False))
for row in langs[:1]:
    path=get('wos','download','public_lang/'+row['name'],parse=False,url=row['url']);print('downloaded='+str(path))
