from fetch_corpus import ROOT,get
import concurrent.futures,json,csv,re
tasks=[('wos','code/lua'),('kinshot','package/v1.12.11/deliverable/kinshot/texts'),('kinshot','package/v1.12.11/deliverable/kinshot/lang'),('kinshot','package/v1.12.11/deliverable/kinshot/config_json')]
def run(pair):
    game,path=pair;data=json.loads(get('/api/projects/'+game+'/entries',{'path':path}));(ROOT/game/(path.replace('/','_')+'_entries.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');items=data.get('items',[])
    names=[r['name'] for r in items]
    if len(names)>120:names=[n for n in names if re.search(r'album|puzzle|sticker|collect|lang|text|en\.|cn\.|zh\.',n,re.I)][:100]
    return {'game':game,'dir':path,'total':len(items),'names':names}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for r in pool.map(run,tasks):print(json.dumps(r,ensure_ascii=False),flush=True)
for name in ['souvenir_card_collection.csv','souvenir_card_main_series.csv','souvenir_card_sub_series.csv','souvenir_card_rarity.csv']:
    p=ROOT/'State_of_Survival/selected'/name
    with p.open(encoding='utf-8-sig') as f:
        reader=csv.DictReader(f);rows=list(reader);print(name,'rows',len(rows),'fields',reader.fieldnames);print(json.dumps(rows[:2],ensure_ascii=False)[:1600])
for p in [ROOT/'puzzles_and_survival/selected/festivalactivitycollect.jsonl',ROOT/'puzzles_and_survival/selected/treasuercollection.jsonl']:
    for line in p.open(encoding='utf-8'):
        r=json.loads(line)
        if p.stem=='festivalactivitycollect' or re.search(r'tips|recycle|exchange',r['key'],re.I):print(json.dumps({'key':r['key'],'cn':r.get('zh-cn'),'en':r.get('en')},ensure_ascii=False)[:1800])
for p in [ROOT/'age_of_origins/main_strings_hits.json']:
    print(p.name,p.read_text(encoding='utf-8')[:2000])
