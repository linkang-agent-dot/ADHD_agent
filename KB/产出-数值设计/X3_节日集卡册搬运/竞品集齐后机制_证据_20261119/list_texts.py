from fetch_corpus import ROOT,get
import concurrent.futures,json
targets=[('wos','locale'),('wos','package_tables'),('kinshot','index'),('kinshot','package'),('puzzles_and_survival','game_text/modules'),('State_of_Survival','package_tables'),('State_of_Survival','lua_src')]
def run(pair):
    game,path=pair;data=json.loads(get('/api/projects/'+game+'/entries',{'path':path}))
    (ROOT/game/(path.replace('/','_')+'_entries.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    items=data.get('items',[])
    names=[r['name'] for r in items]
    match=[r for r in names if any(k in r.lower() for k in ['album','sticker','collection','collect','card','puzzle','text','lang','local','all'])]
    return {'game':game,'dir':path,'total':len(names),'matches':match[:130],'first':names[:12]}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for r in pool.map(run,targets):print(json.dumps(r,ensure_ascii=False),flush=True)
