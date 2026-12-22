"""Bounded inspection of other appearance enums and exact UI catalogs."""
import csv,json
from collections import Counter
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
from collect_eight_game_assets import get,CACHE,GAMES
BASE=Path(r'D:\gamelab_cache')
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def main():
    for game in GAMES:
        p=CACHE/game/'root.json';d=json.loads(p.read_text(encoding='utf-8'))
        print(json.dumps({'game':game,'root':[r['name'] for r in d['items']]},ensure_ascii=False))
    for game,table,field in [('last_war','lw_decoration','type'),('lastz','decoration','type'),('dark_war_survival','decoration','type'),('last_asylum','mapskininfo','type'),('Top-Force','OtherSkinConf','Type'),('State_of_Survival','itemlist','Type'),('puzzles_and_survival','item','itemType')]:
        candidates=[CACHE/game/'tables'/(table+'.csv'),BASE/game/'probe_20261116/tables'/(table+'.csv')]
        p=next((p for p in candidates if p.is_file()),None)
        if not p:print(json.dumps({'game':game,'table':table,'missing':True}));continue
        rs=rows(p);groups={}
        for r in rs:groups.setdefault(r.get(field,''),r)
        print(json.dumps({'game':game,'table':table,'rows':len(rs),'counts':Counter(r.get(field,'') for r in rs),'samples':[{k:v for k,v in r.items() if k in ['id','Id','ID','InternalId','name','Name','Name_zh','Name__CN','Type','type','itemType','itemChildType','icon','Image','Icon','Para1','model','image','SkinImage','UnlockImage']} for r in groups.values()]},ensure_ascii=False)[:7000])
    def fetch(game):
        d=get(game,'assets','ui_catalog/p1.json',asset_type='ui',page=1)
        return {'game':game,'ui_total':d['total'],'groups':d.get('groups'),'samples':[{k:a.get(k) for k in ['name','main_url','thumb']} for a in d['items'][:2]]}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for future in as_completed([pool.submit(fetch,g) for g in GAMES]):print(json.dumps(future.result(),ensure_ascii=False)[:3000],flush=True)

if __name__=='__main__':main()
