"""照老虎机价表→单次EV→主池返还率组织钓鱼，仅读冻结来源与已有实际轨迹。"""
from pathlib import Path
import json,hashlib
import numpy as np
from fishing_experience_20261109 import inputs
from fishing_renewal_ev import calculate
from token_value_basis import fish_coin_valuation,coin_reference_usd,legacy_speedup_valuation,bait_recovery_usd,coin_recovery_usd

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/按老虎机重组_1749'
REFROOT=ROOT.parent/'第3包_20261030/接手_20261105'

def build_ledgers(catalog):
    cat={z['sku']:z for z in catalog};groups=[]
    def group(key,title,plan):
        cash=0;paid=0;counts={};rows=[{'sku':'免费来源','name':'7日登录14＋BP免费50','cents':0,'bait':64,'units_per_usd':None,'marginal_cost':0.,'prefix_cash':0.,'prefix_paid_bait':0,'prefix_free_bait':64,'prefix_bait':64,'prefix_average':0.,'required_success':0}]
        for sku,gate,why in plan:
            z=cat[sku];counts[sku]=counts.get(sku,0)+1
            assert counts[sku]<=z['limit'] and 64+paid>=gate
            cash+=z['cents'];paid+=z['bait']
            rows.append({'sku':sku,'name':z['name']+(f"·第{counts[sku]}次" if z['limit']>1 else ''),'cents':z['cents'],'bait':z['bait'],
                'units_per_usd':z['bait']/(z['cents']/100),'marginal_cost':z['cents']/100/z['bait'],
                'prefix_cash':cash/100,'prefix_paid_bait':paid,'prefix_free_bait':64,'prefix_bait':64+paid,
                'prefix_average':cash/100/(64+paid),'required_success':gate,'note':why})
        groups.append({'key':key,'title':title,'rows':rows})
    supply=sorted([z for z in catalog if z['sku'].isdigit() and 4903077<=int(z['sku'])<=4903084],key=lambda z:(z['cents'],z['sku']))
    group('supply','常规补给：独立货架，示例按价位升序购买',[(z['sku'],0,'独立SKU；整期限购，不当作每日重置') for z in supply for _ in range(z['limit'])])
    group('rods','逐档鱼竿：前档买后才能买下一档',[(str(i),0,'每包含对应竿权益及赠品') for i in [4903086,4903087,4903088]])
    group('allrod','全购鱼竿：与逐档购买互斥的另一前缀',[('4903089',0,'没买过单档时可全购；不得与上一表相加')])
    group('bp_pig','BP＋存钱罐：按全期实际可解锁条件领取',[('4903085',0,'275饵按满级后累计领取，不在购买瞬间预领'),('4903076',20,'先成功20鱼才可付费买罐')])
    # A conservative feasible achievement prefix: no first-catch rebate, buy supply only to meet next success gate.
    gates=[20,70,170,320,820,1320];paid=0;plan=[];si=0
    for i,gate in enumerate(gates):
        while 64+paid<gate:
            z=supply[si];si+=1
            plan.append((z['sku'],0,'为达下一成就门槛实际补饵，现金计入前缀'));paid+=z['bait']
        sku='NEW_ACH_'+str(i+1);plan.append((sku,gate,'成功鱼数门槛；前序成就已买'));paid+=cat[sku]['bait']
    group('achievement','六档成就：补足门槛鱼饵的合法示例前缀',plan)
    assert set(z['sku'] for g in groups for z in g['rows'] if z['cents'])==set(cat)
    return groups

def main():
    active=ROOT/'收口_20261109/ACTIVE_NUMERIC_POLICY.json'
    if active.exists() and json.loads(active.read_text(encoding='utf-8')).get('policy')=='COPY_BOX16_1754':
        from fishing_medal_alignment_20261109 import main as build_current
        return build_current()
    OUT.mkdir(exist_ok=True)
    _,levels,_,catalog_model,args=inputs()
    exp=json.loads((ROOT/'收口_20261109/免费付费体验_1722/免费付费模型.json').read_text(encoding='utf-8'))
    slot=json.loads((REFROOT/'宝箱展开与福箱对比_当前版/当前产出_重算证据.json').read_text(encoding='utf-8'))
    reference=coin_reference_usd()
    first_pack=next(z for z in catalog_model['catalog'] if z['sku']=='4903077')
    cost=first_pack['cents']/100/first_pack['bait']
    rows=calculate(args,levels)
    old=json.loads((ROOT/'收口_20261109/三目标_不重复精算.json').read_text(encoding='utf-8'))
    for row in rows:
        base=next(z for z in old if z['level']==row['level'] and z['batch']==row['batch'])
        assert abs(row['mean_baits_per_round']-base['mean_baits_per_round'])<1e-6
        raw=base['proposed_coin_per_bait_before_rod']*row['multiplier']
        assert raw-1/row['batch']-1e-7<=row['total_coin_per_bait']<=raw+1e-7
        row['expected_usd']=row['total_coin_per_bait']*reference
        row['gross_cost_per_bait']=cost;row['main_return']=row['expected_usd']/cost
        row['ordinary_usd']=row['ordinary_coin_per_bait']*reference
        row['base_usd']=row['base_coin_per_bait']*reference;row['complete_usd']=row['completion_coin_per_bait']*reference
    benchmarks=[{'name':'星璃老虎机·当前主链首档','ev_usd':slot['slot_EV_USD'],'cash':4.99,'quantity':25,'cost':4.99/25,'status':'v3保留25币，非已废弃80%削币案'},
                {'name':'黑五福箱·首档','ev_usd':slot['box_EV_USD'],'cash':4.99,'quantity':20,'cost':4.99/20,'status':'含每开一次固定1勋章；箱内物已展开'},
                {'name':'星璃老虎机·推荐抢购首档','ev_usd':slot['slot_EV_USD'],'cash':4.99,'quantity':30,'cost':4.99/30,'status':'v3推荐，尚未落配置；与主链分列'}]
    for b in benchmarks:b['main_return']=b['ev_usd']/b['cost']
    baseline=next(z for z in rows if z['level']==1 and z['mode']=='免费竿·单条')
    for b in benchmarks:
        b['fishing_ev_difference']=baseline['expected_usd']-b['ev_usd']
        b['fishing_return_difference_pp']=(baseline['main_return']-b['main_return'])*100
        b['fishing_return_relative_difference']=baseline['main_return']/b['main_return']-1
    paths={}
    for key,z in exp['cases'].items():
        paths[key]={**z,'gameplay_usd':z['coin']*reference,
            'gross_cost_per_consumed_bait':z['cash_cents']/100/z['fish'],
            'bait_per_usd':z['fish']/(z['cash_cents']/100) if z['cash_cents'] else None,
            'gameplay_return':z['coin']*reference/(z['cash_cents']/100) if z['cash_cents'] else None,
            'expected_gameplay_usd_per_bait':z['coin']/z['fish']*reference}
    ledgers=build_ledgers(catalog_model['catalog'])
    bp=json.loads((ROOT/'evidence/x3_design_v2.json').read_text(encoding='utf-8'))['bp']
    bp_rows=[];fb=0;pb=0;aid=0
    for z in bp:
        f=int(z['free'].get('9201070',0));p=int(z['paid'].get('9201070',0));a=int(z['paid'].get('9201071',0));fb+=f;pb+=p;aid+=a
        bp_rows.append({'level':z['level'],'xp':z['level']*100,'free_bait':f,'paid_bait':p,'paid_assist':a,'free_total':fb,'paid_total':pb,'assist_total':aid,'free_accel_hour':int(z['free'].get('11004',0))})
    sources=[ROOT/'evidence/model.json',ROOT/'evidence/per_bait_value.json',ROOT/'收口_20261109/免费付费体验_1722/免费付费模型.json',
        ROOT/'收口_20261109/免费付费体验_1722/轨迹总账.npz',ROOT/'收口_20261109/兑换美元成本/兑换美元成本_模型.json',
        REFROOT/'数值配置_v1_1502/数值配置_v1说明.md',REFROOT/'数值配置_v1_1502/数值配置_v1说明.html',
        REFROOT/'BP累充_提高门槛_v3_20261106/数值方案_v3.md',REFROOT/'BP累充_提高门槛_v3_20261106/数值方案_v3.html',
        REFROOT/'宝箱展开与福箱对比_当前版/宝箱展开与福箱完整对比.md',REFROOT/'宝箱展开与福箱对比_当前版/宝箱展开与福箱完整对比.html',
        REFROOT/'宝箱展开与福箱对比_当前版/当前产出_重算证据.json']
    data={'version':'20261109_1749_slot_method','currency':fish_coin_valuation(),'alternative_speedup_anchor':legacy_speedup_valuation(),
          'unused_bait_recovery_usd':bait_recovery_usd(),'coin_recovery_usd':coin_recovery_usd(),
          'bait_cash_benchmark':{'sku':'4903077','cash':first_pack['cents']/100,'bait':first_pack['bait'],'cost':cost},'ledgers':ledgers,'pool_ev':rows,
          'benchmarks':benchmarks,'paths':paths,'path_order':exp['order'],'proposal':exp['proposal'],'normal':exp['normal'],
          'bp_rows':bp_rows,'shop_rows':json.loads((ROOT/'evidence/per_bait_value.json').read_text(encoding='utf-8'))['fish_shop'],
          'main_scope':'普通鱼币+三目标鱼币，目标鱼不重复售卖；无图鉴返饵/阶段/皮肤/卡/BP实物/礼包钻石VIP/累充/榜奖',
          'source_price_basis':'共同物品神秘金属600钻/个；鱼币1250换34，老虎机/福箱勋章25换1；500钻/USD',
          'conditions':['固定等级EV是无辅助、100%成功的完整循环长期均值，不是某次具体命中状态的保证收益；批量最多完成一轮。',
            '单次比较用同首档毛采购成本，当前已持对应鱼竿；鱼竿购买现金在实际付费路径分母中全额计。',
            '首次图鉴返饵只进全来源实际消耗鱼饵数量，不在主池单次期望里再折未用回收价值。',
            '免费无付费分母，返还率写不适用；所有付费现金含鱼竿/BP/罐/成就/补给，不扣礼包赠品面值。',
            '主玩法返还率不含全部活动奖励，不是完整活动ROI；卡/皮肤/互动未知价值不按0混入总价。',
            '所有礼包组的64免费仅为7日登录+BP基础，一组中只计一次；组间互为不同前缀示例，不能相加重复免费；首次返饵未放静态前缀。',
            '三目标50%建议与史诗1币尾差仍待体验评审，包价/给量/兑换币价/竿权益未改。'],
          'source_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    from shop_roi_20261109 import enrich
    data=enrich(data)
    from shop_benchmark_20261109 import enrich as enrich_benchmark
    data=enrich_benchmark(data)
    from shop_uniform_20261109 import enrich as enrich_uniform
    data=enrich_uniform(data)
    (OUT/'数值模型.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'coin_usd':reference,'L1_single':baseline,'benchmark':benchmarks[:2]},ensure_ascii=False))

if __name__=='__main__':main()
