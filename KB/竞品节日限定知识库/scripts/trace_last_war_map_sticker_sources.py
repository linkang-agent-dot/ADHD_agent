"""Trace named map-emote decoration references into original sticker tables; no icon animation inference."""
import csv,hashlib,json
from datetime import datetime
from pathlib import Path
from collect_eight_game_assets import get,CACHE,ROOT
game='last_war';folder='core_map_sticker_20261119/'
listing=get(game,'entries',folder+'tables_raw.json',path='package_tables/raw')
chosen=[r for r in listing['items'] if not r['dir'] and r['name'] in ['sticker.csv','auto_sticker.csv']]
tables={};sources=[]
for item in chosen:
    p=get(game,'download',folder+item['name'],parse=False,url=item['url'],max_bytes=4*2**20)
    with p.open(encoding='utf-8-sig',newline='') as f:tables[p.stem]=list(csv.DictReader(f))
    sources.append({'path':str(p),'url':item['url'],'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
decoration=CACHE/game/'tables/lw_decoration.csv'
with decoration.open(encoding='utf-8-sig',newline='') as f:emotes=[r for r in csv.DictReader(f) if r['type']=='9']
chains=[]
for r in emotes:
    exact=[s for s in tables.get('sticker',[]) if s.get('id')==r['custom_variable']]
    chains.append({'decoration_id':r['id'],'decoration_name_key':r['name'],'type':r['type'],'custom_variable':r['custom_variable'],'icon':r['icon'],'sticker_exact_id_candidates':exact,'limits':'Numeric equality is a candidate until client LWSticker manager confirms custom_variable lookup semantics; no world model copied or motion accepted.'})
lua=get(game,'entries',folder+'lua_root.json',path='lua_src')
data={'at':datetime.now().astimezone().isoformat(),'version':'1.0.368 /1905 /table_40092','sources':sources,'decoration_source':str(decoration),'decoration_sha256':hashlib.sha256(decoration.read_bytes()).hexdigest(),'chains':chains,'table_columns':{k:list(v[0]) if v else [] for k,v in tables.items()},'lua_root':lua,'status':'exact_source_candidates_pending_client_semantics','bounds':'Small tables/directories only, no media downloads, no device/Unity/project changes; chat emoji table not counted as march emote.'}
p=ROOT/'美术资产/LastWar_行军表情_贴纸原链续查_20261119.json';p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'tables':data['table_columns'],'chains':chains,'lua_root_names':[x['name'] for x in lua['items']],'out':str(p)},ensure_ascii=False)[:6500])
