import json,csv
from collect_eight_game_assets import CACHE,get
listing=get('last_asylum','entries','city_presentation/package_tables_entries.json',path='package_tables')
for name in ['modelconfiglv1.csv','modelconfiglv2.csv']:
 f=next((x for x in listing['items'] if x['name']==name),None)
 if f:
  p=get('last_asylum','download','tables/'+name,parse=False,url=f['url']);rows=list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')))
  print(name,'rows',len(rows))
  for r in rows:
   if r['id'] in ['202','205','213','217']:print(r)
