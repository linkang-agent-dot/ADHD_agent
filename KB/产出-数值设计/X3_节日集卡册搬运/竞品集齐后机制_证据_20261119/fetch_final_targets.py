from fetch_corpus import ROOT,get
import concurrent.futures,json
tasks=[('kinshot','package_v1.12.11_deliverable_kinshot_lang_entries.json',['game_languages_ext_local_en.json','game_languages_ext_local_zh_cn.json','game_languages_local_en.json','game_languages_local_zh_cn.json']),('State_of_Survival','lua_src_entries.json',None)]
def run(task):
    game,index,names=task;items=json.loads((ROOT/game/index).read_text(encoding='utf-8'))['items']
    if names is None:names=[r['name'] for r in items if r['name'] in ['souvenircardmodule.lua','souvenircardcollectionuimediator.lua','souvenircardcollectionitem.lua','souvenircardcollectionrewarditem.lua']]
    out=ROOT/game/'selected';out.mkdir(exist_ok=True)
    for name in names:
        r=next(r for r in items if r['name']==name);raw=get(r['url']);(out/name).write_bytes(raw)
    return {'game':game,'files':names}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    for r in pool.map(run,tasks):print(json.dumps(r,ensure_ascii=False),flush=True)
ss=json.loads((ROOT/'State_of_Survival/lua_src_entries.json').read_text(encoding='utf-8'))['items'];print('SS narrow Lua names',[r['name'] for r in ss if 'souvenircard' in r['name'] and any(k in r['name'] for k in ['collection','module','reward','rarity'])])
