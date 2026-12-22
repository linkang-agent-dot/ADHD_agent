"""Read small original Lua sources for world-march frame timing and binding."""
import argparse,json
from collect_eight_game_assets import get,CACHE
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['list','fetch','subdirs','line']);a=ap.parse_args()
base=CACHE/'puzzles_and_survival/march_motion'
if a.mode=='list':
    for name in ['worldmap','worldmapext']:
        result=get('puzzles_and_survival','entries','march_motion/'+name+'_entries.json',path='lua_src/luascript/scenes/'+name)
        print(json.dumps({'directory':name,'entries':[{'name':r['name'],'dir':r['dir']} for r in result['items']]},ensure_ascii=False))
    result=json.loads((base/'utils_1233.json').read_text())
    for name in ['displayspriterenderer.lua','loadspriterendererutil.lua']:
        row=next(r for r in result['items'] if r['name']==name)
        p=get('puzzles_and_survival','download','march_motion/lua/'+name,parse=False,url=row['url'])
        print(json.dumps({'source':str(p),'bytes':p.stat().st_size}))
elif a.mode=='fetch':
    for filename in ['worldmap_entries.json','worldmapext_entries.json']:
        data=json.loads((base/filename).read_text())
        for row in data['items']:
            name=row['name'].lower()
            if not row['dir'] and any(k in name for k in ['army','march','sprite','troop','anim']):
                p=get('puzzles_and_survival','download','march_motion/lua/'+filename.removesuffix('_entries.json')+'_'+row['name'],parse=False,url=row['url'])
                print(json.dumps({'source':str(p),'bytes':p.stat().st_size}))
elif a.mode=='line':
    data=json.loads((base/'line_entries.json').read_text())
    for row in data['items']:
        assert not row['dir'] and row['name'].endswith('.lua')
        p=get('puzzles_and_survival','download','march_motion/lua/'+row['name'],parse=False,url=row['url'])
        print(json.dumps({'source':str(p),'bytes':p.stat().st_size}))
else:
    for parent,children in [('worldmap',['builder','sub','config','data','utils']),('worldmapext',['item','config','data'])]:
        listing=json.loads((base/(parent+'_entries.json')).read_text())
        for child in children:
            row=next(r for r in listing['items'] if r['name']==child and r['dir'])
            relative='lua_src/luascript/scenes/'+parent+'/'+child
            tag=parent+'_'+child
            data=get('puzzles_and_survival','entries','march_motion/'+tag+'_entries.json',path=relative)
            selected=[r for r in data['items'] if any(k in r['name'].lower() for k in ['army','march','sprite','troop','anim'])]
            print(json.dumps({'directory':relative,'dirs':[r['name'] for r in data['items'] if r['dir']],'matches':[r['name'] for r in selected]},ensure_ascii=False))
            for row in selected:
                if row['dir']:continue
                p=get('puzzles_and_survival','download','march_motion/lua/'+tag+'_'+row['name'],parse=False,url=row['url'])
                print(json.dumps({'source':str(p),'bytes':p.stat().st_size}))
