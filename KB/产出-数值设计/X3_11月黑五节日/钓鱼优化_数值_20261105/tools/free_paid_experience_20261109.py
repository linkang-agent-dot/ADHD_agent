"""17:22四种情况：免费、小额、同预算中大额一般/优化；只追加体验草案。"""
from pathlib import Path
import json,csv,hashlib
import numpy as np
from fishing_experience_20261109 import run,inputs,summarize,STATS,TRACE

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/免费付费体验_1722'
GOALS=[320,800,2800,4960,6560,7760,9360]
N=2048;SEED=20261201

def card_cost(n):return 320*min(n,3)+800*max(n-3,0)

def redeem(coins):
    # With the <$186.94 budget no player can buy all six sequential achievement packs.
    # At most 3 paid achievement + 6 collection cards = 9; ten shop cards cannot reach 20.
    prices=np.array([card_cost(n) for n in range(11)])
    cards=np.searchsorted(prices,coins,side='right')-1
    left=coins-prices[cards]
    after_interaction=coins-np.where(coins>=2800,2800,0)
    inter_cards=np.searchsorted(prices,after_interaction,side='right')-1
    return {'independent_coin_goal_reach':{str(g):float((coins>=g).mean()) for g in sorted(set(GOALS+[640,960]))},
            'cards_first':{'mean_cards':float(cards.mean()),'card_p10_p50_p90':np.quantile(cards,[.1,.5,.9],method='inverted_cdf').tolist(),
                           'interaction_after_cards_rate':float((left>=2800).mean()),'mean_remainder_after_cards':float(left.mean())},
            'interaction_first':{'interaction_rate':float((coins>=2800).mean()),'mean_cards':float(inter_cards.mean()),
                                 'card_p10_p50_p90':np.quantile(inter_cards,[.1,.5,.9],method='inverted_cdf').tolist()}}

def calculate():
    active=ROOT/'收口_20261109/ACTIVE_NUMERIC_POLICY.json'
    if active.exists() and json.loads(active.read_text(encoding='utf-8')).get('revision')=='BASIS_1846':
        from fishing_basis_paths_20261109 import main as build_current
        return build_current()
    OUT.mkdir(exist_ok=True)
    _,levels,_,cost,args=inputs();limits=args[10]
    def quota(ids):
        q=np.zeros(len(limits),np.int64)
        for k in ids:q[k]=1
        return q
    full=limits.copy()
    def sample(n,seed,policy,cap,q,trace=-1):
        ms=np.full((n,len(GOALS),3),-1,np.int64)
        raw=run(n,seed,np.array(policy,np.int64),0,*args,trace_player=trace,
                budget_cents=cap,purchase_quota=q,milestones=ms)
        return raw,ms
    # Same candidate strategy family, new budget. This objective is period income, not minimum cost per goal.
    screen=[]
    for i,p in enumerate(cost['policies']):
        raw,_=sample(128,20261181,p,17496,full)
        screen.append(float(raw[0][:,2].mean()))
        if i%24==0:print('paid candidate',i,flush=True)
    winner=int(np.argmax(screen))
    specs=[
        {'key':'free','label':'免费','category':'free','policy':[0,0,1,0,0],'cap':0,'quota':quota([]),
         'plan':'只用每日登录、免费BP及钓到后首次图鉴返饵；不买竿、BP、成就、存钱罐或补给。'},
        {'key':'small','label':'小额付费','category':'paid','policy':[1,1,1,0,0],'cap':998,'quota':quota([0,12]),
         'plan':'先用当前免费饵，缺饵买$4.99最低鱼竿（送5饵），再买$4.99常规补给25饵，合$9.98；×5批量。'},
        {'key':'general','label':'中大额·一般购买','category':'paid','policy':[4,1,1,0,0],'cap':17496,'quota':quota([0,1,2,16]),
         'plan':'缺饵按$4.99→$19.99→$49.99逐档买满三档鱼竿，再买1个$99.99常规补给（500饵、10辅助）；合$174.96，按已买竿1/5/10/50批量。'},
        {'key':'optimal','label':'中大额·收益优化','category':'paid','policy':cost['policies'][winner],'cap':17496,'quota':full,
         'plan':'同$174.96整期预算上限；在102条合法购买/操作策略中选总鱼币最多者，实际支出与购买内容单列，不冒称全局最优或兑换最低价。'}]
    cases={};ledger={}
    for s in specs:
        raw,ms=sample(N,SEED,s['policy'],s['cap'],s['quota'])
        stats,days=raw[:2];z=summarize(stats,days,s['cap'])
        ledger[s['key']+'_stats']=stats;ledger[s['key']+'_days']=days;ledger[s['key']+'_milestones']=ms
        z.update({k:s[k] for k in ['label','category','plan','policy','cap']})
        z['purchase_quota']=s['quota'].tolist()
        z['target_hits_per_player']=float(stats[:,12:15].sum(axis=1).mean())
        z['coin_p10_p50_p90']=np.quantile(stats[:,2],[.1,.5,.9]).tolist()
        z['coin_per_fish_weighted']=float(stats[:,2].sum()/stats[:,1].sum())
        z['ordinary_coin_per_fish_weighted']=float(stats[:,3].sum()/stats[:,1].sum())
        z['exchange']=redeem(stats[:,2])
        z['cash_to_coin_goals']=[]
        for j,g in enumerate(GOALS):
            reached=ms[:,j,0]>=0
            z['cash_to_coin_goals'].append({'coin_goal':g,'reach_rate':float(reached.mean()),
                'mean_cash_usd_among_reached':float(ms[reached,j,0].mean()/100) if reached.any() else None,
                'mean_fish_among_reached':float(ms[reached,j,1].mean()) if reached.any() else None,
                'mean_day_among_reached':float(ms[reached,j,2].mean()) if reached.any() else None})
        idx=int(np.argmin(abs(stats[:,2]-np.median(stats[:,2]))))
        rep,rms=sample(1,SEED+idx*1009,s['policy'],s['cap'],s['quota'],0)
        assert np.array_equal(rep[0][0],stats[idx]) and np.array_equal(rep[1][0],days[idx])
        z['representative']={'sample_index':idx,'seed':SEED+idx*1009,'policy':s['policy'],
            'stats':dict(zip(STATS,map(float,rep[0][0]))),'batches':[dict(zip(TRACE,map(int,t))) for t in rep[2]],
            'purchases':[{'sku':cost['catalog'][j]['sku'],'name':cost['catalog'][j]['name'],'n':int(n),'unit_cents':cost['catalog'][j]['cents']} for j,n in enumerate(rep[3]) if n]}
        with (OUT/(s['key']+'_逐批.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=TRACE);w.writeheader();w.writerows(z['representative']['batches'])
        cases[s['key']]=z
        print(s['key'],round(z['cash_cents']/100,4),round(z['fish'],3),round(z['rounds'],3),round(z['coin'],3),flush=True)
    f=cases['free']
    for k,z in cases.items():
        z['increment_vs_free']={x:z[x]-f[x] for x in ['fish','rounds','coin','target_hits_per_player']}
    prior=json.loads((ROOT/'收口_20261109/钓鱼体验曲线_1721/体验模型.json').read_text(encoding='utf-8'))
    np.savez_compressed(OUT/'轨迹总账.npz',**ledger)
    result={'version':'20261109_1722_free_paid','proposal':prior['proposal'],'valuation':prior['valuation'],
            'ledger_sha256':hashlib.sha256((OUT/'轨迹总账.npz').read_bytes()).hexdigest(),
            'normal':prior['normal'],'levels':levels,'cases':cases,'order':[s['key'] for s in specs],
            'seed':SEED,'players_per_case':N,'paid_screen':{'policies':102,'samples_each':128,'seed':20261181,'winner':winner,'objective':'maximise period fish coins at USD174.96 cap'},
            'conditions':['四条是明确可执行购买情景，不是X3实测付费人群均值；中大额一般改为用户指定三档鱼竿+常规补给，不再把17:21P2竿档混合当四种情况之一。',
                '均100%成功、7天其他任务做满、按已达BP逐级领奖，首次返饵钓到才给；没有真实操作耗时数据，不预测在线时长。',
                '免费只有登录14+免费BP50+首次图鉴返饵；其他任务给XP已转化为BP，不重复加饵。当前成就是付费礼包，图鉴阶段奖为卡/信物，无额外免费饵。',
                '最优是本期总币优化，不是单个兑换目标最低现金；门槛美元表是预定路线首次达到币门槛时已付现金，仅对达成样本取均值，不是保证报价。',
                '卡先买320档最多3张，再800档最多7张；兑换是同一钱包。互动单独门槛与买卡后互动概率分别展示，不能把二者同时当免费或必得。',
                '本次预算低于六档付费成就总价186.94美元，最多得到3张付费成就卡+6张图鉴卡，未达到20张满级，不会因再买10张卡而触发满级禁兑。皮肤只最高竿/全购；互动使用前置仍待其他窗口定义。',
                '50%数量及史诗135的1币尾差仍仅体验建议，待用户看后定最终数；不覆盖旧17:18正式模型或旧兑换报价。'],
            'source':{'prior_experience_sha256':hashlib.sha256((ROOT/'收口_20261109/钓鱼体验曲线_1721/体验模型.json').read_bytes()).hexdigest(),
                      'cost_catalog_sha256':hashlib.sha256((ROOT/'收口_20261109/兑换美元成本/兑换美元成本_模型.json').read_bytes()).hexdigest()}}
    (OUT/'免费付费模型.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':calculate()
