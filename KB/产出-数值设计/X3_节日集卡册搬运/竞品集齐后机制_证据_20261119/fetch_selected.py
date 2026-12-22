from fetch_corpus import ROOT,get
import concurrent.futures,json
tasks=[('wos','locale_de_entries.json',None),('Top-Force','game_text_entries.json',['README.md','strings_all.csv']),('puzzles_and_survival','game_text_modules_entries.json',['festivalactivitycollect.jsonl','treasuercollection.jsonl','cellcollect.jsonl','minicellcollect.jsonl']),('State_of_Survival','package_tables_entries.json',None)]
def fetch(task):
    game,index,names=task;entries=json.loads((ROOT/game/index).read_text(encoding='utf-8'))['items']
    if game=='State_of_Survival':names=[r['name'] for r in entries if 'souvenir' in r['name']]
    if names is None:names=[r['name'] for r in entries if not r['dir']]
    out=ROOT/game/'selected';out.mkdir(exist_ok=True);saved=[]
    for name in names:
        row=next(r for r in entries if r['name']==name)
        if not (out/name).exists(): (out/name).write_bytes(get(row['url']))
        saved.append({'name':name,'bytes':(out/name).stat().st_size})
    return {'game':game,'files':saved}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for r in pool.map(fetch,tasks):print(json.dumps(r,ensure_ascii=False),flush=True)
for path in ['package/v1.12.11/deliverable','package/v1.12.11/decrypted']:
    data=json.loads(get('/api/projects/kinshot/entries',{'path':path}));(ROOT/'kinshot'/(path.replace('/','_')+'_entries.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'game':'kinshot','dir':path,'names':[r['name'] for r in data.get('items',[])]},ensure_ascii=False))
