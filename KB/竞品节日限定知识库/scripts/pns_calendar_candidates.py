"""Find directly configured permanent-item calendar candidates; not a live offer list."""
import json
from decimal import Decimal
from pathlib import Path
from pns_probe import ROOT, rows

boxes={r['id']:r for r in rows('christmasbox')}
acts={r['id']:r for r in rows('christmasboxact')}
items={r['id']:r for r in rows('item')}
gifts={r['id']:r for r in rows('giftnormalbase')}
grades={r['id']:r for r in rows('platformgrade')}
result=[]
for row in rows('christmasboxreward'):
    box=boxes[row['boxId']]
    for reward in json.loads(row['rewardStr'] or '[]'):
        if reward.get('type')!=9:continue
        item=items.get(str(reward.get('id')), {})
        if '永久' not in item.get('name',''):continue
        gift=gifts.get(box['giftId']); grade=grades.get(gift['gradeId']) if gift else None
        result.append({'box':box,'activity':acts[box['actId']],'reward_row':row,'reward':reward,
            'item':item,'gift':gift,'grade':grade,
            'USD_fallback_price':str(Decimal(grade['money'])/100) if grade and grade['currency']=='USD' else None})
path=ROOT/'calendar_permanent_candidates.json'
path.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'candidates':len(result),'output':str(path),
    'sample':[{'box':r['box']['id'],'name':r['box']['name'],'act':r['activity']['id'],
        'day':r['reward_row']['day'],'item':r['item']['id'],'item_name':r['item']['name'],
        'description':r['item'].get('description','')[:130],'gift':r['box']['giftId'],
        'USD_fallback_price':r['USD_fallback_price']} for r in result[:24]]},ensure_ascii=False))
