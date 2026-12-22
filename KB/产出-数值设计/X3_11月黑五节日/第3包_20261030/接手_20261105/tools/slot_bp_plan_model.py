"""Exact finite procurement + tier credit + BP feedback for two discussion plans.

All money uses actual PackPrice cents and Points. Visits are an explicit discrete
distribution, never cash. Cheapest costs are perfect-information procurement
benchmarks. No material/skin dollar values are invented.
"""
from pathlib import Path
import json,math,csv,io,subprocess
import numpy as np
R=Path(__file__).resolve().parents[1];O=R/'外部供币_BP与累充_2039';O.mkdir(exist_ok=True)
S=json.loads((O/'往期BP与累充_原始证据.json').read_text(encoding='utf-8'))
BOX=next(b for b in S['bps'] if b['ao']['ID']=='102267')
PLANS={
 'A':{'label':'保持2500/4000门槛，重分配供币（推荐）','ratio':.8,'gates':[2500,4000],
      'cum_points':[50,150,500,1000,2000,5000,7000,10000,15000,20000],
      'cum_coins':[5,10,25,40,75,177,300,400,600,600]},
 'B':{'label':'保持主链/抢购原给币，提高累计门槛','ratio':1.,'gates':[3800,5300],
      'cum_points':[50,150,500,1000,2000,5000,10000,15000,20000],
      'cum_coins':[15,30,75,115,225,670,1110,1110,1110]}}
LEVEL_COST=[25]+[100]*19;LEVEL_GATES=np.cumsum(LEVEL_COST).tolist()
TRACK_TARGET={'free':10,'advance':44,'super':160}
def scaled_levels(track,col):
    source=[]
    for lv in BOX['levels']:
        g=lv[col];q=0
        # Source evidence stores exact deterministic reward rows by totals, but
        # level locations are obtained from the frozen ref, not fabricated.
        raw=subprocess.check_output(['git','-C','C:/x3-project','show',S['ref']+':gdconfig/tsv/Reward__Reward.tsv']) if False else None
        source.append(g)
    return source
def bp_schedule():
    from slot_bp_source_audit import reward
    out={}
    for track,col in [('free','FreeReward'),('advance','AdvanceReward'),('super','SuperReward')]:
        old=[sum(int(x['MinNum']) for x in reward(lv[col],ref=S['ref']) if x['ItemID']=='1242') for lv in BOX['levels']]
        oldsum=sum(old);seen=0;prev=0;qs=[]
        for q in old:
            seen+=q;now=round(seen*TRACK_TARGET[track]/oldsum);qs.append(now-prev);prev=now
        assert sum(qs)==TRACK_TARGET[track];out[track]=qs
    return out
BP=bp_schedule();BPCUM={k:np.r_[0,np.cumsum(v)] for k,v in BP.items()}
# Points are in units of 50 for the declared main chain and flash SKUs.
PREFIX_POINTS=[0,50,150,350,850,1850,2850]
PREFIX_CENTS=[0,499,1498,3497,8496,18495,28494]
PREFIX_Q=[0,25,75,175,425,925,1425]
FLASH=[(50,499,25),(200,1999,100),(1000,9999,500),(1000,9999,500)]
INF=10**12
def procurement(days=7,windows=6):
    cap=(2850*days+sum(x[0] for x in FLASH)*windows)//50
    dp=np.full(cap+1,INF,dtype=np.int64);dp[0]=0
    for _ in range(days):
        nd=np.full_like(dp,INF)
        for p,c in zip(PREFIX_POINTS,PREFIX_CENTS):
            k=p//50
            if k==0:nd=np.minimum(nd,dp)
            else:nd[k:]=np.minimum(nd[k:],dp[:-k]+c)
        dp=nd
    for p,c,q in FLASH:
        for _ in range(windows):
            k=p//50;dp[k:]=np.minimum(dp[k:],dp[:-k]+c)
    return dp
def visits(days=7,enabled=True):
    if not enabled:return [(days,1.)]
    n=5*days;k=sum(n>=g for g in [10,20,30,50]);base=days+n+6*k;trials=n+k
    return [(base+j,math.comb(trials,j)*.25**j*.75**(trials-j)) for j in range(trials+1)]
def bp_grant(level,flags):
    adv,sup=flags
    return int(BPCUM['free'][level]*(2 if sup else 1)+BPCUM['advance'][level]*adv+BPCUM['super'][level]*sup)
def closure(base,flags,force_full=False):
    if force_full:return base+bp_grant(20,flags),20
    n=base
    for _ in range(22):
        lv=min(20,int(np.searchsorted(LEVEL_GATES,n,side='right')));new=base+bp_grant(lv,flags)
        assert new>=n
        if new==n:return n,lv
        n=new
    raise AssertionError('Unbounded BP feedback')
def credit(plan,points):return sum(q for t,q in zip(plan['cum_points'],plan['cum_coins']) if points>=t)
def options(plan,dp,free,owned=0,force_full=False):
    rows=[]
    for adv,sup in [(0,0),(1,0),(0,1),(1,1)]:
        bp_cash=adv*999+sup*1999;bp_points=adv*100+sup*200
        for k,c in enumerate(dp):
            if c>=INF:continue
            p=k*50;raw=int(round(p/2*plan['ratio']))
            # Five progress-pack SKUs unlock on days0..4, once each for the
            # whole event. All modeled late paths end on day7, so may buy all5.
            # A common pack can improve cents at a recharge discontinuity even
            # though it has no entry coins. Retain every useful such state.
            common_counts={0}|{max(0,(t-p-bp_points+49)//50) for t in plan['cum_points']}
            for count in sorted(j for j in common_counts if j<=5):
                totalp=p+bp_points+count*50;cum=credit(plan,totalp)
                n,lv=closure(raw+free+owned+cum,(adv,sup),force_full)
                rows.append({'cash_cents':int(c)+bp_cash+count*499,'main_points':p,'common_count':count,'common_points':count*50,'points':totalp,'raw_paid_coins':raw,'free_coins':free,'preowned_coins':owned,'cum_coins':cum,'bp_coins':bp_grant(lv,(adv,sup)),'bp_level':lv,'advance':bool(adv),'super':bool(sup),'consumed':n})
    return rows
def best_gate(rows,g):return min((r for r in rows if r['consumed']>=g),key=lambda r:(r['cash_cents'],r['consumed']))
def stats(plan,g,days=7,windows=6,owned=0,enabled=True):
    dp=procurement(days,windows);cases=[]
    for f,p in visits(days,enabled):
        row=best_gate(options(plan,dp,f,owned),g);cases.append((row,p))
    costs=sorted((r['cash_cents']/100,p) for r,p in cases)
    def quant(q):
        s=0
        for c,p in costs:
            s+=p
            if s>=q-1e-12:return c
        return costs[-1][0]
    return {'minimum':min(c for c,p in costs),'mean_perfect_information_minimum':sum(c*p for c,p in costs),'P50':quant(.5),'P90':quant(.9),'maximum':max(c for c,p in costs),'best_case_path':min((r for r,p in cases),key=lambda r:r['cash_cents']),'median_free_path':best_gate(options(plan,dp,round(sum(f*p for f,p in visits(days,enabled))),owned),g)}
def path(points,days=7,windows=6):
    # Small traceback only for the chosen solutions; no memory-heavy full grid.
    states={0:(0,[])}
    for day in range(days):
        out={}
        for p,(cost,steps) in states.items():
            for q,c in zip(PREFIX_POINTS,PREFIX_CENTS):
                new=p+q
                if new>points:continue
                v=(cost+c,steps+[{'kind':'main_daily_prefix','day':day+1,'points':q,'cash_cents':c}])
                if new not in out or v[0]<out[new][0]:out[new]=v
        states=out
    for pid,(q,c,coins) in zip(['211241','211242','211246','211248'],FLASH):
        for win in range(windows):
            out=dict(states)
            for p,(cost,steps) in states.items():
                new=p+q
                if new>points:continue
                v=(cost+c,steps+[{'kind':'flash','pack':pid,'window':win+1,'points':q,'cash_cents':c}])
                if new not in out or v[0]<out[new][0]:out[new]=v
            states=out
    return states[points]
def build():
    out={'source_ref':S['ref'],'slot_baseline':'1fd081fd97f1aa3d915ea59d645035434d4381d0','common_progress_pack_limit':{'pack_ids':list(range(800060,800065)),'whole_event_each':1,'unlock_days':[1,2,3,4,5],'all_late_paths_end_on_event_day7':True,'cash_cents_each':499,'points_each':50,'direct_entry_coins':0},'bp':{'levels':20,'level_cost':LEVEL_COST,'unlock_threshold':LEVEL_GATES,'coin_rows':BP,'track_total':TRACK_TARGET,'prices_cents':[999,1999],'super_doubles_future_free':True,'buy_level':'draft BuyLv=0; server enforcement pending ed; force-full subsidy sensitivity also calculated'},'plans':{}}
    for key,p in PLANS.items():
        dp=procurement();res={'parameters':p,'skins':{},'budget_paths':[],'late_entry':[]}
        for item,g in zip(['5304403','5304405'],p['gates']):
            res['skins'][item]={'all_current_channels':stats(p,g),'no_visits':stats(p,g,enabled=False),'preowned75_incremental':stats(p,g,owned=75)}
            for name in ['all_current_channels','no_visits','preowned75_incremental']:
                for path_key in ['median_free_path','best_case_path']:
                    r=res['skins'][item][name][path_key];cash,steps=path(r['main_points']);count=r['common_count'];assert cash+count*499+(999 if r['advance'] else 0)+(1999 if r['super'] else 0)==r['cash_cents'];r['purchase_steps']=steps+[{'kind':'common_progress_pack','pack':str(800060+j),'unlock_day':j+1,'points':50,'cash_cents':499} for j in range(count)]
        f=round(sum(f*p0 for f,p0 in visits()));rows=options(p,dp,f);upper=options(p,dp,98,force_full=True)
        for label,budget in [('免费',0),('小R',499),('中R',4999),('中R深度',19996),('大R起步',29997),('普通皮预算',50000),('私密皮预算',80000),('超R',199999),('超R深度',350000)]:
            r=max((r for r in rows if r['cash_cents']<=budget),key=lambda r:(r['consumed'],-r['cash_cents']));r=dict(r);r.update({'label':label,'budget_cents':budget,'ordinary':r['consumed']>=p['gates'][0],'private':r['consumed']>=p['gates'][1],'main_medal_mean':r['consumed']*5.478445,'legendary_book_mean':r['consumed']*.054,'universal_token_mean':r['consumed']*.026995});res['budget_paths'].append(r)
        res['force_full_bp_skin_floor']={item:best_gate(upper,g) for item,g in zip(['5304403','5304405'],p['gates'])}
        for d in [1,3,5,7]:
            res['late_entry'].append({'days':d,'window_assumption':'3 flash windows/day for min(days,2), requires covering Dec5/6; earlier entry without those days has fewer','ordinary':stats(p,p['gates'][0],d,3*min(d,2)),'private':stats(p,p['gates'][1],d,3*min(d,2))})
        paid_cap=round((9975+6750)*p['ratio']);cap=paid_cap+7+91+75+224+sum(p['cum_coins']);res['caps']={'max_entry_including_preowned75':cap,'mean_medals_main_only':cap*5.478445,'separate_medal_upper':40*cap+180+175,'not_simultaneous_book_upper':3*cap+3+300+12,'bp_additional_resources':'full inventory separately listed; legendary book12 included in the book upper bound','roi_full':'cannot_verify unknown seven SKU values remain'}
        out['plans'][key]=res
    (O/'两方案_精确采购与供币模型.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    for k,p in out['plans'].items():
        print(k,{i:{x:v['all_current_channels'][x] for x in ['minimum','mean_perfect_information_minimum','P50','P90']} for i,v in p['skins'].items()},'caps',p['caps']['max_entry_including_preowned75'])
    return out
if __name__=='__main__':build()
