"""三目标白话说明：鱼名、实际奖励、同预算口径及文档绑定核对。"""
from pathlib import Path
import hashlib,json,math,re
from bs4 import BeautifulSoup
from target_rewards import reward_record

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/三目标白话'
d=json.loads((OUT/'同预算整期对比.json').read_text(encoding='utf-8'))
m=json.loads((ROOT/'evidence/model.json').read_text(encoding='utf-8'))
checks=[]
def check(name,ok):checks.append({'name':name,'passed':bool(ok)})
fish={f['id']:f for f in m['fish']}
check('example fish names, farm, points and first rebate',all(d['example']['fish'][i] in fish[f]['name'] and fish[f]['farm']==21760001 and fish[f]['point']==2 and fish[f]['bait']==3 for i,f in enumerate(d['example']['fish_ids'])))
check('example actual rewards add to 68',d['example']['default_rod_reward']==[2,2,64] and sum(d['example']['default_rod_reward'])==d['example']['round_total']==68 and d['example']['default_rod_reward'][2]==2+d['example']['extra_completion_reward'])
rules=reward_record()
check('completion owns major value with unchanged round budget',d['reward_rules']==rules and rules['round_total']==[68,135,270] and min(rules['completion_share'])>.88)
check('dollar reference is the real bounded shop speedup anchor',rules['valuation']['exchange_id']==850110 and rules['valuation']['coin_per_unit']==60 and rules['valuation']['limit']==100 and math.isclose(rules['valuation']['pro_rata_usd_per_coin'],800/500/60))
for key in ['general','optimal']:
    z=d[key]
    check(key+' within explicit cash budget',0<=z['actual_cash_usd']<=d['budget_cap_usd'])
    check(key+' coin ledger',math.isclose(z['target_coin']+z['ordinary_coin'],z['total_coin'],abs_tol=1e-8))
    check(key+' completed and unfinished target rewards separated',math.isclose(z['completed_round_coin']+z['unfinished_round_coin'],z['target_coin'],abs_tol=1e-8))
    check(key+' base and completion reward ledger',math.isclose(z['hit_coin']+z['completion_extra_coin'],z['target_coin'],abs_tol=1e-8) and z['completion_extra_coin']>z['hit_coin']*8)
    check(key+' round quantiles and means plausible',z['round_p10_p50_p90']==sorted(z['round_p10_p50_p90']) and 0<z['completed_rounds']<=z['successful_fish']/3)
check('recomputed exchange model matches period source',hashlib.sha256((ROOT/'收口_20261109/兑换美元成本/兑换美元成本_模型.json').read_bytes()).hexdigest()==d['source_cost_model_sha256'])
md=(ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8')
before=(OUT/'改写前_字段表.md').read_text(encoding='utf-8')
def sections(text):
    matches=list(re.finditer(r'^## (\d+)\.',text,re.M))
    return {int(z.group(1)):text[z.start():matches[i+1].start() if i+1<len(matches) else len(text)].strip() for i,z in enumerate(matches)}
a,b=sections(md),sections(before)
check('unaffected business chapters unchanged',all(a[i]==b[i] for i in [1,3,4,6,7]))
check('no A/B shorthand in target chapter',not re.search(r'2A\+B|第[12]条A|合计B|A/A/B|总额=A',a[2]))
check('human explanation before engineering fields',a[2].index('先看规则')<a[2].index('举个真实鱼种')<a[2].index('一期一般和优化路线')<a[2].index('完整奖励档位与实施对照'))
s=BeautifulSoup((ROOT/'正式值_给98_20261109.html').read_text(encoding='utf-8'),'html.parser')
embedded=json.loads(s.select_one('#fishing-scenario-data').get_text())
check('period source embedded exactly',embedded['target_period']==d)
target=s.select_one('#panel-targets').get_text(' ',strip=True)
expected=['海蚌','海星','鲭鱼','鱼币×68','基础反馈','集齐大奖','TARGET_HIT_REWARD','TARGET_COMPLETE_REWARD']
for key in ['general','optimal']:
    z=d[key];expected += [f"${z['actual_cash_usd']:.2f}",f"{z['completed_rounds']:.2f}轮",f"鱼币×{z['total_coin']:.0f}"]
check('actual example and recomputed cash/rounds visible',all(x in target for x in expected))
check('old allocation removed from active target chapter',all(x not in a[2] for x in ['15/30/60','23/45/90','15鱼币＋15','鱼币×38','前两种各30']))
check('period stop rule is budget rather than exchange target','够本目标鱼币即停' not in d['optimal_policy_description'])
result={'checks':checks,'passed':all(z['passed'] for z in checks),'period_sha256':hashlib.sha256((OUT/'同预算整期对比.json').read_bytes()).hexdigest(),'html_sha256':hashlib.sha256((ROOT/'正式值_给98_20261109.html').read_bytes()).hexdigest()}
(OUT/'核对结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[z for z in checks if not z['passed']]},ensure_ascii=False))
raise SystemExit(0 if result['passed'] else 1)
