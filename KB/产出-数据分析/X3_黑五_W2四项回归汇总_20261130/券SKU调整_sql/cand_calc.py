"""候选新挂 SKU 筛选（规则写死在这里，md 里原样引用）。"""
import json,csv
from cfg import load
csv.field_size_limit(10**9)
h,PD=load('raw/pack_df.tsv')
tc=list(csv.reader(open('raw/tc_m.tsv',encoding='utf-8'),delimiter='\t')); th=tc[5]; TC={r[0]:dict(zip(th,r)) for r in tc[6:] if r and r[0]}
rows=json.load(open('raw/cand_14d.json',encoding='utf-8'))['rows']
payers=json.load(open('raw/cand_14d_payers.json',encoding='utf-8'))['rows'][0]['payers']
hung={k for k,v in PD.items() if v.get('Allowance','').strip()}
DBL={'19220','19221','2810042','2810043','2810045','2810002','2810006','2810016','2810077','2810025','2810030','2810037','2810040','11600','11601','11602','4903005','4903006','4903007'}
TIER={4.99,9.99,19.99,49.99,99.99}
res={'rule':{'window':'北京 2026-11-16 08:00 ~ 11-30 08:00（14 个游戏日）','servers':'折扣券一期参与口径 82 服',
  'stable':'14 天里 ≥12 天有单，且最近 3 天（11-27~29）有单，14 天流水 ≥ $700（日均 ≥ $50）',
  'repeat':'复购率 = 14 天内下单 ≥2 次的买家 ÷ 买家；<15% 视为无复购基础',
  'exclude':'已挂券（Pack.Allowance 非空，含月卡 30001、省省卡 130196~199）、双倍券 19 原包 + 19 券包、3735 黑五五折包；外显（dim_iap iap_type=英雄皮肤/外观/社交）；通行证BP（每期限购 1）；一次性（BuyCount=1 且复购 0）',
  'tier':'现有 PackAllowance 只配了 $4.99/9.99/19.99/49.99/99.99 五档折后价；其他价位要新增 PackAllowance 行（且 $4.99 以下按用户定不折）'},
  'payers_14d':payers,'pass':[],'excluded':[]}
for x in rows:
    i=x['iap_id']; nm=x['iap_id_name'] or ''; p=PD.get(i,{}); t=TC.get(p.get('TimeCycleID',''),{})
    rep=x['rep_buyers']/x['buyers']*100 if x['buyers'] else 0
    base=dict(pack=i,name=nm,price=x['iap_price'],usd_14d=x['usd'],per_day_14d=round(x['usd']/14,2),orders=x['n'],buyers=x['buyers'],
        repeat_pct=round(rep,1),payrate_pct=round(x['buyers']/payers*100,2),days=x['days'],usd_first7=x['usd_f7'],usd_last7=x['usd_l7'],usd_last3=x['usd_l3'],
        trend_l7_vs_f7=round(x['usd_l7']/x['usd_f7'],2) if x['usd_f7'] else None,
        iap_type=x['iap_type'],iap_type2=x['iap_type2'],iap_type3=x['iap_type3'],pack_type=p.get('PackType'),buy_count=p.get('BuyCount'),
        timecycle=(p.get('TimeCycleID','')+' '+t.get('列1','')).strip(),note=p.get('_note','')[:40],items=x['iap_type8'],
        tier_ok=x['iap_price'] in TIER)
    why=None
    if i in hung: why='已挂券'
    elif i in DBL or i.startswith('37400'): why='双倍券族'
    elif i.startswith('3735'): why='3735 黑五五折包'
    elif x['days']<12 or x['usd_l3']<=0 or x['usd']<700: why='不稳定/量小'
    elif x['iap_type'] in ('英雄皮肤','外观/社交'): why='外显'
    elif x['iap_type2']=='通行证BP': why='通行证BP(每期限购1)'
    elif p.get('BuyCount')=='1' and x['rep_buyers']==0: why='一次性(BC1且复购0)'
    elif rep<15: why='复购<15%'
    if why:
        if x['usd']>=700: base['why']=why; res['excluded'].append(base)
    else: res['pass'].append(base)

# 链式整链汇总（ChainPack@dev_festival；ActvOnline.ChainPackID 挂在开着的活动上 ⇒ 领券页会列出，无需客户端改）
CH={'S2赛季英雄链 2210（ActvOnline 302202）':['5822201','5822203','5822205','5822207','5822209'],
    'S1赛季英雄链 2110（ActvOnline 302102）':['5821201','5821203','5821205','5821207','5821209'],
    '节日集卡册每日 920（ActvOnline 106113）':['2081001','2081002','2081003','2081004','2081005']}
R={x['iap_id']:x for x in rows}
res['chain_fam']={}
for k,ids in CH.items():
    t=[R[i] for i in ids if i in R]
    usd=round(sum(x['usd'] for x in t),2); f7=round(sum(x['usd_f7'] for x in t),2); l7=round(sum(x['usd_l7'] for x in t),2)
    res['chain_fam'][k]={'usd_14d':usd,'per_day_14d':round(usd/14,2),'usd_first7':f7,'usd_last7':l7,'trend_l7_vs_f7':round(l7/f7,2) if f7 else None,
      'tiers':[{'pack':x['iap_id'],'price':x['iap_price'],'usd':x['usd'],'orders':x['n'],'buyers':x['buyers'],'repeat_pct':round(x['rep_buyers']/x['buyers']*100,1),'days':x['days']} for x in t],
      'no_order':[i for i in ids if i not in R]}
res['coupon_page_rule']='client ActvCouponPacks.cs：领券页「可用券礼包」只列 ActvOnline.ChainPackID 链式礼包 + 大富翁存钱罐（ActvVoyage.PiggyBankPackID*）；其他类型挂 Allowance 后领券页不出，原购买界面是否出勾券框（UIBtnPurchase.CouponToggle）逐界面未核'
for b in res['pass']:
    b['coupon_page']='会列出' if b['pack'] in sum(CH.values(),[]) else '不会列出（要改客户端）'

json.dump(res,open('raw/cand_calc.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(res['pass']),len(res['excluded']))
for b in res['pass']: print(b['pack'],b['name'][:12],b['price'],b['per_day_14d'],b['buyers'],b['repeat_pct'],b['days'],b['trend_l7_vs_f7'],b['iap_type'],b['iap_type2'],b['iap_type3'],'PT'+str(b['pack_type']),'BC'+str(b['buy_count']),b['timecycle'][:20],b['tier_ok'],sep='|')
import collections; print(collections.Counter(b['why'] for b in res['excluded']))
