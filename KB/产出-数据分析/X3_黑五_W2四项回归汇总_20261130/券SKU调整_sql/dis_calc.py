import json,collections
B=r"C:\ADHD_agent\KB\产出-数据分析\X3_黑五_折扣券一期回归_20261130"
g=json.load(open(B+r"\gt.json",encoding='utf-8'))
rows=json.load(open(B+r"\sql\raw\cov_orders.json",encoding='utf-8'))['rows']
hw=json.load(open(B+r"\sql\raw\hw_sku_window.json",encoding='utf-8'))['rows']
W0,W1,P0='2026-11-26 08:00:00','2026-11-29 08:00:00','2026-11-23 08:00:00'
PW,PP=1559,1573; UP=g['roi']['other_uplift']
TR={'main':0.7517,'phase':0.8515,'flat':1.0}
NAME={'207104':'航海罗盘连锁 档2','207106':'航海罗盘连锁 档3','207108':'航海罗盘连锁 档4','207110':'航海罗盘连锁 档5','207112':'航海罗盘连锁 档6',
 '208503':'挖孔打捞铲连锁 4.99','208504':'挖孔打捞铲连锁 9.99','208505':'挖孔打捞铲连锁 19.99','208506':'挖孔打捞铲连锁 49.99','208507':'挖孔打捞铲连锁 99.99',
 '280002':'航海珍宝罐(存钱罐) 档1','280004':'航海珍宝罐 档2','280005':'航海珍宝罐 档3'}
S=collections.defaultdict(lambda: collections.defaultdict(float)); UU=collections.defaultdict(collections.Counter)
for r in rows:
    t=r['created_at'][:19]; p=r['iap_id']
    w='win' if W0<=t<W1 else ('pre' if P0<=t<W0 else None)
    if not w: continue
    S[p][w+'_n']+=1; S[p][w+'_usd']+=r['pay_price']
    if w=='win':
        S[p]['disc_n']+=r['disc']; S[p]['give']+= (r['lp']-r['pay_price']) if r['disc'] else 0
        UU[p][r['user_id']]+=1
    else: UU[p+'_pre'][r['user_id']]+=1
hwd={(x['wk'],x['iap_id']):x for x in hw}
out=[]
for m in g['meta']['sku']:
    p=m['pack']; s=S[p]; u=UU[p]
    dig=p.startswith('2085')
    row=dict(pack=p,name=NAME[p],list=m['list'],disc=m['disc'],coupon='初级1278' if m['coupon']==1278 else '高级1279',
      win_n=int(s['win_n']),win_disc_n=int(s['disc_n']),win_buyers=len(u),win_usd=round(s['win_usd'],2),win_per_day=round(s['win_usd']/3,2),
      give=round(s['give'],2),pre_n=int(s['pre_n']),pre_buyers=len(UU[p+'_pre']),pre_usd=round(s['pre_usd'],2),pre_per_day=round(s['pre_usd']/3,2),
      repeat_pct=round(sum(1 for v in u.values() if v>=2)/len(u)*100,1) if u else None,
      payrate_pct=round(len(u)/PW*100,2))
    if dig:
        row['net_cons']=round(s['win_usd']-s['pre_usd']*UP,2); row['net_main']=row['net_cons']; row['net_flat']=row['net_cons']
        row['basis']='挖孔万圣同期没开，只用开场前3天×1.25'
    else:
        base=s['pre_usd']/PP*PW
        row['net_main']=round(s['win_usd']-base*TR['main'],2); row['net_phase']=round(s['win_usd']-base*TR['phase'],2)
        row['net_flat']=round(s['win_usd']-base*TR['flat'],2); row['net_cons']=round(s['win_usd']-s['pre_usd']*UP,2)
        row['basis']='万圣同期走势×0.75(主)/0.85/1.00；保守×1.25'
    row['lift_x_main']=round(s['win_usd']/(s['pre_usd']/PP*PW*(1 if dig else TR['main'])*(UP if dig else 1)),2) if s['pre_usd'] else None
    row['hw_win_n']=hwd.get(('hw_win',p),{}).get('n'); row['hw_pre_n']=hwd.get(('hw_pre',p),{}).get('n')
    out.append(row)
tot={k:round(sum(r.get(k,0) or 0 for r in out),2) for k in ('win_usd','pre_usd','give','net_main','net_flat','net_cons')}
json.dump({'payers_win':PW,'payers_pre':PP,'uplift_cons':UP,'trend':TR,'rows':out,'total':tot},open('raw/dis_calc.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for r in out: print(r)
print(tot)
