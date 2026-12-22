"""体验模型的资源账、轨迹、普通期望和交付绑定；不重跑模拟。"""
from pathlib import Path
import json,hashlib,math
from bs4 import BeautifulSoup
from fishing_experience_report import md_section

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/钓鱼体验曲线_1721'
d=json.loads((OUT/'体验模型.json').read_text(encoding='utf-8'));checks=[]
def check(name,ok):checks.append({'name':name,'passed':bool(ok)})
near=lambda a,b:math.isclose(a,b,abs_tol=1e-6)
p=d['proposal'];check('draft round budgets conserved',p['round_total']==[68,135,270] and all(2*p['first_two'][i]+p['last_base'][i]+p['completion_extra'][i]==p['round_total'][i] for i in range(3)))
check('50 percent with explicit odd-budget rounding',p['base_total']==[34,67,135] and p['completion_extra']==[34,68,135] and '49.63%' in p['rounding'] and p['status'].startswith('EXPERIENCE_REVIEW_ONLY'))
for z in d['normal']:
    assert near(z['coin_per_action'],z['coin_per_fish']*z['batch'])
    assert z['point_ev']*z['multiplier']*z['batch']-1-1e-6<=z['coin_per_action']<=z['point_ev']*z['multiplier']*z['batch']+1e-6
    if z['multiplier'] in [1,2]:assert near(z['coin_per_fish'],z['point_ev']*z['multiplier'])
check('40 analytical ordinary rows obey action rounding and exact integer-multiplier EV',len(d['normal'])==40)
check('ordinary EV endpoints match pool',near(d['normal'][0]['point_ev'],2.2) and near(d['normal'][-1]['point_ev'],3.125))
cost=json.loads((ROOT/'收口_20261109/兑换美元成本/兑换美元成本_模型.json').read_text(encoding='utf-8'))
cat={z['sku']:z for z in cost['catalog']}
for key in ['general','optimal']:
    z=d[key];days=z['daily'];r=d['representatives'][key];trace=r['batches']
    check(key+' budget and success ledger',z['cash_cents']<=9993 and near(z['coin'],z['ordinary']+z['base']+z['completion']))
    check(key+' daily cash/coin/round/operations sum to period',all(near(sum(day[k] for day in days),z[k]) for k in ['cash_cents','fish','coin','rounds','actions','shadow_ordinary']))
    check(key+' free 14+50 arrive over seven days',near(sum(x['login_bait'] for x in days),14) and near(sum(x['free_bp_bait'] for x in days),50) and days[0]['login_bait']+days[0]['free_bp_bait']<64)
    check(key+' total bait ledger',near(z['fish']+z['stock'],64+z['rebate_bait']+z['paid_bait']) and z['rebate_bait']<=196)
    check(key+' per-day resource count',all(near(x['fish']+x['stock'],(days[i-1]['stock'] if i else 0)+x['login_bait']+x['free_bp_bait']+x['rebate_bait']+x['paid_bait']) for i,x in enumerate(days)))
    check(key+' completed waits explicit censoring',all(0<w['reach_rate']<=1 and w['first_round_reach_rate']==1 for w in z['waits']) and z['waits'][0]['mean_fish_among_reached']<=z['waits'][1]['mean_fish_among_reached']<=z['waits'][2]['mean_fish_among_reached'])
    cash=sum(cat[x['sku']]['cents']*x['n'] for x in r['purchases'])
    check(key+' representative actual receipt',cash==r['stats']['cash_cents'] and all(x['n']<=cat[x['sku']]['limit'] for x in r['purchases']))
    oldcoin=0;oldshadow=0;oldfish=0;oldcash=0;rounds=0
    for i,t in enumerate(trace):
        assert t['action']==i+1 and t['fish_before']==oldfish and t['fish_after']==oldfish+t['batch']
        assert t['coin_cumulative']==oldcoin+t['ordinary']+t['base']+t['completion']
        assert t['shadow_cumulative']>=oldshadow and t['cash_cents']>=oldcash
        assert 1<=t['batch']<=([1,5,10,50][t['rod']] if key=='general' else (1 if d['optimal_policy'][1]==0 else [1,5,10,50][t['rod']]))
        level=max(x['level'] for x in d['levels'] if x['threshold']<=oldfish)
        assert t['level']==level and (t['completion']>0)==bool(t['round_complete'])
        if key=='general':assert t['cash_cents']<=9993*t['day']//7
        rounds+=t['round_complete'];oldcoin=t['coin_cumulative'];oldshadow=t['shadow_cumulative'];oldfish=t['fish_after'];oldcash=t['cash_cents']
    check(key+' every saved batch cash, level, cap, coin and event audit',oldcoin==r['stats']['coin'] and oldfish==r['stats']['fish'] and rounds==r['stats']['rounds'])
check('independent strategy screen separate from validation',d['screening']['policies']==102 and d['screening']['samples_each']==128 and d['screening']['validation_samples']==2048 and d['screening']['seed']!=d['screening']['validation_seed'])
check('old cost source unchanged',hashlib.sha256((ROOT/'收口_20261109/兑换美元成本/兑换美元成本_模型.json').read_bytes()).hexdigest()==d['source']['cost_model_sha256'])
s=BeautifulSoup((ROOT/'正式值_给98_20261109.html').read_text(encoding='utf-8'),'html.parser')
check('HTML embeds complete experience JSON',json.loads(s.select_one('#fishing-experience-data').get_text())==d)
panel=s.select_one('#panel-experience');text=panel.get_text(' ',strip=True)
check('curve before numerical split',text.index('1. 普通钓鱼')<text.index('4. 逐批收益曲线')<text.index('5. 再看50%建议'))
check('two real batch charts with first-round event markers',len(panel.select('svg[role=img]'))==2 and all(len(x.select('circle'))>=1 for x in panel.select('svg')))
check('proxy, censoring, value and final-review boundaries explicit',all(x in text for x in ['不是X3真实订单日志','右删失','不是最终定数','49.63%','用途价值','实际现金','操作次数']))
check('all-round averages labelled as including first round','所有已到达轮（含首轮）' in text and '后续所有已到达轮' not in text)
md=(ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8')
check('MD experience exact source',md_section().strip() in md)
check('history cost is not a 50-percent quote','17:18历史成本，非50%建议报价' in s.select_one('#panel-exchange-cost').get_text())
check('direct-linked budget and shop have their own history notices','17:18历史' in s.select_one('#panel-budget').get_text() and '不是50%建议的报价' in s.select_one('#panel-shop').get_text())
result={'checks':checks,'passed':all(x['passed'] for x in checks),'html_sha256':hashlib.sha256((ROOT/'正式值_给98_20261109.html').read_bytes()).hexdigest()}
(OUT/'核对结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']]},ensure_ascii=False))
raise SystemExit(0 if result['passed'] else 1)
