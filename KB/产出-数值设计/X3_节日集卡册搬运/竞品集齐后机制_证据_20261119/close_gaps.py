from fetch_corpus import ROOT,get
import concurrent.futures,csv,json,re
tasks=[('age_of_origins','game_text_entries.json',['text_strings.csv','baby_strings.csv']),('wos','root_entries.json',[])]
def fetch(task):
    game,index,names=task;rows=json.loads((ROOT/game/index).read_text(encoding='utf-8'))['items'];saved=[]
    for name in names:
        row=next(r for r in rows if r['name']==name);raw=get(row['url']);(ROOT/game/name).write_bytes(raw);saved.append({'name':name,'bytes':len(raw)})
    return {'game':game,'files':saved}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    for r in pool.map(fetch,tasks):print(json.dumps(r,ensure_ascii=False))
projects=json.loads(get('/api/projects'));(ROOT/'projects_index.json').write_text(json.dumps({'games':[{'dir':r['dir'],'name':r['name']} for r in projects.get('items',[])]},ensure_ascii=False,indent=2),encoding='utf-8')
for name in ['text_strings.csv','baby_strings.csv']:
    p=ROOT/'age_of_origins'/name;rows=csv.DictReader(p.open(encoding='utf-8-sig',newline=''));print(name,'fields',rows.fieldnames);hits=[]
    for n,r in enumerate(rows,2):
        s=' '.join(str(v) for v in r.values())
        if re.search(r'album|sticker|collection|集齐|卡册|集卡|collect.{0,20}reset',s,re.I):hits.append({'line':n,**r})
    (p.parent/(p.stem+'_hits.json')).write_text(json.dumps(hits,ensure_ascii=False,indent=2),encoding='utf-8');print('hits',len(hits))
    for r in hits[:8]:print(json.dumps(r,ensure_ascii=False)[:700])
