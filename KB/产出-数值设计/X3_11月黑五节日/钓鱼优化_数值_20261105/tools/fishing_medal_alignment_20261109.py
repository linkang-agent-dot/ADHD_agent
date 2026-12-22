"""17:54先锁同店同币，再在既有渠道反推投放，仅读源/只写KB。"""
from pathlib import Path
import json,hashlib
import numpy as np
from scipy.optimize import lsq_linear
from fishing_experience_20261109 import inputs
from fishing_aligned_sim_20261109 import run_aligned
from fishing_box_reference_20261109 import reference,BP,MEAN,table

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/同店同币反推_1754'
SEED=20261154;VALIDATION_SEED=20261354;N=2048;TRAIN_N=512

def main():
    active=ROOT/'收口_20261109/ACTIVE_NUMERIC_POLICY.json'
    if active.exists() and json.loads(active.read_text(encoding='utf-8')).get('revision')=='BASIS_1846':
        from fishing_basis_paths_20261109 import main as build_current
        return build_current()
    if active.exists() and json.loads(active.read_text(encoding='utf-8')).get('revision')=='BP_1815':
        from fishing_bp_paths_20261109 import main as build_current
        return build_current()
    _,levels,fish,cost,args=inputs();cat=cost['catalog'];limit=args[10];old=json.loads((ROOT/'收口_20261109/免费付费体验_1722/免费付费模型.json').read_text(encoding='utf-8'))
    gates=np.array([20,22,24,28],np.int64)
    def simulate(n,seed,policy,cap,quota):
        raw=run_aligned(n,seed,np.array(policy,np.int64),0,*args,budget_cents=cap,purchase_quota=np.array(quota,np.int64))
        stats,days,trace,purchases,bplevel,unique=raw
        feats=np.column_stack([purchases[:,-1,:],unique[:,-1,None]>=gates]).astype(float)
        return {'stats':stats,'days':days,'purchases':purchases,'bp_levels':bplevel,'uniques':unique,'features':feats}
    fixed={}
    for key in old['order']:
        c=old['cases'][key];fixed[key]=simulate(TRAIN_N,SEED,c['policy'],c['cap'],c['purchase_quota']);print('fixed',key,flush=True)
    free_base=float(fixed['free']['stats'][:,2].mean());free_coin=int(round(reference(0)['medals']-free_base));assert free_coin>=0
    assert not fixed['free']['features'][:,-4:].any()
    training=[];policies=[]
    for j,policy in enumerate(cost['policies']):
        raw=simulate(128,20261155,policy,17496,limit);training.append(raw);policies.append(policy)
        if j%24==0:print('train',j,flush=True)
    # Single-channel observations prevent fitting only the three named paid rows.
    for k in range(len(cat)):
        q=np.zeros(len(cat),np.int64);q[k]=1;p=[0,0,1,0,0]
        if k<=3:
            p[0]=[1,2,4,3][k]
            if k in (1,2):q[:k+1]=1
        if 6<=k<12:q[6:k+1]=1;q[12:15]=1
        training.append(simulate(128,20261156,p,39996,q));policies.append(p)
    matrices=[];targets=[];weights=[]
    def add(raw,weight):
        s=raw['stats'];cash=int(round(s[:,0].mean()));target=reference(cash)['medals']
        # Below the reference's $4.99 entry price there is no equal-price legal purchase;
        # use its first-tier marginal supply for package design, and label this separately.
        if cash and reference(cash)['cash']==0:target=reference(0)['medals']+cash/499*(reference(499)['medals']-reference(0)['medals'])
        matrices.append(raw['features'].mean(axis=0)/target);targets.append((target-float(s[:,2].mean())-free_coin)/target);weights.append(weight)
    for raw in training:add(raw,1.)
    for key in ['small','general','optimal']:add(fixed[key],5.)
    a=np.array(matrices);y=np.array(targets);w=np.array(weights)
    labels=[z['sku'] if i<12 else 'SUPPLY_PRICE_'+str(z['cents']) for i,z in enumerate(cat)]
    groups=list(dict.fromkeys(labels));t=np.zeros((len(cat)+len(gates),len(groups)+len(gates)))
    for i,label in enumerate(labels):t[i,groups.index(label)]=1
    # Late collection awards are nondecreasing; same-price supply offers grant equal coins.
    for i in range(len(gates)):
        for j in range(i+1):t[len(cat)+i,len(groups)+j]=1
    prior=np.array([next(z['cents']/100*(25*MEAN/4.99) for i,z in enumerate(cat) if labels[i]==g) for g in groups]+[0]*len(gates))
    # Conservative regularisation when a high-gate pack isn't observed; explicitly flagged in report.
    aa=np.vstack([(a@t)*w[:,None],np.eye(len(prior))*1e-7]);yy=np.r_[y*w,prior*1e-7]
    fit=lsq_linear(aa,yy,bounds=(0,np.inf),max_iter=500,tol=1e-10)
    assert fit.success
    rewards=(5*np.floor((t@fit.x)/5+.5)).astype(np.int64)
    def total(raw):return raw['stats'][:,2]+free_coin+raw['features']@rewards
    screen=[float(total(z).mean()) for z in training[:102]];winner=int(np.argmax(screen))
    candidates=[simulate(TRAIN_N,SEED,policies[winner],17496,limit),fixed['general']]
    c=old['cases']['general'];manual_policy=[4,0,1,0,0]
    candidates.append(simulate(TRAIN_N,SEED,manual_policy,17496,c['purchase_quota']))
    winfinal=int(np.argmax([total(x).mean() for x in candidates]));fixed['optimal']=candidates[winfinal]
    winner_policy=policies[winner] if winfinal==0 else c['policy'] if winfinal==1 else manual_policy
    winner_quota=limit if winfinal==0 else c['purchase_quota']
    # Freeze all coefficients/policies before independent validation samples are drawn.
    for key in old['order']:
        c=old['cases'][key]
        fixed[key]=simulate(N,VALIDATION_SEED,winner_policy if key=='optimal' else c['policy'],17496 if key=='optimal' else c['cap'],winner_quota if key=='optimal' else c['purchase_quota'])
    cases={};ledger={}
    def exchange(coins):
        cardcost=np.array([150*min(k,3)+300*max(k-3,0) for k in range(11)])
        cards=np.searchsorted(cardcost,coins,side='right')-1;remain=coins-cardcost[cards]
        return {'card_p10_p50_p90':np.quantile(cards,[.1,.5,.9]).tolist(),'interaction_after_cards_rate':float((remain>=10000).mean()),'independent_goals':{str(g):float((coins>=g).mean()) for g in [20,25,100,150,200,1000,2550,10000]}}
    for key,raw in fixed.items():
        s=raw['stats'];coins=total(raw);cash=float(s[:,0].mean()/100);ref=reference(round(cash*100));refspent=ref['cash']
        pack=raw['features'][:,:len(cat)]@rewards[:len(cat)];graph=raw['features'][:,len(cat):]@rewards[len(cat):]
        z={'label':old['cases'][key]['label'],'cash':cash,'fish':float(s[:,1].mean()),'rounds':float(s[:,6].mean()),'actions':float(s[:,7].mean()),'game_coin':float(s[:,2].mean()),'ordinary':float(s[:,3].mean()),'base':float(s[:,4].mean()),'complete':float(s[:,5].mean()),'bp_free_coin':free_coin,'pack_bp_paid_achievement_coin':float(pack.mean()),'collection_coin':float(graph.mean()),'coin':float(coins.mean()),'p10_p50_p90':np.quantile(coins,[.1,.5,.9]).tolist(),'reference':ref,'same_budget_coin_ratio':float(coins.mean()/ref['medals']),'coins_per_usd':None if cash==0 else float(coins.mean()/cash),'reference_coins_per_usd':None if refspent==0 else ref['medals']/refspent,'increment_coins_per_usd':None if cash==0 else float((coins.mean()-total(fixed['free']).mean())/cash),'purchases':raw['purchases'][:,-1,:].mean(axis=0).tolist(),'exchange':exchange(coins),'policy':winner_policy if key=='optimal' else old['cases'][key]['policy']}
        z['per_usd_ratio']=None if z['coins_per_usd'] is None else z['coins_per_usd']/z['reference_coins_per_usd']
        cases[key]=z
        ledger[key+'_stats']=s;ledger[key+'_purchases']=raw['purchases'];ledger[key+'_unique']=raw['uniques'];ledger[key+'_coins']=coins
    # Diagnostics: all tested purchase orders, not a claim of all possible game schedules.
    diag=[]
    for i,raw in enumerate(training):
        cash=int(round(raw['stats'][:,0].mean()));ref=reference(cash)
        diag.append({'i':i,'cash':cash/100,'coin':float(total(raw).mean()),'ref_coin':ref['medals'],'ratio':float(total(raw).mean()/ref['medals'])})
    shop=[x for x in table('ActvExchange__ActvExchange.tsv') if x['ContentID']=='1357']
    item_names={z['ID']:z['Name'] for z in table('Item__Item.tsv')}
    base=[{'source':z['ID'],'item':z['ChangeItem'],'name':item_names[z['ChangeItem']],'quantity':int(z['ChangeItemNum']),'price':int(z['NeedItemNum']),'limit':int(z['Limit'])} for z in shop]
    base.append({'source':'slot3791016','item':'11001','name':'1分钟通用加速','quantity':1,'price':1,'limit':0})
    special=[{'item':'NEW_FISH_CARD','name':'钓鱼纪念卡·低价档','quantity':1,'price':150,'limit':3,'basis':'老虎机返场卡150档，同类非同款；保留总10张'}, {'item':'NEW_FISH_CARD','name':'钓鱼纪念卡·常规档','quantity':1,'price':300,'limit':7,'basis':'老虎机返场卡300档；保留满级禁兑'}, {'item':'NEW_SKIN_INTERACTION','name':'皮肤互动道具','quantity':1,'price':10000,'limit':1,'basis':'沿共同店万能互动信物10000勋章档，同类非同功能；原限1不变'}]
    out={'version':'20261109_1754_copy_shop_reverse_emission','status':'REVIEW_NUMBERS_NOT_CONFIGURED','coin_usd':.048,'shop_base':base,'shop_specific':special,'finite_depth':sum(z['price']*z['limit'] for z in base+special if z['limit']>0),'proposal':{'point_to_coin_bps':1000,'integer_carry_denominator':100000000,'target_hit_coin_before_rod':1,'target_complete_coin_before_rod':3,'target_round_coin':6,'base_share':.5,'completion_share':.5,'free_bp_total_coin':free_coin,'free_bp_by_level':[(i+1)*free_coin//20-i*free_coin//20 for i in range(20)],'collection_gates':gates.tolist(),'collection_coin':rewards[len(cat):].tolist(),'pack_coin':[{**z,'new_coin':int(rewards[i]),'train_observed':bool(a[:,i].any())} for i,z in enumerate(cat)]},'cases':cases,'screen':{'policies':102,'samples':128,'winner':winner,'winner_from':winfinal,'objective':'new period coin within declared policies USD174.96 cap; includes known general and same-quota manual alternatives'},'diagnostics':diag,'players_per_case':N,'train_players_per_fixed_case':TRAIN_N,'train_seed':SEED,'validation_seed':VALIDATION_SEED,'box_bp_keys':BP,'box_mean_medals_per_open':MEAN,'source_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'收口_20261109/免费付费体验_1722/免费付费模型.json',ROOT/'收口_20261109/兑换美元成本/兑换美元成本_模型.json',ROOT/'tools/fishing_aligned_sim_20261109.py',ROOT/'tools/fishing_box_reference_20261109.py',OUT/'sources/box_114838/来源.json']}}
    np.savez_compressed(OUT/'轨迹总账.npz',**ledger)
    (OUT/'对齐模型.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'free_bp':free_coin,'graph':out['proposal']['collection_coin'],'packcoins':rewards[:len(cat)].tolist(),'cases':{k:{f:z[f] for f in ['cash','coin','same_budget_coin_ratio','per_usd_ratio']} for k,z in cases.items()},'diagnostic_ratio_range':[min(z['ratio'] for z in diag),max(z['ratio'] for z in diag)]},ensure_ascii=False))

if __name__=='__main__':main()
