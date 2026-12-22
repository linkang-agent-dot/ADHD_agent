"""Inspect appearance tables without dumping unrelated items."""
import csv,json,re
from collections import Counter
from pathlib import Path
from collect_eight_game_assets import CACHE,ROOT,get
BASE=Path(r'D:\gamelab_cache')
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def summary(name,rs,keys):print(json.dumps({'table':name,'rows':len(rs),'samples':[{k:r.get(k) for k in keys} for r in rs[:4]]},ensure_ascii=False)[:2200])
def main():
    w=BASE/'art_inventory_20261117/wos_134_tables'
    for table in ['skin_type','skin_config','skin_resources']:
        rs=rows(w/(table+'.csv'));summary('WOS/'+table,rs,list(rs[0])[:10])
    for game,table in [('Top-Force','SkinConf'),('last_asylum','mapskininfo')]:
        rs=rows(BASE/game/'probe_20261116/tables'/(table+'.csv'))
        summary(game+'/'+table,rs,[k for k in rs[0] if re.search('name|type|model|pic|icon|id',k,re.I)])
    for game in ['Top-Force','puzzles_and_survival','State_of_Survival']:
        p=BASE/game/'probe_20261116/tables/meta.json'
        if not p.is_file():continue
        d=json.loads(p.read_text(encoding='utf-8'))
        tables=d.get('tables',{})
        print(json.dumps({'game':game,'appearance_tables':[k for k in tables if re.search('skin|surface|portrait|frame|title|bubble|shield|nameplate|dress|other|chat',k,re.I)]},ensure_ascii=False)[:2200])
    from pns_probe import rows as pns
    rs=pns('item');selected=[r for r in rs if any(t in (r.get('name','')+r.get('description','')) for t in ['头像框','铭牌','聊天气泡','拖尾','称号'])]
    types=Counter(r['itemType'] for r in selected)
    examples={}
    for r in selected:examples.setdefault(r['itemType'],{k:r.get(k) for k in ['id','name','itemType','itemChildType','icon','value','description']})
    print(json.dumps({'PNS_item_types':types,'examples':examples},ensure_ascii=False)[:5000])
    lang={r['key']:r['text'] for r in rows(w/'lang_zh_cn.csv')}
    print(json.dumps({'WOS_types':[{**r,'name':lang.get(r['name'])} for r in rows(w/'skin_type.csv')]},ensure_ascii=False))
    its=rows(BASE/'State_of_Survival/probe_20261116/tables/itemlist.csv')
    for typ in ['lord_title','title_outlook','shield_outlook','guard_outlook','defender_outlook','teleport_outlook','chat_bubbles']:
        print(json.dumps({'SS_type':typ,'sample':[{k:r[k] for k in ['InternalId','Id','Name_zh','Description_zh','Para1','ImageCentral']} for r in its if r['Type']==typ][:2]},ensure_ascii=False)[:1500])
    data=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
    for game in ['wos','last_war','State_of_Survival']:
        index=json.loads((CACHE/game/'ui_catalog/index.json').read_text(encoding='utf-8'))['items']
        lookup={a['name'].lower():a for a in index}
        records=[r for r in data['records'] if r.get('project')==game]
        matches=[(r,a) for r in records for key in r['image_keys'] if (a:=lookup.get(str(key).rsplit('/',1)[-1].rsplit('.',1)[0].lower()))]
        print(json.dumps({'game':game,'exact_UI_records':len({r['key'] for r,a in matches}),'samples':[(r['name'],a['name']) for r,a in matches[:4]]},ensure_ascii=False))
    game='Top-Force';d=get(game,'entries','other_appearance_package_tables.json',path='package_tables')
    print(json.dumps({'topforce_package_entries':[r['name'] for r in d['items'][:18]]},ensure_ascii=False))

if __name__=='__main__':main()
