"""Compare movement/world-prefab keys with complete animation and VFX catalogs."""
import json,re,hashlib
from collections import Counter
from collect_eight_game_assets import CACHE,ROOT,get
def stem(v):return str(v).replace('\\','/').rsplit('/',1)[-1].rsplit('.',1)[0].lower()
data=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
matches=[]
for game in ['dark_war_survival','lastz','puzzles_and_survival','last_asylum']:
    rs=[r for r in data['records'] if r.get('project')==game and r['kind'] in ['行军外观','行军拖尾','无人机外观']]
    for typ in ['animation','vfx']:
        file=CACHE/game/f'march_motion/{typ}/index.json'
        if not file.is_file():continue
        items=json.loads(file.read_text(encoding='utf-8'))['items']
        lookup={stem(a['name']):a for a in items}
        for r in rs:
            for key in r['resource_keys'].values():
                asset=lookup.get(stem(key))
                if asset:matches.append({'game':game,'type':typ,'key':r['key'],'name':r['name'],'kind':r['kind'],'resource_key':key,'asset':asset})
        if typ=='animation':
            three=[a for a in items if a.get('main','').lower().endswith('.fbx')]
            print(json.dumps({'game':game,'3d_animation_assets':len(three),'sample_names':[a['name'] for a in three[:35]]},ensure_ascii=False))
print(json.dumps({'exact_bound_motion_assets':len(matches),'matches':[{'game':m['game'],'type':m['type'],'name':m['name'],'resource':m['resource_key'],'asset':m['asset']['name']} for m in matches]},ensure_ascii=False)[:6500])
(CACHE/'march_motion_exact_matches.json').write_text(json.dumps(matches,ensure_ascii=False,indent=2),encoding='utf-8')
selected=[r for r in data['records'] if r.get('project')=='dark_war_survival' and r['key'] in ['dark_war_survival-skin-40001','dark_war_survival-skin-40003','dark_war_survival-skin-40007']]
for r in selected:
    model=next((a for a in r['model_assets'] if stem(a['name'])==stem(r['resource_keys'].get('model_world'))),r['model_assets'][0])
    digest=hashlib.sha256(model['id'].encode()).hexdigest()[:16]
    detail=get(r['project'],'files',f'march_motion/model_{digest}_files.json',asset_type='3d_model',asset_id=model['id'])
    print(json.dumps({'name':r['name'],'model':model['name'],'asset':detail.get('asset'),'files':[f['path'] for f in detail.get('files',[])]},ensure_ascii=False)[:3500])
