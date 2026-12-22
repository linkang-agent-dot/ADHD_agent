"""免费/付费四路全体总账和钱包独立校验，不重跑全量模拟。"""
from pathlib import Path
import json,hashlib,math
import numpy as np
from bs4 import BeautifulSoup
from free_paid_experience_report import md_section

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/免费付费体验_1722'
d=json.loads((OUT/'免费付费模型.json').read_text(encoding='utf-8'));ledger=np.load(OUT/'轨迹总账.npz')
checks=[]
def check(name,ok):checks.append({'name':name,'passed':bool(ok)})
near=lambda a,b:math.isclose(a,b,abs_tol=1e-6)
def q(v,p):return sorted(v)[max(0,math.ceil(len(v)*p)-1)]
check('four cases with free and three paid',d['order']==['free','small','general','optimal'] and d['cases']['free']['category']=='free' and all(d['cases'][k]['category']=='paid' for k in ['small','general','optimal']))
check('full trajectory ledger fingerprint',d['ledger_sha256']==hashlib.sha256((OUT/'轨迹总账.npz').read_bytes()).hexdigest())
for key in d['order']:
    z=d['cases'][key];s=ledger[key+'_stats'];days=ledger[key+'_days'];ms=ledger[key+'_milestones']
    check(key+' 2048 cash caps and exact split',len(s)==2048 and (s[:,0]<=z['cap']).all() and np.array_equal(s[:,2],s[:,3]+s[:,4]+s[:,5]))
    check(key+' all players free login and BP amount',np.array_equal(days[:,:,3].sum(axis=1),np.full(2048,14)) and np.array_equal(days[:,:,4].sum(axis=1),np.full(2048,50)))
    check(key+' all player bait ledger',np.array_equal(s[:,1]+s[:,17],64+s[:,15]+s[:,16]) and (s[:,15]<=196).all())
    check(key+' every day bait ledger',all(np.array_equal(days[:,j,0]+days[:,j,11],(days[:,j-1,11] if j else 0)+days[:,j,3]+days[:,j,4]+days[:,j,5]+days[:,j,6]) for j in range(7)))
    check(key+' period summaries from full ledger',all(near(z[k],s[:,i].mean()) for k,i in [('cash_cents',0),('fish',1),('coin',2),('ordinary',3),('base',4),('completion',5),('rounds',6),('actions',7)]))
    check(key+' target hit counts and per-fish values',near(z['target_hits_per_player'],s[:,12:15].sum(axis=1).mean()) and near(z['coin_per_fish_weighted'],s[:,2].sum()/s[:,1].sum()))
    counts=[];post=[];intercounts=[]
    for coins in s[:,2]:
        left=int(coins);n=0
        for price,limit in [(320,3),(800,7)]:
            for _ in range(limit):
                if left>=price:left-=price;n+=1
                else:break
        counts.append(n);post.append(left>=2800)
        left=int(coins)-(2800 if coins>=2800 else 0);n=0
        for price,limit in [(320,3),(800,7)]:
            for _ in range(limit):
                if left>=price:left-=price;n+=1
                else:break
        intercounts.append(n)
    e=z['exchange']
    check(key+' card-first wallet outcomes',near(np.mean(counts),e['cards_first']['mean_cards']) and near(np.mean(post),e['cards_first']['interaction_after_cards_rate']) and [q(counts,p) for p in [.1,.5,.9]]==e['cards_first']['card_p10_p50_p90'])
    check(key+' alternative interaction-first wallet outcomes',near(np.mean(intercounts),e['interaction_first']['mean_cards']) and [q(intercounts,p) for p in [.1,.5,.9]]==e['interaction_first']['card_p10_p50_p90'])
    check(key+' independent exchange thresholds',all(near(rate,(s[:,2]>=int(g)).mean()) for g,rate in e['independent_coin_goal_reach'].items()))
    for j,rec in enumerate(z['cash_to_coin_goals']):
        ok=ms[:,j,0]>=0
        assert near(ok.mean(),rec['reach_rate'])
        if ok.any():assert near(ms[ok,j,0].mean()/100,rec['mean_cash_usd_among_reached'])
    check(key+' incremental fish, hits, rounds, coins vs free',all(near(delta,z[k]-d['cases']['free'][k]) for k,delta in z['increment_vs_free'].items()))
    rep=z['representative'];trace=rep['batches'];oldfish=0;oldcoin=0
    for i,t in enumerate(trace):
        assert t['action']==i+1 and t['fish_before']==oldfish and t['fish_after']==oldfish+t['batch']
        assert t['coin_cumulative']==oldcoin+t['ordinary']+t['base']+t['completion']
        assert t['cash_cents']<=z['cap'] and (t['completion']>0)==bool(t['round_complete'])
        assert t['level']==max(v['level'] for v in d['levels'] if v['threshold']<=oldfish)
        oldfish=t['fish_after'];oldcoin=t['coin_cumulative']
    check(key+' representative receipt and all batches',oldfish==rep['stats']['fish'] and oldcoin==rep['stats']['coin'] and sum(x['unit_cents']*x['n'] for x in rep['purchases'])==rep['stats']['cash_cents'])
check('free means zero paid content for every sample',(ledger['free_stats'][:,0]==0).all() and (ledger['free_stats'][:,16]==0).all() and not d['cases']['free']['representative']['purchases'])
check('fixed small and general receipts in every sample',(ledger['small_stats'][:,0]==998).all() and (ledger['general_stats'][:,0]==17496).all())
check('no full-card cap bypass assumption',max(z['cap'] for z in d['cases'].values())<18694)
html=BeautifulSoup((ROOT/'正式值_给98_20261109.html').read_text(encoding='utf-8'),'html.parser')
check('HTML embeds new complete model',json.loads(html.select_one('#fishing-experience-data').get_text())==d)
panel=html.select_one('#panel-experience');text=panel.get_text(' ',strip=True)
check('four visible first-day batch curves',len(panel.select('svg[role=img]'))==4 and text.count('下图是首日逐批曲线')==4)
check('totals before details and 50 percent proposal',text.index('总表：路径')<text.index('一、免费路径')<text.index('二、付费路径')<text.index('六、看完体验'))
check('paid only comparison and no double-spend claims',all(x in text for x in ['付费美元比较只在这一类里做','不能把两种选择的所得相加','0免费鱼饵','不是玩家行为实测均值','不是每个兑换目标都花钱最少','没有最终定数']))
md=(ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8')
check('MD exact new report binding',md_section().strip() in md)
result={'checks':checks,'passed':all(x['passed'] for x in checks),'trajectories':8192,'html_sha256':hashlib.sha256((ROOT/'正式值_给98_20261109.html').read_bytes()).hexdigest()}
(OUT/'核对结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':result['passed'],'checks':len(checks),'trajectories':8192,'failed':[x for x in checks if not x['passed']]},ensure_ascii=False))
raise SystemExit(0 if result['passed'] else 1)
