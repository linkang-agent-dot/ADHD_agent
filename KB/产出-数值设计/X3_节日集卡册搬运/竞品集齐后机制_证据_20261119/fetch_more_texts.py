from fetch_corpus import ROOT,get
import concurrent.futures,json
targets=[('wos','locale/de'),('wos','norm'),('wos','package_tables/curated'),('kinshot','package/v1.12.11')]
def listing(pair):
    game,path=pair;d=json.loads(get('/api/projects/'+game+'/entries',{'path':path}))
    (ROOT/game/(path.replace('/','_')+'_entries.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
    return {'game':game,'dir':path,'total':len(d.get('items',[])),'names':[r['name'] for r in d.get('items',[])][:130]}
def fetch(pair):
    game,name=pair;d=json.loads((ROOT/game/'game_text_entries.json').read_text(encoding='utf-8'))
    r=next(r for r in d['items'] if r['name']==name);raw=get(r['url']);(ROOT/game/name).write_bytes(raw)
    return {'file':game+'/'+name,'bytes':len(raw)}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for r in pool.map(listing,targets):print(json.dumps(r,ensure_ascii=False),flush=True)
    for r in pool.map(fetch,[('last_war','all_languages.csv'),('last_war','long_texts_zh_en.csv'),('age_of_origins','main_strings.csv'),('age_of_origins','uncharted_strings.csv')]):print(json.dumps(r,ensure_ascii=False),flush=True)
