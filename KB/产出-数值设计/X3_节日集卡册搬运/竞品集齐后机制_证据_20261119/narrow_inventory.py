from fetch_corpus import ROOT,get
import concurrent.futures,json
targets=[('wos','norm/tables'),('wos','ripped'),('wos','kb'),('wos','code'),('kinshot','package/v1.12.11/deliverable/kinshot')]
def run(pair):
    game,path=pair;data=json.loads(get('/api/projects/'+game+'/entries',{'path':path}));(ROOT/game/(path.replace('/','_')+'_entries.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    return {'game':game,'dir':path,'total':len(data.get('items',[])),'names':[r['name'] for r in data.get('items',[])][:160]}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for r in pool.map(run,targets):print(json.dumps(r,ensure_ascii=False),flush=True)
data=json.loads((ROOT/'puzzles_and_survival/game_text_modules_entries.json').read_text(encoding='utf-8'));print('PnS modules',','.join(r['name'] for r in data['items']))
print('TopForce identity', (ROOT/'Top-Force/selected/README.md').read_text(encoding='utf-8'))
