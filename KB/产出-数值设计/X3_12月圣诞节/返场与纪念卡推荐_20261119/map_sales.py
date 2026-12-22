import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'evidence'
C=json.loads((ROOT/'configs.json').read_text(encoding='utf-8'))
t=C['tables']
ids=['103001','101702','103402','104302','102201','105102','105202']
out=[]
for sid in ids:
    skin=next(r for r in t['Hero__HeroSkin'] if r['ID']==sid)
    groups={r['RewardID'] for r in t['Reward__Reward'] if r['ItemID']==skin.get('ObtainItemID')}
    packs=[r for r in t['Pack__Pack'] if r['Content'] in groups]
    out.append({'skin':{k:skin.get(k) for k in ('ID','Name','Group','CollectTxt','ObtainItemID')},'reward_groups':sorted(groups),'packs':[{k:r.get(k) for k in ('ID','Name','Price','Content','IsOn','BuyCount','IOSKey','Key','PackType')} for r in packs]})
(ROOT/'candidate_sales_map.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False,indent=2))
print('CHAIN HEADERS',list(t['Pack__ChainPack'][0]))
print('RAG',str(json.loads((ROOT/'rag.json').read_text(encoding='utf-8-sig')))[:1800])
