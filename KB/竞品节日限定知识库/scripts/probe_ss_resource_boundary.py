"""Check whether missing DLC images are present in source bundles or only absent from UI export."""
import json
from concurrent.futures import ThreadPoolExecutor
from collect_eight_game_assets import get
def one(path):
    d=get('State_of_Survival','entries','missing_media_boundary/'+path.replace('/','_')+'.json',path=path)
    return {'path':path,'entries':len(d['items']),'sample_names':[r['name'] for r in d['items'][:12]],'files':[r['name'] for r in d['items'] if not r['dir']][:12]}
if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=4) as pool:
        for r in pool.map(one,['bundles','index','raw/bundles','site_data']):print(json.dumps(r,ensure_ascii=False),flush=True)
    listing=get('State_of_Survival','entries','missing_media_boundary/index.json',path='index')
    for name in ['bundles_meta.json','containers.json']:
        entry=next(r for r in listing['items'] if r['name']==name)
        data=get('State_of_Survival','download','missing_media_boundary/source_'+name,url=entry['url'])
        print(json.dumps({'file':name,'shape':type(data).__name__,'top_keys':list(data)[:6] if isinstance(data,dict) else [],'sample':str(data)[:1200]},ensure_ascii=False))
