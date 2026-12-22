"""Read the site's existing UI index files without individually paging every item."""
import json
from concurrent.futures import ThreadPoolExecutor,as_completed
from collect_eight_game_assets import CACHE,GAMES,get

def one(game):
    listing=get(game,'entries','ui_catalog/directory.json',path='art_assets/ui')
    entry=next((r for r in listing['items'] if r['name']=='index.json' and not r['dir']),None)
    if not entry:return {'game':game,'index':False,'names':[r['name'] for r in listing['items'][:6]]}
    data=get(game,'download','ui_catalog/index.json',url=entry['url'])
    items=data if isinstance(data,list) else data.get('items',[])
    return {'game':game,'shape':type(data).__name__,'keys':list(data)[:8] if isinstance(data,dict) else [],'rows':len(items),'sample':items[:1]}

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=6) as pool:
        for future in as_completed([pool.submit(one,g) for g in GAMES]):print(json.dumps(future.result(),ensure_ascii=False)[:2200],flush=True)
