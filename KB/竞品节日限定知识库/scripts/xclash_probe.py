"""Resolve actual Spring content inside legacy Halloween-named tables."""
import csv
import json
from pathlib import Path
BASE=Path('D:/gamelab_cache/X_Clash/probe_20261116')
def rows(name):
    with (BASE/'tables'/f'{name}.csv').open(encoding='utf-8-sig',newline='') as h:
        return list(csv.DictReader(h))
def table(name,key='ID'):
    return {r[key]:r for r in rows(name)}
def language():
    return json.loads((BASE/'lang/zh.json').read_text(encoding='utf-8'))
def show(label,value,limit=1400):
    print(label,json.dumps(value,ensure_ascii=False)[:limit])
if __name__=='__main__':
    l=language()
    for row in rows('festivalActivity'):
        labels={k:l.get(row[k]) for k in ['remark','summary']}
        if any(t in str(labels) for t in ['福娃','装扮','新春','万圣']):
            show('activity',{k:row[k] for k in ['cfgID','rules','summary','type','module','actItemID','ActivityItem','ctnID1','ctnID2']}|{'text':labels})
    for key in ['43707','43732']:
        row=table('Item').get(key,{})
        show('item'+key,row)
        show('item_text',{k:l.get(row.get(k)) for k in ['nameKey','informationKey','source']})
    rewards=table('Reward','iRewardID')
    for key in ['491350','491355','491357','491362','491363']:
        show('reward'+key,rewards.get(key))
    for key in ['423055','423085','423086','423090','423553','423552']:
        show(key,l.get(key))
