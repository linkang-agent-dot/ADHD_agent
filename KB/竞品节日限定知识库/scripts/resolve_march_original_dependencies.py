"""Retrieve raw bundle indices and linked original march/animation metadata."""
import hashlib,json
from concurrent.futures import ThreadPoolExecutor
from collect_eight_game_assets import get,CACHE,ROOT
GAME='dark_war_survival'

def main():
    listing=get(GAME,'entries','march_motion/raw_index_entries.json',path='index')
    for name in ['cab_to_bundle.json','bundles_meta.json','containers.json']:
        entry=next(r for r in listing['items'] if r['name']==name)
        data=get(GAME,'download','march_motion/original_index/'+name,url=entry['url'])
        print(json.dumps({'index':name,'shape':type(data).__name__,'entries':len(data)},ensure_ascii=False),flush=True)
    data=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
    rs=[r for r in data['records'] if r.get('project')==GAME and r['kind']=='行军外观' and r.get('model_assets')]
    def one(r):
        name=r['resource_keys'].get('model_world','')
        a=next((a for a in r['model_assets'] if a['name'].lower()==name.lower()),r['model_assets'][0])
        digest=hashlib.sha256(a['id'].encode()).hexdigest()[:16]
        detail=get(GAME,'files','march_motion/model_'+digest+'_files.json',asset_type='3d_model',asset_id=a['id'])
        entry=next(f for f in detail['files'] if f['path']=='conversion_report.json')
        report=get(GAME,'download','march_motion/reports/'+digest+'.json',url=entry['url'])
        return {'key':r['key'],'name':r['name'],'model':a['name'],'asset':a,'files':detail,
                'report':{k:report.get(k) for k in ['source','meshes','vertices','rigs','bones','notes','omitted_renderers']}}
    with ThreadPoolExecutor(max_workers=6) as pool:results=list(pool.map(one,rs))
    (CACHE/'march_original_models.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'marches':[{'name':r['name'],'model':r['model'],'rigs':r['report']['rigs'],'bones':r['report']['bones'],'notes':r['report']['notes'][:2]} for r in results]},ensure_ascii=False)[:7500])
    scripts=get(GAME,'entries','march_motion/original_scripts.json',path='_scripts')
    print(json.dumps({'source_scripts':[r['name'] for r in scripts['items']]},ensure_ascii=False)[:2200])

if __name__=='__main__':main()
