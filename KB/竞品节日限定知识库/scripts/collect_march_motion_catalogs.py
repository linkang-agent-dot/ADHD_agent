"""Inspect original animation/VFX catalogs for march model playback and dependencies."""
import json
from concurrent.futures import ThreadPoolExecutor,as_completed
from collect_eight_game_assets import get,CACHE,GAMES,ROOT

def one(game,typ):
    first=get(game,'assets',f'march_motion/{typ}/p1.json',asset_type=typ,page=1)
    if not first.get('assembled') or not first.get('total'):
        return {'game':game,'type':typ,'total':first.get('total',0),'assembled':first.get('assembled')}
    directory='art_assets/'+typ
    listing=get(game,'entries',f'march_motion/{typ}/directory.json',path=directory)
    index=next((r for r in listing['items'] if r['name']=='index.json' and not r['dir']),None)
    if index:
        data=get(game,'download',f'march_motion/{typ}/index.json',url=index['url'])
        items=data['items'] if isinstance(data,dict) else data
    else:items=first['items']
    return {'game':game,'type':typ,'total':first['total'],'listed':len(items),
            'sample':[{k:a.get(k) for k in ['name','dir','main','preview','thumb','description']} for a in items[:2]]}

def main():
    with ThreadPoolExecutor(max_workers=6) as pool:
        for f in as_completed([pool.submit(one,g,t) for g in GAMES for t in ['animation','vfx']]):
            print(json.dumps(f.result(),ensure_ascii=False)[:2200],flush=True)
    data=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
    selected=[{'key':r['key'],'game':r['game'],'name':r['name'],'refs':r['resource_keys'],
               'models':[{k:a.get(k) for k in ['id','name','preview','thumb','main_url']} for a in r.get('model_assets',[])]}
              for r in data['records'] if r['kind']=='行军外观' and r.get('model_assets')]
    (CACHE/'march_motion_models.json').write_text(json.dumps(selected,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'march_model_records':len(selected),'sample':selected[:4]},ensure_ascii=False)[:4000],flush=True)

if __name__=='__main__':main()
