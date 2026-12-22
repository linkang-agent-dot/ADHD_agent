"""3791 proposal calculator. Reads R6/source snapshots; writes this proposal directory only.
No configuration, Git refs, Unity, server or iGame mutations. Monetary values are gems.
"""
from pathlib import Path
from collections import defaultdict, Counter
import ast, csv, hashlib, io, json, math, os, subprocess
import numpy as np

OUT = Path(__file__).resolve().parents[1]
BASE = OUT.parent
WT = Path(r'C:\x3p-wt-slot-r6-20261104')
TSV = WT/'gdconfig/tsv'
GPU = 500
snapshot = {}

def sha(raw): return hashlib.sha256(raw).hexdigest()
def source(path):
    path=Path(path); raw=path.read_bytes(); snapshot[str(path)]=sha(raw); return raw
def table(name, key='ID'):
    rr=list(csv.reader(io.StringIO(source(TSV/name).decode('utf-8-sig')),delimiter='\t'))
    hi=next(i for i,r in enumerate(rr) if r and r[0]==key)
    return [dict(zip(rr[hi],r)) for r in rr[hi+1:] if r and r[0] and r[0][0].isdigit()]
def dump(name, value):
    (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def csvout(name, fields, rows):
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)

unit_path=Path(r'C:\ADHD_agent\KB\方法论\tools\x3_pack_rate_compare.py')
tree=ast.parse(source(unit_path).decode('utf-8-sig'))
node=next(n.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='UNIT' for x in n.targets))
unit={k.value:float(v.value) for k,v in zip(node.keys,node.values) if isinstance(k,ast.Constant) and isinstance(v,ast.Constant) and isinstance(v.value,(int,float))}
assert unit['52003']==1000 and unit['19003']==500 and unit['55101']==125
rewards=defaultdict(list)
for r in table('Reward__Reward.tsv'): rewards[r['RewardID']].append(r)
items={r['ID']:r for r in table('Item__Item.tsv')}
select_box=[{'item':r['ItemID'],'qty':int(r['MinNum']),'unit':unit[r['ItemID']]} for r in rewards['1506']]
box_value=max(r['qty']*r['unit'] for r in select_box)
assert box_value==3200
unit['4302']=box_value
coin_unit=unit['19003']/80
assert coin_unit==unit['52003']/160==unit['55101']*4/80==6.25
# Ordinary currency is valued through its finite shop; core/cosmetics never enter gem ROI.
unit['COIN']=coin_unit; unit['CORE']=0
random_box=[(20,700),(40,250),(80,50)]
random_box_coin=sum(n*w for n,w in random_box)/1000
unit['BOX']=random_box_coin*coin_unit

original=json.loads(source(BASE/'_sources/p2_slot_config_2188_rows_20261029T170523Z.json').decode('utf-8-sig'))['matches']
proposed={
 (1,0): [('COIN',10)],
 (2,1): [('BOX',1)], (3,1): [('BOX',2)],
 (2,2): [('19003',1)], (3,2): [('19003',3)],
 (2,3): [('4302',1)], (3,3): [('4302',2)],
 (2,4): [('COIN',25)], (3,4): [('COIN',60)],
 (2,5): [('52003',1)], (3,5): [('52003',2)],
 (2,6): [('CORE',1)], (3,6): [('CORE',3)],
}
rows=[]; aggregate=defaultdict(lambda:{'weight':0,'rows':0}); ev=defaultdict(float)
for r in original:
    f=r['fields']; symbols=json.loads(f['A_ARR_symbols']); c=Counter(symbols); same=max(c.values())
    sym=c.most_common(1)[0][0] if same>1 else 0; key=(same,sym)
    weight=int(r['weight_from_component_21219742']); p=weight/1_000_000
    aggregate[key]['weight']+=weight; aggregate[key]['rows']+=1
    for item,n in proposed[key]: ev[item]+=p*n
    rows.append({'result_id':int(f['A_INT_id']),'symbols':','.join(map(str,symbols)), 'weight':weight,'probability':p,'same':same,'symbol':sym,'reward_alias':f'R_{same}_{sym}','items':';'.join(f'{i}*{n}' for i,n in proposed[key])})
assert len(rows)==216 and len({r['symbols'] for r in rows})==216 and sum(r['weight'] for r in rows)==1_000_000
assert len(aggregate)==13
ev['COIN']+=ev.pop('BOX')*random_box_coin
main_ev=sum(n*unit[i] for i,n in ev.items())
expected_score=sum(a['weight']/1e6*{1:1,2:3,3:5}[k[0]] for k,a in aggregate.items())
assert abs(expected_score-2.95985)<1e-9
groups=[{'same':k[0],'symbol':k[1],**a,'probability':a['weight']/1e6,'reward':proposed[k]} for k,a in sorted(aggregate.items())]
csvout('_216结果对照.csv',list(rows[0]),rows)

stages=[
 (50,[('COIN',20)]),(150,[('19003',1)]),(300,[('CORE',10)]),
 (600,[('COIN',100)]),(1200,[('19003',2),('CORE',30)]),
 (2400,[('5304405',1),('CORE',60)]),(3000,[('CORE',80)]),
 (3600,[('5304403',1),('CORE',100)]),(4800,[('CORE',120)])]
packs=[{'usd':4.99,'price_id':'105','coins':30,'gems':2500,'vip_items':25,'daily_limit':1},
 {'usd':9.99,'price_id':'107','coins':60,'gems':5000,'vip_items':50,'daily_limit':1},
 {'usd':19.99,'price_id':'111','coins':120,'gems':10000,'vip_items':100,'daily_limit':1},
 {'usd':49.99,'price_id':'116','coins':300,'gems':25000,'vip_items':250,'daily_limit':1},
 {'usd':99.99,'price_id':'115','coins':600,'gems':50000,'vip_items':500,'daily_limit':2}]
def stage_rewards(cost):
    out=defaultdict(float)
    for gate, rs in stages:
        if cost>=gate:
            for i,n in rs: out[i]+=n
    return dict(out)

# Coin prices use an explicitly designed shop, not an assumed cash price for new currencies.
shop=[{'item':'19003','qty':1,'cost':80,'limit':20},
 {'item':'55101','qty':4,'cost':80,'limit':25},
 {'item':'55100','qty':10,'cost':80,'limit':25},
 {'item':'52003','qty':1,'cost':160,'limit':10}]
shop_cap_cost=sum(r['cost']*r['limit'] for r in shop)
shop_cap_value=sum(unit[r['item']]*r['qty']*r['limit'] for r in shop)
def exchange_value(c):
    # All finite shelves are equal value/coin. Fractional relaxation is an explicit upper bound.
    return min(c,shop_cap_cost)*coin_unit+max(0,c-shop_cap_cost)*250/80

# Actual seven-day paid supply cap; each paid pack refreshes only once per UTC day.
max_paid=sum(p['coins']*p['daily_limit']*7 for p in packs)
max_usd=sum(p['usd']*p['daily_limit']*7 for p in packs)
free=5*7; max_consumed=(max_paid+free)//5*5

def cheapest(target):
    # Bounded seven-day purchasing, 30-coin units; free daily pack is claimed on all seven days.
    total=max_paid//30; dp=[math.inf]*(total+1); dp[0]=0; routes=[None]*(total+1); routes[0]=[0]*5
    for j,p in enumerate(packs):
        for _ in range(p['daily_limit']*7):
            step=p['coins']//30; cents=round(p['usd']*100)
            for t in range(total,step-1,-1):
                if dp[t-step]+cents<dp[t]:
                    dp[t]=dp[t-step]+cents; routes[t]=routes[t-step].copy();routes[t][j]+=1
    t=min(range(max(0,math.ceil((target-free)/30)),total+1),key=lambda i:dp[i])
    return {'consumption_target':target,'usd':dp[t]/100,'paid_coins':t*30,'free_coins':free,'pack_counts':routes[t]}

# Monte Carlo models the exact sequential unlock order, without retroactive symbol collection.
# Seed is research-only; runtime has no forced-result/seed facility.
rng=np.random.default_rng(379120261104)
weights=np.array([r['weight']/1e6 for r in rows]); symbols=np.array([[int(x) for x in r['symbols'].split(',')] for r in rows],dtype=np.int16)
core=np.array([dict(proposed[(r['same'],r['symbol'])]).get('CORE',0) for r in rows])
daily_symbols=[4,6,2,1,3,5]; daily_targets=[1,3,3,2,2,2]; daily_coins=np.array([10,10,15,15,20,30])
def daily_sim(spins_per_day,multiplier=1,trials=20000):
    progress=np.zeros((trials,6),dtype=np.int32)
    for _ in range(spins_per_day):
        idx=rng.choice(216,size=trials,p=weights); sy=symbols[idx]
        # True ApplySymbols traverses distinct symbols by first occurrence in the result.
        for pos in range(3):
            current=sy[:,pos]; distinct=np.ones(trials,dtype=bool)
            for prev in range(pos):distinct &= current!=sy[:,prev]
            for task,(s,target) in enumerate(zip(daily_symbols,daily_targets)):
                unlocked=np.ones(trials,dtype=bool) if task==0 else progress[:,task-1]>=daily_targets[task-1]
                hit=distinct & (current==s) & unlocked & (progress[:,task]<target)
                progress[hit,task]+=(sy[hit]==s).sum(axis=1)*multiplier
    completed=progress>=np.array(daily_targets)
    out=completed@daily_coins
    return {'spins_per_day':spins_per_day,'multiplier':multiplier,'trials':trials,'mean_coins':float(out.mean()),'full_completion_probability':float(completed.all(axis=1).mean()),'task_completion_probabilities':completed.mean(axis=0).tolist()}
daily_models={n:daily_sim(n) for n in [1,9,10,34,35,103,104]}

def core_sim(multiplier,trials=100000):
    gained=np.zeros(trials,dtype=np.int32); first_core=np.zeros(trials,dtype=np.int32); first_full=np.zeros(trials,dtype=np.int32)
    for n in range(1,4800//(5*multiplier)+1):
        used=n*5*multiplier;idx=rng.choice(216,size=trials,p=weights);gained+=core[idx]*multiplier
        cumulative=stage_rewards(used).get('CORE',0)
        hit=(first_core==0)&(gained+cumulative>=400); first_core[hit]=used
        hit=(first_full==0)&(gained+cumulative>=400)&(used>=3600);first_full[hit]=used
    assert np.all(first_core>0) and np.all(first_full>0)
    return {'multiplier':multiplier,'trials':trials,'core_target':400,'core_first_consumption_p10_p50_p90_p99':np.quantile(first_core,[.1,.5,.9,.99]).tolist(),'full_set_first_consumption_p10_p50_p90_p99':np.quantile(first_full,[.1,.5,.9,.99]).tolist(),'full_by_3600':float((first_full<=3600).mean()),'hard_pity_consumption':4800}

scenarios=[]
for label,pidx,qty in [('中R预算情景',3,1),('大R预算情景',3,4),('超R预算情景',4,6)]:
    p=packs[pidx];usd=p['usd']*qty;paid=p['coins']*qty;consumed=(paid+free)//5*5;spins=consumed//5
    daily=spins//7;extra=spins%7
    # 7-day cadence is a design scenario, not observed player behavior.
    if daily not in daily_models:daily_models[daily]=daily_sim(daily)
    if daily+1 not in daily_models:daily_models[daily+1]=daily_sim(daily+1)
    daily_mean=(7-extra)*daily_models[daily]['mean_coins']+extra*daily_models[daily+1]['mean_coins']
    sr=stage_rewards(consumed); earned={i:spins*n for i,n in ev.items()}
    ordinary=earned.get('COIN',0)+sr.get('COIN',0)+daily_mean
    direct=sum(earned.get(i,0)*unit[i] for i in ['19003','4302','52003'])+sum(sr.get(i,0)*unit.get(i,0) for i in ['19003','4302','52003'])
    material_upper=direct+exchange_value(ordinary)
    gems=p['gems']*qty;vip=p['vip_items']*qty
    scenarios.append({'label':label,'usd':round(usd,2),'paid_coins':paid,'free_coins':free,'consumed_coins':consumed,'spins_x1':spins,'rank_score_mean':spins*expected_score,'main_expected_items':earned,'stage_rewards':sr,'daily_expected_ordinary_coin':daily_mean,'ordinary_coin_mean':ordinary,'exchange_value_upper':exchange_value(ordinary),'material_value_upper':material_upper,'gems':gems,'vip_items':vip,'vip_value':vip*unit['2022'],'roi_excluding_vip_upper':(material_upper+gems)/(usd*GPU),'roi_including_vip_upper':(material_upper+gems+vip*unit['2022'])/(usd*GPU),'cosmetics_not_valued':[i for i in sr if i.startswith('530')]})

# Pack supply benchmark: exact same currency unit price at the $4.99 shovel anchor.
prices={r['Id']:r for r in table('Pack__PackPrice.tsv','Id')}
allpacks={r['ID']:r for r in table('Pack__Pack.tsv')}
pack_bench=[]
for pid in ['13701','13702','13703','13704','13705','130063','130064','130065','130066','130067','13017','13018','13019','13020']:
    p=allpacks[pid]; rr=rewards[p['Content']]
    pack_bench.append({'id':pid,'name':p['Name'],'usd':int(prices[p['Price']]['Dollar'])/100,'items':{r['ItemID']:int(r['MinNum'] or 0) for r in rr},'buy_count':p['BuyCount']})

result={'status':'PROPOSAL_ONLY_NOT_APPROVED_NOT_CONFIGURED','GPU':GPU,'valuation':'transaction UNIT; 4302=max Reward1506; VIP separate sensitivity; cosmetics/core not priced','unit':{i:unit[i] for i in ['1002','2022','19003','52003','55100','55101','55102','11004','4302','COIN','CORE','BOX']},'box_4302_options':select_box,'random_box':random_box,'random_box_coin_ev':random_box_coin,'groups':groups,'main_ev_items_per_spin':dict(ev),'main_ev_gems_per_spin_upper':main_ev,'main_ev_gems_per_consumed_coin_upper':main_ev/5,'main_roi_at_30coin_4_99_upper':main_ev/5/(4.99/30*GPU),'score_mean_per_spin':expected_score,'packs':packs,'stages':stages,'shop':shop,'shop_cap_cost':shop_cap_cost,'shop_cap_value':shop_cap_value,'daily_models':daily_models,'core_models':[core_sim(1),core_sim(10)],'scenarios':scenarios,'cheapest_7day_paths':[cheapest(n) for n in [2400,3600,4800]],'cap_7day':{'paid_coins':max_paid,'free_coins':free,'usd':round(max_usd,2),'consumed_coins':max_consumed,'spins':max_consumed//5,'main_expected':{i:max_consumed//5*n for i,n in ev.items()},'stage_reward':stage_rewards(max_consumed),'daily_ordinary_coin_max':700,'main_per_item_hard_max_not_simultaneous':{'19003':max_consumed//5*3,'4302':max_consumed//5*2,'52003':max_consumed//5*2,'CORE':max_consumed//5*3,'COIN_after_boxes':max_consumed//5*160}},'pack_benchmarks':pack_bench}
dump('计算结果.json',result)
for n in ['ActvSlotMachine__ActvSlotMachine.tsv','ActvSlotMachineReward__ActvSlotMachineReward.tsv','ActvSlotMachineDailyTask__ActvSlotMachineDailyTask.tsv','ActvTask__ActvTask.tsv','Rank__RankCfg.tsv','Rank__RankRewardSlotCfg.tsv','ActvOnline__ActvOnline.tsv','ActvExchange__ActvExchange.tsv','Hero__HeroSkin.tsv']:
    table(n)
def git(*args):
    r=subprocess.run(['git','-C',str(WT),*args],capture_output=True,env=dict(os.environ,GIT_OPTIONAL_LOCKS='0'));assert r.returncode==0,r.stderr;return r.stdout.decode('utf-8').strip()
changed=[p for p,s in snapshot.items() if sha(Path(p).read_bytes())!=s]
assert not changed,changed
dump('来源与冻结.json',{'worktree_read_only':str(WT),'head':git('rev-parse','HEAD'),'branch':git('branch','--show-current'),'source_hashes':snapshot,'source_changed_during_run':changed,'source_files_modified':False,'proposal_script_sha256':sha(Path(__file__).read_bytes()),'rng_seed':379120261104,'mc_is_runtime_evidence':False})
print(json.dumps({'ev_gems_per_spin':main_ev,'core_per_spin':ev['CORE'],'scenarios':[{k:s[k] for k in ['label','usd','consumed_coins','roi_including_vip_upper','roi_excluding_vip_upper']} for s in scenarios],'pity_paths':result['cheapest_7day_paths'],'core_models':result['core_models']},ensure_ascii=False,indent=2))
