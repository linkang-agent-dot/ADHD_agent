"""Inspect original conversion metadata and actual motion package files before assembling playback."""
import hashlib,json
from collect_eight_game_assets import get,CACHE,ROOT
game='dark_war_survival'
for file in (CACHE/game/'march_motion').glob('model_*_files.json'):
    if file.name.endswith('.receipt.json'):continue
    detail=json.loads(file.read_text(encoding='utf-8'))
    print(json.dumps({'model':detail['main'],'problems':detail.get('asset',{}).get('problems')},ensure_ascii=False))
    for entry in detail['files']:
        if entry['path'] not in ['conversion_report.json','Unity/unity_source.json','Unity/unity_verification.json']:continue
        digest=hashlib.sha256(entry['url'].encode()).hexdigest()[:16]
        data=get(game,'download','march_motion/source_parts/'+digest+'.json',url=entry['url'])
        print(json.dumps({'file':entry['path'],'data':data},ensure_ascii=False)[:4200])
index=json.loads((CACHE/game/'march_motion/animation/index.json').read_text(encoding='utf-8'))['items']
for name in ['D_Monster_PurpleBoss','D_Pet_hashiqi','D_Pet_crow']:
    a=next(x for x in index if x['name']==name);digest=hashlib.sha256(a['id'].encode()).hexdigest()[:16]
    detail=get(game,'files','march_motion/animation/'+digest+'_files.json',asset_type='animation',asset_id=a['id'])
    print(json.dumps({'animation_model':name,'asset':detail.get('asset'),'files':[r['path'] for r in detail['files']]},ensure_ascii=False)[:4800])
listing=get(game,'entries','march_motion/raw_index_entries.json',path='index')
print(json.dumps({'raw_index_entries':[r['name'] for r in listing['items']]},ensure_ascii=False))
