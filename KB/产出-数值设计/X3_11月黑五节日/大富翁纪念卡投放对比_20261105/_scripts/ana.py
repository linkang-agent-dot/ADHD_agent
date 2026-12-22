import json,collections,math,sys
sys.stdout.reconfigure(encoding='utf-8')
B=json.load(open('base.json',encoding='utf-8'))
LV=json.load(open('lv.json',encoding='utf-8'))
TH=[1,2,4,8,14,20]
def tlv(n):
    return sum(1 for t in TH if n>=t)
NAMES={'85':'周年W2 星海私宴','87':'周年W3 周年私誓','90':'周年W1 月下定心','91':'周年W4 黑潮旗舰','93':'万圣P1 绯月假面','94':'万圣P2 南瓜夜咒','95':'万圣P3 花冠归途','96':'万圣P4 月蚀猎场'}
ORDER=['90','85','87','91','93','94','95','96']
RL={'chaoR':'超R','daR':'大R','zhongR':'中R','xiaoR':'小R','none':'非R'}
RO=['超R','大R','中R','小R','非R']
def pct(a,p):
    if not a: return 0
    a=sorted(a); k=(len(a)-1)*p; f=math.floor(k); c=math.ceil(k)
    return a[f] if f==c else round(a[f]+(a[c]-a[f])*(k-f),1)
LABS=[('stg','阶段奖'),('pack','成就礼包'),('puzzle','拼图终奖'),('exm','集市主档'),('ext','集市尾档'),('tot','合计')]
res={}
for c in ORDER:
    rows=B[c]
    for r in rows:
        for k in ['stage','puzzle','unclaimed','k4','k5','k6','exm','ext','tot','exw','othw','coin_card','coin_all']: r[k]=int(r[k] or 0)
        r['R']=RL.get(r['rl'],'非R')
        r['pack']=r['k4']+r['k5']+r['k6']
        r['stg']=r['stage']+r['unclaimed']
        r['ex']=r['exm']+r['ext']
        r['nonex']=r['tot']-r['ex']
    lvm={x['user_id']:int(x['lv'] or 0) for x in LV[c]}
    for r in rows:
        r['lv']=lvm.get(r['user_id'],0); r['tlv']=tlv(r['tot'])
    out={'holders':len(rows)}
    LD={}
    for R in RO+['全部']:
        g=[r for r in rows if R=='全部' or r['R']==R]
        if not g: continue
        cnt=collections.Counter(r['lv'] for r in g); tc=collections.Counter(r['tlv'] for r in g)
        LD[R]={'n':len(g),'lv':[cnt.get(i,0) for i in range(7)],'tlv':[tc.get(i,0) for i in range(7)],'under':sum(1 for r in g if r['lv']<r['tlv'])}
    out['lvdist']=LD
    ch={}
    for key,lab in LABS:
        vals=[r[key] for r in rows]; pos=[v for v in vals if v>0]
        ch[lab]={'users':len(pos),'share_users':round(len(pos)/len(rows)*100,1),'sum':sum(vals),'avg_all':round(sum(vals)/len(rows),2),
                 'avg_pos':round(sum(pos)/len(pos),2) if pos else 0,'p50_pos':pct(pos,.5),'p90_pos':pct(pos,.9)}
    out['ch']=ch
    out['pack_tiers']={t:sum(1 for r in rows if r[t]>0) for t in ['k4','k5','k6']}
    byR={}
    for R in RO:
        g=[r for r in rows if r['R']==R]
        if not g: continue
        n=len(g)
        d={'n':n}
        for k,lab in LABS: d[lab]=round(sum(r[k] for r in g)/n,2)
        d['ge20']=sum(1 for r in g if r['tot']>=20); d['p50']=pct([r['tot'] for r in g],.5); d['p90']=pct([r['tot'] for r in g],.9)
        byR[R]=d
    out['byR']=byR
    mx=[r for r in rows if r['tot']>=20]
    out['n20']=len(mx)
    combo=collections.Counter()
    for r in mx:
        e=r['ex']
        exb='集市'+('0-5' if e<=5 else '6-10' if e<=10 else '11-15' if e<=15 else '16+')
        combo[f"阶段{r['stg']}+礼包{r['pack']}+拼图{r['puzzle']}+{exb}"]+=1
    out['combos']=combo.most_common(8)
    out['mx_avg']={lab:(round(sum(r[k] for r in mx)/len(mx),2) if mx else 0) for k,lab in LABS}
    out['mx_R']=dict(collections.Counter(r['R'] for r in mx))
    out['mx_nopay']=sum(1 for r in mx if r['pack']==0)
    out['mx_ex_share']=round(sum(r['ex'] for r in mx)/max(1,sum(r['tot'] for r in mx))*100,1)
    exb=[r for r in rows if r['ex']>0]
    md=collections.Counter()
    for r in rows:
        m=r['exm']; md['0' if m==0 else '1-4' if m<5 else '5-9' if m<10 else '10-14' if m<15 else '15-19']+=1
    out['ex']={'buyers':len(exb),'main_buyers':sum(1 for r in rows if r['exm']>0),'tail_buyers':sum(1 for r in rows if r['ext']>0),
      'main_cards':sum(r['exm'] for r in rows),'tail_cards':sum(r['ext'] for r in rows),
      'tail_full':sum(1 for r in rows if r['ext']>=3),'main_full':sum(1 for r in rows if r['exm']>=19),
      'main_dist':dict(md),
      'waste_ex_cards':sum(r['exw'] for r in rows),'waste_ex_users':sum(1 for r in rows if r['exw']>0),
      'waste_oth_cards':sum(r['othw'] for r in rows),
      'waste_coin_est':None,
      'coin_card':sum(r['coin_card'] for r in exb),'coin_all':sum(r['coin_all'] for r in exb),
      'coin_card_share':round(sum(r['coin_card'] for r in exb)/max(1,sum(r['coin_all'] for r in exb))*100,1)}
    out['ex_byR']={}
    for R in RO:
        g=[r for r in exb if r['R']==R]
        if g: out['ex_byR'][R]={'n':len(g),'card_coin':sum(r['coin_card'] for r in g),'all_coin':sum(r['coin_all'] for r in g),
            'share':round(sum(r['coin_card'] for r in g)/max(1,sum(r['coin_all'] for r in g))*100,1),'avg_ex':round(sum(r['ex'] for r in g)/len(g),2)}
    sim={}
    for R in RO+['全部']:
        g=[r for r in rows if (R=='全部' or r['R']==R)]
        if not g: continue
        a=collections.defaultdict(float)
        for r in g:
            S=r['coin_card']; need=max(0,20-r['nonex'])
            a['now_eff']+=min(20,r['tot']); a['now20']+= r['tot']>=20
            t=min(3,S//1000,need); rem=S-1000*t; m=min(2,rem//2500,need-t)
            a['o1_eff']+=min(20,r['nonex']+t+m); a['o1_20']+= (r['nonex']+t+m)>=20; a['o1_free']+=S-1000*t-2500*m
            m2=min(5,S//2500,need)
            a['o2_eff']+=min(20,r['nonex']+m2); a['o2_20']+= (r['nonex']+m2)>=20; a['o2_free']+=S-2500*m2
            a['cap5_20']+= (r['nonex']+5)>=20
            a['coin_card']+=S
        n=len(g)
        sim[R]={'n':n,'now_eff':round(a['now_eff']/n,2),'now20':int(a['now20']),'o1_eff':round(a['o1_eff']/n,2),'o1_20':int(a['o1_20']),'o1_free':int(a['o1_free']),
                'o2_eff':round(a['o2_eff']/n,2),'o2_20':int(a['o2_20']),'o2_free':int(a['o2_free']),'cap5_20':int(a['cap5_20']),'coin_card':int(a['coin_card'])}
    out['sim']=sim
    res[c]=out
json.dump(res,open('ana.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for c in ORDER:
    o=res[c]; print(c,NAMES[c],o['holders'],'n20',o['n20'],'nopay',o['mx_nopay'],'exshare',o['mx_ex_share'])
    for k,v in o['ch'].items(): print('  ',k,v)
    print('  packtiers',o['pack_tiers']); print('  mx_avg',o['mx_avg'],o['mx_R'])
    for x in o['combos'][:5]: print('   combo',x)
    print('  ex',o['ex'])
    print('  exR',o['ex_byR'])
    for R,v in o['sim'].items(): print('  sim',R,v)
    for R,v in o['byR'].items(): print('  byR',R,v)
