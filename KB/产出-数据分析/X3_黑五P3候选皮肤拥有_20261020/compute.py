import json, statistics, collections, datetime
L=lambda n: json.load(open(f'raw/{n}.json',encoding='utf-8'))['data']
TEST='2105947'
prof={str(r['uid']):r for r in L('03_owner_profile')}
NAME={'Item_5304002':'十字猎人·爱莉希雅','Item_5304003':'执教之礼·爱莉希雅','Item_5302802':'暗夜教母·维奥莱特','Item_5302801':'审判之光·维奥莱特','Item_530311':'白衣梦魇·海瑟','Item_5303201':'炎术士·斯隆','Item_5303503':'马术骑师·阿什顿'}
def tier(x): return '超R' if x>=1000 else '大R' if x>=200 else '中R' if x>=50 else '小R' if x>0 else '非R'
out={}
for a,n in NAME.items():
    rs=[r for r in L('01a_skin_get') if r['asset_id']==a and str(r['user_id'])!=TEST]
    t=collections.Counter(); life=[]; act=0; ltv=[]; ch=collections.Counter(r['reason'] for r in rs)
    for r in rs:
        p=prof[str(r['user_id'])]; x=float(p['ltv'] or 0); t[tier(x)]+=1; ltv.append(x)
        if p['t_reg']: life.append((datetime.date.fromisoformat(str(r['t_get'])[:10])-datetime.date.fromisoformat(str(p['t_reg'])[:10])).days)
        if p['last_login']: act+=1
    out[n]={'拥有':len(rs),'R级':{k:t[k] for k in ['超R','大R','中R','小R','非R']},'注册到获得天数中位':statistics.median(life) if life else None,'有注册记录':len(life),
            '近7天活跃':act,'累计付费中位$':round(statistics.median(ltv),0),'渠道':dict(ch)}
out['_英雄本体']={r['base']:{'全服曾拥有':r['owners_all'],'WAU内拥有':r['owners_in_wau'],'WAU':r['wau']} for r in L('02_hero_wau')}
json.dump(out,open('ground_truth.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for k,v in out.items(): print(k,v)
