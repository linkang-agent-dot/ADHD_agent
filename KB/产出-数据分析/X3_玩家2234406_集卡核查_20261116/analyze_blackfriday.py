import json,sys,csv,collections,datetime,re
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
P=Path(__file__).resolve().parent
cfg=json.loads((P/'config.json').read_text(encoding='utf-8'))['tables']
cards={r['Id']:r for r in cfg['CardGallary__CardGallary']}
items={r['ID']:r for r in cfg['Item__Item']}
groups={r['Id']:r for r in cfg['CardGallaryGroup__CardGallaryGroup']}
new={k for k,r in cards.items() if int(k)>=11232601}
rows=[]
for file in sorted(P.glob('bi_*.jsonl')):
    for line in file.read_text(encoding='utf-8').splitlines():
        raw=json.loads(line); f=raw['line'].split('|')
        if len(f)<21 or f[4]!='2234406' or f[2]!='2430':raise ValueError('Unexpected BI row')
        ts=datetime.datetime.fromisoformat(f[1])+datetime.timedelta(hours=8)
        rows.append(dict(time=ts.isoformat(' '),event=f[3],asset=f[16],ct=f[18],qty=int(f[19]),balance=int(f[20]),reason=f[11],sub=f[12]))
rows.sort(key=lambda r:r['time'])
byevent=collections.defaultdict(list)
for r in rows:byevent[r['event']].append(r)
opens=[]
for event,rs in byevent.items():
    consumed=[r for r in rs if r['ct']=='2' and r['asset'].startswith('Item_2300') and int(r['asset'][5:]) not in [230007,230015]]
    for use in consumed:
        out=[r for r in rs if r['ct']=='1' and r['asset'].startswith('Card_')]
        opens.append(dict(time=use['time'],event=event,item=use['asset'][5:],name=items.get(use['asset'][5:],{}).get('Name',''),used=use['qty'],reason=use['reason'],cards=sum(r['qty'] for r in out),unique=len(out),stars=dict(collections.Counter({s:sum(r['qty'] for r in out if cards[r['asset'][5:]]['Star']==s) for s in ['3','4','5','6']})),new_book=sum(r['qty'] for r in out if r['asset'][5:] in new),card_ids=[dict(id=r['asset'][5:],qty=r['qty']) for r in out]))
first={}
for r in rows:
    if r['asset'].startswith('Card_') and r['ct']=='1' and r['asset'][5:] in new:first.setdefault(r['asset'][5:],r)
complete=max((r['time'] for r in first.values()),default=None) if len(first)==len(new) else None
print('NEW',len(new),collections.Counter(cards[k]['Star'] for k in new),'FIRST',min((r['time'] for r in first.values()),default=None),'DISTINCT',len(first),'COMPLETE',complete)
for o in sorted(opens,key=lambda r:r['time']):print('OPEN',{k:v for k,v in o.items() if k!='card_ids'})
print('OTHER_NEW_CARD_REASONS',collections.Counter(r['reason'] for r in rows if r['ct']=='1' and r['asset'].startswith('Card_') and r['asset'][5:] in new))
print('NEW_ITEMS_ADDS')
for r in rows:
    if r['ct']=='1' and r['asset'].startswith('Item_2300') and int(r['asset'][5:])>=230012:print(r)
print('LAST_NEW_CARDS',[(r['time'],r['asset'],r['reason']) for r in sorted(first.values(),key=lambda r:r['time'])[-8:]])
gt=dict(rows=rows,opens=sorted(opens,key=lambda r:r['time']),first_new=first,completion_time=complete,black_card_count=len(new))
(P/'blackfriday_ground_truth.json').write_text(json.dumps(gt,ensure_ascii=False,indent=2),encoding='utf-8')
with (P/'逐次开启对账.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f);writer.writerow(['北京时间','道具ID','道具名','消耗数量','reason','产卡总数','黑五产卡','3星','4星','5星','6星','事件ID','卡片及数量'])
    for o in gt['opens']:writer.writerow([o['time'],o['item'],o['name'],o['used'],o['reason'],o['cards'],o['new_book'],*[o['stars'][s] for s in ['3','4','5','6']],o['event'],json.dumps(o['card_ids'],ensure_ascii=False)])
