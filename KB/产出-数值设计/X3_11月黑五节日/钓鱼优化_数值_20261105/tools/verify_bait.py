"""单饵可交付边界和源数据对账；独立算法复算另见checker结论。"""
import hashlib,json,math
from research import ROOT,save
from calculate import J,x3

checks=[]
def ck(name,ok,detail=None):checks.append({'name':name,'passed':bool(ok),'detail':detail})
def eq(a,b):return math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-7)
v=json.loads((ROOT/'evidence/per_bait_value.json').read_text('utf-8'))
m=json.loads((ROOT/'evidence/model.json').read_text('utf-8'))
for name in ['per_bait_source_manifest','per_bait_additional_sources']:
    man=json.loads((ROOT/'evidence'/(name+'.json')).read_text('utf-8'))
    for r in man['files']:
        ck('source '+r['local'],hashlib.sha256((ROOT/r['local']).read_bytes()).hexdigest()==r['sha256'])
for n in ['per_bait_rod','per_bait_fish_use']:
    raw=json.loads((ROOT/'evidence'/(n+'.json')).read_text('utf-8'))
    # Hash the text actually sent to Trino, same universal-newline read as research.query().
    sql=(ROOT/'sql'/(n+'.sql')).read_text('utf-8')
    ck('sent SQL hash '+n,hashlib.sha256(sql.encode()).hexdigest()==raw['audit']['sql_sha256'])
    ck('not truncated '+n,len(raw['data'])==raw['row_count']<20000)
ck('common GPU=500',v['GPU']==500)
ck('15-minute train value',eq(v['fish_15min_training_value'],200))
ck('3-minute universal coin value',eq(v['unit_coin_recovery'],39.9999))
ck('known-shop dominated by actual recovery',all(r['gems_per_coin'] is None or r['gems_per_coin']<v['unit_coin_recovery'] for r in v['fish_shop']))
drops=x3('ActvFishingGameDrop__ActvFishingGameDrop')
fish={r['id']:r for r in m['fish']}
for pool in m['pool_model']:
    ds=[r for r in drops if int(r['PoolID'])==pool['pool']]
    den=sum(int(r['Weight']) for r in ds)
    ev=sum(int(r['Weight'])*fish[int(r['FishID'])]['point'] for r in ds)/den
    ck('point raw pool '+str(pool['pool']),eq(ev,pool['point_per_bait']))
for r in v['level_EV']:
    ck('terminal no double count L'+str(r['level']),eq(r['known_loop_gems'],200+39.9999*r['point_per_bait']))
ck('L1/L8 endpoints',eq(v['level_EV'][0]['known_loop_gems'],287.99978) and eq(v['level_EV'][-1]['known_loop_gems'],324.9996875))
for r in v['new_rod_EV']:
    ev=next(z['known_loop_gems'] for z in v['level_EV'] if z['level']==r['level'])
    ck('same per-bait rod '+str(r['level'])+r['rod'],eq(ev,r['per_bait_known_gems']) and r['coin_bonus']==r['weight_floor_bonus']==0)
for r in v['failure_if_costs_scenarios']:
    if r['automatic']:ck('automatic succeeds '+str(r['level'])+str(r['per_click_hit_assumption']),eq(r['batch_success_probability'],1))
    elif r['per_click_hit_assumption']==.5:
        ck('fair random-walk halfway '+str(r['level'])+r['rod'],eq(r['batch_success_probability'],.5))
for r in v['P2_historical_aggregate']:
    pm=next(z for z in J('player_model') if z['p']==r['period'] and z['r']=='ALL')
    ck('P2 denominators '+r['period'],r['bait']==pm['bait']==r['fish_produced'])
    ck('P2 fish disjoint '+r['period'],r['fish_produced']==r['fish_submitted']+r['non_submitted_fish'] and 0<=r['fish_recycled_in_window']<=r['non_submitted_fish'])
    ck('P2 terminal route '+r['period'],eq(r['known_hold_coin_and_residual_fish_route_gems_per_bait'],(r['trade_coin']*39.9999+r['non_submitted_fish']*200)/r['bait']))
for r in v['pack_costs']:
    ck('cost quantity reverse '+str(r['game'])+str(r['pack'])+r['period'],eq(r['bait_per_usd']*r['usd'],r['bait']) and eq(r['gross_usd_per_bait']*r['bait'],r['usd']))
for r in v['one_entry_comparison']:
    ck('same-scope components '+r['game'],eq(r['known_total_gems'],r['direct_gems']+r['exchange_gems']) and eq(r['known_total_usd']*500,r['known_total_gems']))
    ck('cost / return reciprocal '+r['game'],eq(r['cost_over_return']*r['pure_loop_return'],1))
sections=json.loads((ROOT/'evidence/report_sections.json').read_text('utf-8'))
keys=[s['key'] for s in sections]
ck('first section unit payoff',keys[0]=='unit-bait')
ck('unique section anchors',len(keys)==len(set(keys)))
ck('14 sections',len(sections)==14)
text=(ROOT/'钓鱼数值摸底报告_20261105.md').read_text('utf-8')
for phrase in ['反事实','失败不扣','目标鱼奖励尚未定','未估值皮肤5304702','E[f(C)]','全部未交单鱼']:
    ck('boundary disclosure '+phrase,phrase in text)
result={'passed':all(c['passed'] for c in checks),'checks':checks}
save(ROOT/'evidence/per_bait_verification.json',result)
print('per-bait checks',len(checks),'passed',sum(c['passed'] for c in checks),'failures',[c for c in checks if not c['passed']])
raise SystemExit(0 if result['passed'] else 1)
