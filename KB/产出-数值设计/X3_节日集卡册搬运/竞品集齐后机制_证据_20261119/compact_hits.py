import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
for p in [ROOT/'last_war/all_languages_hits.json',ROOT/'age_of_origins/main_strings_hits.json',ROOT/'age_of_origins/uncharted_strings_hits.json']:
    rows=json.loads(p.read_text(encoding='utf-8'));print(p.parent.name,p.name,len(rows),'fields',list(rows[0]) if rows else [])
    for r in rows:
        picked={k:v for k,v in r.items() if k.lower() in ['line','key','id','en','zh_cn','cn','zh','zh_tw','english','chinese','text_key','text_en','text_zh','value','text']}
        s=' '.join(str(v) for v in picked.values())
        if len(picked)<=1:picked=dict(list(r.items())[:5]);s=str(picked)
        if re.search(r'卡册|卡牌|集卡|收藏册|collect.*card|card.*collect|重置|reset|album|图鉴',s,re.I):print(json.dumps(picked,ensure_ascii=False)[:2200])
ss=json.loads((ROOT/'State_of_Survival/card_collection_hits.json').read_text(encoding='utf-8'))
for r in ss:
    if re.search(r'souvenir.*(rule|reset|reward|round|limit)|rules_souvenir|卡牌.{0,15}(重置|集齐)|集齐.{0,20}卡牌',r['key']+' '+r.get('zh_CN',''),re.I):print(json.dumps(r,ensure_ascii=False)[:2300])
