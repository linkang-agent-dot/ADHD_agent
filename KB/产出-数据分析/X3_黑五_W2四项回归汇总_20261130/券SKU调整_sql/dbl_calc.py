import json,collections
B=r"C:\ADHD_agent\KB\产出-数据分析\X3_黑五_双倍券回归_20261130"
cfg=json.load(open(B+r"\config_snapshot.json",encoding='utf-8'))['origin/master']['coupon_packs']
gt=json.load(open(B+r"\ground_truth_stage.json",encoding='utf-8'))
cost={x['coupon']:x for x in gt['cost']['rows']}
r=json.load(open('raw/dbl_sku_win.json',encoding='utf-8'))['rows']
pu=json.load(open('raw/dbl_pair_user.json',encoding='utf-8'))['rows']
D=collections.defaultdict(lambda: {'n':0,'u':0,'usd':0.0})
for x in r: D[(x['w'],x['iap_id'])]={'n':x['n'],'u':x['u'],'usd':x['usd']}
WD,C1D,C2D,S1D,S2D=8.667,4.0,5.0,5.0,3.667
L1=gt['net_inc']['family']['c1']['lift']; L2=gt['net_inc']['family']['c2']['lift']
PAY=gt['net_inc']['win_payrate']['win']['payers']
U=collections.defaultdict(list)
for x in pu: U[x['orig']].append(x)
out=[]
for c in cfg:
    cp,og=c['coupon_pack'],c['original']
    g=lambda w,i: D[(w,i)]
    wo=lambda i:{k:g('win_s1',i)[k]+g('win_s2',i)[k] for k in ('n','usd')}
    o,cc=wo(og),wo(cp)
    win=o['usd']+cc['usd']
    c1=g('c1',og)['usd']; c2=g('c2',og)['usd']
    b1,b2=c1/C1D,c2/C2D
    us=U[og]; buyers=len(us); rep=sum(1 for x in us if x['n']>=2)
    both=sum(1 for x in us if x['n_cpn']>=1 and x['n']-x['n_cpn']>=1)
    cpn_buyers=sum(1 for x in us if x['n_cpn']>=1)
    s1=g('win_s1',og)['usd']+g('win_s1',cp)['usd']; s2=g('win_s2',og)['usd']+g('win_s2',cp)['usd']
    net1=win-b1*WD*L1; net2=win-b2*WD*L2
    row=dict(coupon_pack=cp,orig_pack=og,price=c['new']['usd'],name=c['new']['name'],orig_name=c['orig']['name'],
      orig_buycount=c['orig']['buy_count'],orig_timecycle=c['orig']['time_cycle'],
      content_new=';'.join(i['name']+'x'+i['num'] for i in c['new']['items']),
      extra=';'.join(f"{e['name']}+{e['extra']}" for e in c['extra_items']),
      win_cpn_n=cc['n'],win_cpn_usd=round(cc['usd'],2),win_orig_n=o['n'],win_orig_usd=round(o['usd'],2),
      win_pair_usd=round(win,2),win_pair_per_day=round(win/WD,2),win_pair_buyers=buyers,cpn_buyers=cpn_buyers,
      c1_orig_usd=c1,c1_orig_n=g('c1',og)['n'],c2_orig_usd=c2,c2_orig_n=g('c2',og)['n'],
      base_per_day_c1=round(b1,2),base_per_day_c2=round(b2,2),
      lift_x_c1=round((win/WD)/(b1*L1),2) if b1 else None, lift_x_c2=round((win/WD)/(b2*L2),2) if b2 else None,
      net_c1=round(net1,2),net_c2=round(net2,2),net_per_day_c1=round(net1/WD,2),net_per_day_c2=round(net2/WD,2),
      orig_cannibal_c1=round(b1*WD*L1-o['usd'],2),
      payrate_pct=round(buyers/PAY*100,2),repeat_pct=round(rep/buyers*100,1) if buyers else None,
      cpn_and_orig_buyers=both,
      s1_per_day=round(s1/S1D,2),s2_per_day=round(s2/S2D,2),
      extra_ratio_to_price=cost.get(cp,{}).get('extra_ratio_to_price'))
    out.append(row)
json.dump({'lift_c1':L1,'lift_c2':L2,'payers':PAY,'days':WD,'rows':out},open('raw/dbl_calc.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('cp     orig     $     name     cpn_n orig_n win  /d  b1/d b2/d  x1  x2  net1 net2 buy rep% both s1/d s2/d extra')
for x in sorted(out,key=lambda x:-x['net_c1']):
    print(x['coupon_pack'],x['orig_pack'],x['price'],x['name'][:6],x['win_cpn_n'],x['win_orig_n'],x['win_pair_usd'],x['win_pair_per_day'],x['base_per_day_c1'],x['base_per_day_c2'],x['lift_x_c1'],x['lift_x_c2'],x['net_c1'],x['net_c2'],x['win_pair_buyers'],x['repeat_pct'],x['cpn_and_orig_buyers'],x['s1_per_day'],x['s2_per_day'],x['extra_ratio_to_price'],sep=' | ')
print(sum(x['net_c1'] for x in out), sum(x['net_c2'] for x in out))
