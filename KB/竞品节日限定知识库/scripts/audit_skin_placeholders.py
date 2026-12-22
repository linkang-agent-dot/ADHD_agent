"""Identify generic VIP18 placeholders and inspect explicit collection memberships."""
import csv,json
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
data=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
bad=[r for r in data['records'] if any(a['name']=='A_build_chenbaopifu_vip18_model' for a in r.get('model_assets',[]))]
print(json.dumps({'generic_placeholder_matches':len(bad),'examples':[{'key':r['key'],'name':r['name'],'actual':r['resource_keys'].get('model_world_advanced')} for r in bad[:3]]},ensure_ascii=False))
for name in ['storehouse_collection_main','activity_festival_navigation_decoration_suit']:
    path=Path(r'D:\gamelab_cache\State_of_Survival\probe_20261116\tables')/(name+'.csv')
    with path.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    print(json.dumps({'table':name,'rows':len(rows),'keys':list(rows[0]),'target':next((r for r in rows if r['InternalId'] in ['175200213','281000046']),rows[0])},ensure_ascii=False)[:2500])
for p in (CACHE/'effects').glob('*_files.json'):
    obj=json.loads(p.read_text(encoding='utf-8'))
    print(json.dumps({'file':p.name,'main':obj.get('main'),'asset':obj.get('asset'),
                      'files':[{k:v for k,v in r.items() if k in ['path','url']} for r in obj.get('files',[])]},ensure_ascii=False)[:6000])
