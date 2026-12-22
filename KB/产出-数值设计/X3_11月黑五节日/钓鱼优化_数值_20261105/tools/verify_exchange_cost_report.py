"""兑换成本交付核对：现金账、限购前置、源分布和全部商店列。"""
from pathlib import Path
import collections,hashlib,json,math
from bs4 import BeautifulSoup
from exchange_cost_report import md_section
from target_rewards import reward_record
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'收口_20261109/兑换美元成本'
d=json.loads((OUT/'兑换美元成本_模型.json').read_text(encoding='utf-8'))
m=json.loads((ROOT/'evidence/model.json').read_text(encoding='utf-8'))
checks=[]
def check(name,ok):checks.append({'name':name,'passed':bool(ok)})
check('original scenario unchanged',hashlib.sha256((ROOT/'收口_20261109/整期路径_试算.json').read_bytes()).hexdigest()==d['source_current_scenario_sha256'])
check('model snapshot unchanged',hashlib.sha256((ROOT/'evidence/model.json').read_bytes()).hexdigest()==d['source_original_model_sha256'])
check('no direct fish-coin packages omitted',all('9201077' not in p['contents'] for p in m['packs']))
check('single farm first-catch rebate 196',sum(f['bait'] for f in m['fish'] if f['farm']==21760001)==196)
source=json.loads((ROOT/'evidence/reused_rod.json').read_text(encoding='utf-8'))['data']
counts=collections.Counter()
for z in source:counts[int(z['rod'])]+=int(z['payers'])
groups=[counts[1],counts[2]+counts[3],counts[4]+counts[5],counts[6]]
check('P2 pooled payer-period denominator',sum(groups)==2997==d['general_basis']['P2_paid_participants'])
check('P2 exact mapped weights',np.allclose(np.array(groups)/sum(groups),d['general_basis']['mapped_weights']))
catalog={p['sku']:p for p in d['catalog']}
purchase_examples=0
for row in d['rows']:
    for label in ['optimal','general']:
        stat=row[label]
        if stat['mean_cash_usd'] is None:
            check(row['goal']+' '+label+' no invented cost',stat['reach_rate']==0 and not stat['portfolios'])
            continue
        assert stat['p90_cash_usd']>=stat['p50_cash_usd']>=0
        if not row['goal_kind']:assert stat['mean_wallet']>=row['coin_target']
        else:assert stat['mean_cash_usd']>=186.94
        for p in stat['portfolios']:
            purchase_examples+=1
            plan={z['sku']:z['count'] for z in p['purchases']}
            cash=0
            for sku,n in plan.items():
                assert 0<n<=catalog[sku]['limit']
                cash+=catalog[sku]['cents']*n
            assert math.isclose(cash/100,p['cash_usd'],abs_tol=1e-8)
            if plan.get('4903089',0):assert not any(plan.get(sku,0) for sku in ['4903086','4903087','4903088'])
            if plan.get('4903087',0):assert plan.get('4903086',0)==1
            if plan.get('4903088',0):assert plan.get('4903087',0)==1
            for j in range(2,7):
                if plan.get('NEW_ACH_'+str(j),0):assert plan.get('NEW_ACH_'+str(j-1),0)==1
check('all stored example cash sums, limits, rod and achievement prerequisites',purchase_examples>0)
screen=np.load(OUT/'策略筛选_均值现金.npz')
check('screening matrix includes 102 policies',screen['mean_cost'].shape==(102,len(d['rows'])))
for i,row in enumerate(d['rows']):assert row['optimal_policy_id']==int(np.argmin(screen['mean_cost'][:,i]))
check('chosen policies match declared ex-ante screening',True)
html=BeautifulSoup((ROOT/'正式值_给98_20261109.html').read_text(encoding='utf-8'),'html.parser')
embedded=json.loads(html.select_one('#fishing-exchange-data').get_text())
check('embedded cost data identical',embedded==d)
lookup={r['coin_target']:r for r in d['rows'] if r['goal_kind']==0}
def expected(stat):return '当前限购样本未达' if stat['mean_cash_usd'] is None else f"约${stat['mean_cash_usd']:.2f}"
tables=html.select('#panel-shop table')
for t,amounts in [(tables[0],[320,800,2800]),(tables[1],[z['x3_price'] for z in m['exchange']])]:
    rows=t.select('tbody tr');assert len(rows)==len(amounts)
    for row,amount in zip(rows,amounts):
        cells=row.find_all('td');r=lookup[amount]
        assert cells[-2].get_text(strip=True).startswith(expected(r['optimal']))
        assert cells[-1].get_text(strip=True).startswith(expected(r['general']))
check('23 exchange slots have optimal/general dollar columns',True)
md=(ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8')
check('recomputed cost chapter exactly bound to current model',('## 8.'+md.split('## 8.',1)[1]).strip()==md_section(d).strip())
check('new target allocation used in cost simulation',d['target_amounts']==reward_record())
check('2800 correctly refers to interaction', '2800币是新制作的皮肤互动道具' in html.select_one('#panel-exchange-cost').get_text())
check('success, independence and non-global-optimum boundaries present',all(s in md for s in ['100%成功钓获','从零余额独立计算','不是全局理论最优','不是P2真实订单序列']))
result={'checks':checks,'purchase_examples_verified':purchase_examples,'passed':all(z['passed'] for z in checks),
        'html_sha256':hashlib.sha256((ROOT/'正式值_给98_20261109.html').read_bytes()).hexdigest(),
        'cost_model_sha256':hashlib.sha256((OUT/'兑换美元成本_模型.json').read_bytes()).hexdigest()}
(OUT/'交付核对.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':result['passed'],'checks':len(checks),'purchase_examples':purchase_examples,'failed':[z for z in checks if not z['passed']]},ensure_ascii=False))
raise SystemExit(0 if result['passed'] else 1)
