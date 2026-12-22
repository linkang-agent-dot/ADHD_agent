"""代币价值账：取得成本、商店用途、回收及未核独立价值分列，供全稿引用。"""
from pathlib import Path
import json,hashlib
from token_value_basis import GEMS_PER_USD,fish_coin_valuation,coin_reference_usd,bait_recovery_usd,coin_recovery_usd,official_unit_usd

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/代币价值_1748'
MODEL=OUT/'代币价值.json'

def build():
    OUT.mkdir(exist_ok=True)
    experience=json.loads((ROOT/'收口_20261109/免费付费体验_1722/免费付费模型.json').read_text(encoding='utf-8'))
    costs=json.loads((ROOT/'收口_20261109/兑换美元成本/兑换美元成本_模型.json').read_text(encoding='utf-8'))
    shop=json.loads((ROOT/'evidence/per_bait_value.json').read_text(encoding='utf-8'))['fish_shop']
    ref=coin_reference_usd();acquisition={}
    for key in ['general','optimal']:
        z=experience['cases'][key];cash=z['cash_cents']/100
        acquisition[key]={'route':z['label'],'cash_usd':cash,'mean_coin':z['coin'],
            'gross_cash_per_coin':cash/z['coin'],'incremental_cash_per_coin':cash/z['increment_vs_free']['coin'],
            'free_baseline_coin':experience['cases']['free']['coin'],
            'meaning':'完整礼包实际现金/整期鱼币均值，已含免费；增量列扣同口径免费基线。不扣钻石/VIP/皮肤等附赠，不是独立币价或目标最低报价。'}
    bait=[];assist=[]
    for z in costs['catalog']:
        if z['bait']:
            bait.append({**z,'cash_usd':z['cents']/100,'gross_cash_per_bait':z['cents']/100/z['bait']})
        if z['assist']:
            assist.append({**z,'gross_cash_per_assist':z['cents']/100/z['assist']})
    exchange=[]
    for z in shop:
        value=None if z['known_unit_gems'] is None else z['known_unit_gems']*z['x3_quantity']/GEMS_PER_USD
        name=z['x3_name']
        if name.startswith(('Text_','TXT_')):name=f"道具{z['x3_item']}（名称未核）"
        exchange.append({'row':z['id'],'name':name,'item':z['x3_item'],'quantity':z['x3_quantity'],
            'coins':z['x3_price'],'limit':z['x3_limit'],'known_goods_usd':value,
            'usd_per_coin_from_goods':None if value is None else value/z['x3_price'],
            'source':'evidence/per_bait_value.json；官方完整道具价值摘录.json/整活动价值复核.json'})
        if z['id']==850113:
            exchange[-1]['derivation']={'chain':'冻结Item9201082.UseEffect2 → Reward82062250',
                'components':[{'name':'神秘金属','quantity':1,'unit_gems':600},
                              {'name':'传奇技能书','quantity':2,'unit_gems':1000},
                              {'name':'高级木板','quantity':7,'unit_gems':300},
                              {'name':'30分钟通用加速','quantity':221,'unit_gems':400},
                              {'name':'木板','quantity':766666,'unit_gems':.03}],
                'total_gems':116099.98,'basis':'使用内容按官方道具值合计；中文名仍待核'}
    tokens=[
        {'name':'鱼币','id':'9201077','reference_usd':ref,'status':'用途参考锚；取得成本另列','source':'850110/60币/1小时通用加速800钻；体验模型四路现金与鱼币'},
        {'name':'鱼饵','id':'9201070','reference_usd':bait_recovery_usd(),'status':'未用饵按R2100回收1钻的终值；常规补给约0.20美元/饵，礼包折算各异','source':'用户确认回收规则；Pack4903077~084、鱼竿Pack4903086~089等'},
        {'name':'定向辅助','id':'9201071','reference_usd':None,'status':'无独立官方美元价；含辅助礼包现金/辅助的毛折算单列，不强拆包','source':'catalog含辅助6种礼包；官方道具价值表未核到独立价'},
        {'name':'纪念卡','id':'NEW_FISH_CARD（正式ID待接）','reference_usd':None,'status':'同卡320/800币两档；只列换卡成本用途等值，不认作两种资产价','source':'用户定商店320×3+800×7；升级20张，满级禁兑'},
        {'name':'皮肤互动道具','id':'正式ID/效果待互动窗口','reference_usd':None,'status':'2800鱼币兑换，只有兑换成本和参考用途等值；内在美元价未核','source':'用户确认2800币限1位改互动；效果/使用前置未交付'},
        {'name':'BP经验','id':'9201125','reference_usd':None,'status':'进度值，不是兑换币；无直接美元价，不能把整条BP售价均分成每XP资产价','source':'20级/2000XP，免费50饵；付费9.99美元额外275饵+5辅助，按等级领取'},
        {'name':'累计钓鱼积分','id':'逻辑累计字段','reference_usd':None,'status':'与获得鱼币同额累计，用于总榜；不能另作一份可兑换资产价值','source':'用户确认币分同额、兑换不扣累计分；非额外货币'},
        {'name':'英雄皮肤本体','id':'正式英雄皮肤道具待接','reference_usd':None,'status':'最高竿/全购渠道；全购整包49.99美元，逐档总74.97，不是皮肤独立美元价','source':'用户确认取消2800币同款皮肤位；只随最高档竿/全购'},
        {'name':'鱼竿权益道具','id':'9201072/073/075/078','reference_usd':None,'status':'免费/三档功能权益，毛礼包价4.99/19.99/49.99；不把赠饵现金同时再摊给鱼竿','source':'已确认3档和最高权益不叠加；全购49.99'},
        {'name':'钓到的普通鱼（启用渔场32种）','id':'ActvFishingGameFish/Point','reference_usd':None,'status':'非目标推进鱼普通售价2/4/10/50币；目标推进鱼不得同时重复出售；均值见本节','source':'evidence/model.json fish/pool_model；体验普通EV40行'}]
    normal=[{**z,'reference_usd_per_fish':z['coin_per_fish']*ref,'reference_usd_per_action':z['coin_per_action']*ref} for z in experience['normal']]
    path_fish=[{'route':z['label'],'coin_per_fish':z['coin_per_fish_weighted'],
                'reference_usd_per_fish':z['coin_per_fish_weighted']*ref,'includes':'普通＋基础＋集齐，50%体验建议，按全组总币/总成功鱼'} for z in experience['cases'].values()]
    proxies=[]
    for name,amount in [('纪念卡320档',320),('纪念卡800档',800),('皮肤互动道具',2800)]:
        row={'name':name,'coins':amount,'reference_cost_equivalent_usd':amount*ref,'intrinsic_asset_usd':None,'actual_route_milestones':{}}
        for key in ['general','optimal']:
            goal=next(z for z in experience['cases'][key]['cash_to_coin_goals'] if z['coin_goal']==amount)
            row['actual_route_milestones'][key]=goal
        proxies.append(row)
    files=['evidence/per_bait_value.json','sources/per_bait/官方完整道具价值摘录.json','sources/per_bait/整活动价值复核.json',
           '收口_20261109/免费付费体验_1722/免费付费模型.json','收口_20261109/兑换美元成本/兑换美元成本_模型.json']
    data={'version':'20261109_1748_token_values','status':'CURRENT_REFERENCE_WITH_CONDITIONAL_EXPERIENCE_COSTS',
          'gems_per_usd':GEMS_PER_USD,'default_coin_valuation':fish_coin_valuation(),'coin_acquisition':acquisition,
          'coin_recovery_usd':coin_recovery_usd(),'unused_bait_recovery_usd':bait_recovery_usd(),
          'tokens':tokens,'bait_bundles':bait,'assist_bundles':assist,'shop_value_rows':exchange,
          'generic_pack_anchors':[{'item':'1002','name':'钻石','usd_per_item':official_unit_usd(1002)},
                                  {'item':'2022','name':'100 VIP点数道具','usd_per_item':official_unit_usd(2022)}],
          'unpriced_item_cost_proxies':proxies,'normal_fish':normal,'path_fish':path_fish,
          'sources':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files},
          'conventions':['奖励美元默认按1鱼币=0.0266666667美元的通用加速用途比例；付费成本用各路线现金均摊，不相互替代。',
             '一般/最优指17:22已定义一般购买/整期收益优化，不是1鱼币独立售价、每个目标最低花费或全局理论最优。',
             '礼包毛现金/鱼饵或辅助只是把整包现金集中除以该数量，不同时把全部现金再分摊给每一种赠品，也不扣官方面值较高的钻石/VIP而造负价。',
             '货架每档用途等值用已核道具美元×数量/鱼币，各商品不同且有限购；最终整期兑换价值按实际组合，不拿某一锚乘全钱包冒充最大收益。',
             '未有正式效果/官方价格的卡、互动、鱼竿等不猜独立资产价；可以列兑换成本用途等值和合法整包取得渠道。',
             '三目标数量仍是50%体验建议、史诗1币尾差待评；取得成本与路径每鱼收益条件于该建议，用户定数后重算。']}
    MODEL.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    return data

def load():return json.loads(MODEL.read_text(encoding='utf-8'))

if __name__=='__main__':
    d=build();print(json.dumps({'coin_reference':d['default_coin_valuation']['pro_rata_usd_per_coin'],'cash_per_coin':{k:v['gross_cash_per_coin'] for k,v in d['coin_acquisition'].items()},'tokens':len(d['tokens'])},ensure_ascii=False))
