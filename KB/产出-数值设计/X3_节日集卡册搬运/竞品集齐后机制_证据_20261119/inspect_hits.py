import csv,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
csv.field_size_limit(10000000)
for game,name in [('last_war','long_texts_zh_en.csv'),('last_war','all_languages.csv'),('age_of_origins','main_strings.csv'),('age_of_origins','uncharted_strings.csv')]:
    p=ROOT/game/name;rows=csv.DictReader(p.open(encoding='utf-8-sig',newline='')); print(game,name,'HEADERS',rows.fieldnames)
    hits=[]
    for i,r in enumerate(rows,2):
        s=' '.join(str(v) for v in r.values())
        if re.search(r'album|sticker.{0,20}(collect|set)|卡册|集卡|收藏册|集齐|集满',s,re.I):hits.append({'line':i,**r})
    (ROOT/game/(p.stem+'_hits.json')).write_text(json.dumps(hits,ensure_ascii=False,indent=2),encoding='utf-8')
    print('hits',len(hits))
    for r in hits[:45]:print(json.dumps({k:v for k,v in r.items() if k.lower() in ['key','id','en','zh','zh_cn','cn','english','chinese','line','text_key','text_en','text_zh']},ensure_ascii=False)[:1800])
ss=[]
for i,line in enumerate((ROOT/'State_of_Survival/corpus_en_zh.jsonl').open(encoding='utf-8'),1):
    r=json.loads(line);s=' '.join(str(v) for v in r.values())
    if re.search(r'集齐|集卡|卡册|souvenir_card|card.{0,12}collect',s,re.I):ss.append({'line':i,**r})
(ROOT/'State_of_Survival/card_collection_hits.json').write_text(json.dumps(ss,ensure_ascii=False,indent=2),encoding='utf-8')
print('SS newhits',len(ss))
for r in ss[:65]:print(json.dumps(r,ensure_ascii=False)[:1700])
