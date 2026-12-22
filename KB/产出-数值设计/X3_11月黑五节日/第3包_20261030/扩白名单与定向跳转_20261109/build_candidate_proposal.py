"""Read-only SKU proposal: current config chain plus retained warehouse evidence."""
from pathlib import Path
from collections import defaultdict
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / '礼包多倍券_白名单筛选_20261102'


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def records(rows):
    return [dict(zip(rows[5], r)) for r in rows[6:] if r and r[0].isdigit()]


cur, live = load(ROOT/'dev_festival_config_snapshot.json'), load(ROOT/'master_config_snapshot.json')
tabs = cur['tables']
packs = {r['ID']: r for r in records(tabs['Pack__Pack'])}
master_packs = {r['ID']: r for r in records(live['tables']['Pack__Pack'])}
items = {r['ID']: r for r in records(tabs['Item__Item'])}
prices = {r['Id']: r for r in records(tabs['Pack__PackPrice'])}
rewards = defaultdict(list)
for r in records(tabs['Reward__Reward']):
    rewards[r['RewardID']].append(r)
shelf = {r['PackID']: r for r in records(tabs['Pack__WeekSpecial']) if r['Group'] in ['1','2','3']}
sales = defaultdict(list)
for r in load(OLD/'sales30.json')['data']:
    sales[str(r['iap_id'])].append(r)

families = ['通用加速礼包','传奇信物礼包','传奇技能书礼包','英雄美酒礼包','冒险阅历礼包','船只材料礼包','船只养成礼包','海妖驯养礼包']
groups, selected = [], []
for family in families:
    rows = []
    for p in packs.values():
        if p.get('Name') != family or p.get('PackType') != '28' or p.get('IsOn') != '1' or '已下线' in p.get('列1',''):
            continue
        price = prices.get(p['Price'])
        assert price and int(price['Dollar']) > 0, p['ID']
        assert p['ID'] in shelf, ('not on current WeekSpecial shelf', p['ID'])
        rr = rewards[p['Content']]
        assert rr, ('no rewards', p['ID'])
        bonus = []
        for r in rr:
            assert r['ItemType'] == '1' and r['DropType'] == '1' and r['DropPara'] == '10000', (p['ID'], r['ID'])
            assert not r['MaxNum'] or r['MaxNum'] == r['MinNum'], (p['ID'], r['ID'])
            item = items[r['ItemID']]
            if item['ID'] in ['1002','2022','70105'] or item.get('UseType') == '1':
                continue
            bonus.append({'id':item['ID'],'name':item['Name'],'base':int(r['MinNum']),'extra':int(r['MinNum'])})
        assert bonus, ('empty bonus whitelist', p['ID'])
        m = master_packs.get(p['ID'])
        row = {'id':p['ID'],'family':family,'price_usd':int(price['Dollar'])/100,
               'shelf_group':int(shelf[p['ID']]['Group']),'chain_next':shelf[p['ID']]['ChainNext'],
               'buy_count':p['BuyCount'],'player_level':p['PlayerLv'],'time_cycle':p['TimeCycleID'],
               'content':p['Content'],'bonus_items':bonus,
               'master_pack_core_equal':m is not None and all(m.get(k)==p.get(k) for k in ['Price','PackType','IsOn','Content','BuyCount','PlayerLv','TimeCycleID']),
               'historical_gmv':round(sum(x['gmv'] for x in sales[p['ID']]),2),
               'historical_orders':sum(x['orders'] for x in sales[p['ID']])}
        rows.append(row)
    rows.sort(key=lambda x:int(x['id']))
    selected.extend(rows)
    groups.append({'family':family,'count':len(rows),'ids':[r['id'] for r in rows],
                   'prices':sorted(set(r['price_usd'] for r in rows)),
                   'historical_gmv':round(sum(r['historical_gmv'] for r in rows),2)})

extras = []
for ident in ['11600','11601','11602','19220','19221','4903005','4903006','4903007']:
    p = packs.get(ident)
    if p and p.get('IsOn') == '1':
        bonus = []
        for r in rewards[p['Content']]:
            assert r['ItemType'] == '1' and r['DropType'] == '1' and r['DropPara'] == '10000'
            assert not r['MaxNum'] or r['MaxNum'] == r['MinNum']
            item = items[r['ItemID']]
            assert item['UseType'] != '1'
            bonus.append({'id':item['ID'],'name':item['Name'],'base':int(r['MinNum']),'extra':int(r['MinNum'])})
        extras.append({'id':ident,'name':p['Name'],'price_usd':int(prices[p['Price']]['Dollar'])/100,
                       'historical_gmv':round(sum(x['gmv'] for x in sales[ident]),2),
                       'bonus_items':bonus,'status':'已核固定Item奖励链；须接入该SKU真实入口并另验运行条件'})
priority = {
    '常用治疗/加速':['19220','19221','2810042','2810043','2810045'],
    '英雄信物与经验':['2810002','2810006','2810016','2810077'],
    '船只材料/养成':['2810025','2810030'],
    '海妖驯养':['2810037','2810040'],
    '异国美酒全价位':['11600','11601','11602'],
    '地牢药水全价位':['4903005','4903006','4903007'],
}
pool = {r['id']:r for r in selected+extras}
priority_ids = [i for ids in priority.values() for i in ids]
assert len(priority_ids) == 19 and len(set(priority_ids)) == 19
assert all(i in pool for i in priority_ids)
result = {'status':'proposal_only_no_business_config_writes',
          'scope':'推荐常用19SKU首发；68SKU完整候选池供扩充，兼顾频次与养成路线；不以入口实现便利决定业务优先级',
          'current_config_ref':cur['ref'],'current_config_commit':cur['commit'],
          'master_config_ref':live['ref'],'master_config_commit':live['commit'],
          'sales_window':'2026-10-03..2026-11-01 UTC+8, retained Datain 1090/TRINO_HF data; not Nov9 live sales',
          'selected_count':len(selected),'families':groups,'skus':selected,'second_batch_candidates':extras,
          'recommended_first_wave':priority,'recommended_count':len(priority_ids),'candidate_pool_count':len(pool),
          'current_player_eligibility':'not runtime verified; level/time-cycle/current chain tier/remaining limit/coupon price must all pass',
          'historic_total_gmv':round(sum(r['historical_gmv'] for r in selected),2),
          'master_core_differences':[r['id'] for r in selected if not r['master_pack_core_equal']],
          'excluded':'Gold-brick/diamond/VIP and wrapper2022/coupon/70105 weekly points do not double; no delayed monthly/BP rights, skin/permanent unlocks, buy-all or dynamic self-select in first batch',
          'roi_note':'No new USD value assumptions or incremental GMV claims; only explicit base item quantities receive one extra copy.'}
(ROOT/'sku_proposal.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# 多倍券扩白名单与定向跳转｜待确认方案',
       '', '推荐先开放19个常用SKU，兼顾治疗、加速和英雄/船只/海妖养成；保留68个完整候选供进一步扩充。不要因治疗药水分属其他入口，就把真实消费更频繁的包排到后面。',
       '', '## 推荐首批19个SKU', '', '| 用途 | Pack ID |', '|---|---|']
for name, ids in priority.items():
    lines.append(f"| {name} | {', '.join(ids)} |")
lines += ['', '其中19220/19221速效治疗药水，在旧30日窗分别有3818/589笔订单；通用加速2810042为199笔订单。频次高的治疗、加速放前面；英雄、船只、海妖补足不同养成阶段。这里只按既有消费与养成出口推荐，不把过去订单量当未来增量。',
       '', '## 扩充备选池：60个酒馆特供 + 8个独立物资包', '',
       f'酒馆特供候选共 **{len(selected)} 个SKU**；另8个独立包见后文与JSON。这是配置层候选池，不是某个玩家同时可买的数量，也尚未写入业务配置。',
       '', '| 类别 | SKU数 | Pack ID（完整） | 价位美元 |', '|---|---:|---|---|']
for g in groups:
    lines.append(f"| {g['family']} | {g['count']} | {', '.join(g['ids'])} | {', '.join(f'{x:g}' for x in g['prices'])} |")
lines += ['', '## 为什么改旧名单', '',
          '11-02名单只筛“前期有销量、后期购买弱化”的试点，因此只留下异国美酒11600与地牢药水4903007。本轮目标改为让玩家容易找到有用的礼包，不能继续把销量衰减当成入白名单的必要条件。',
          '备选池覆盖通用成长、英雄、船只、海妖，多档日/周/月刷新；其中60个集中在现役酒馆特供。周/月链的后续档位仍按原解锁顺序开放，禁止为用券跳过前置档。',
          '', '## 跳转方案', '',
          '“前往”传入当前这张券的规则，打开“可用礼包”浏览状态，复用现役商城列表与礼包卡片，只列当前券能用于购买的SKU；可跨酒馆特供与物资快捷购买，不让玩家再切多个页签盲找。点击卡片按PackID打开真实购买入口；选券、支付仍走原链路。',
          '酒馆特供类还要精确切到当前有效日/周/月页签并定位对应档位；独立治疗、美酒、地牢包要接各自真实购买入口。该浏览状态需要新增资格过滤与定位接参，尚未实现；不是现有商城已有此筛选。',
          '列表按同一套资格判断过滤：活动有效、券有剩余、Pack白名单、券面价位匹配、等级与时间条件已达、当前链档已解锁、未买满。买完或切档后重新计算，下一有效档仍可继续用下一张券。',
          '无可用包时明确显示“当前暂无可用礼包”，保留到期与可用条件说明；不能回退到钻石充值、猿迹秘宝或商城默认页。已消费/已过期券不继续给出可购买跳转。',
          '现役GiftNavigator能传UIRechargeData.mallType/packCfgID，但UIWeekSpecialPack当前RefreshList仅按自身mCurTab刷新；因此精确切日/周/月、定位SKU和券过滤都需要实际接参，不能仅传PackID就宣称已支持。客户端提示与服务端Prepare/结算必须复用同一资格口径。',
          '', '## 8个独立包与保留规则', '',
          '异国美酒11600/11601/11602、速效治疗药水19220/19221及地牢药水4903005/4903006/4903007，八个均存在且配置开启，固定Item链已核，逐项奖励白名单见JSON。它们全部进入推荐19清单；真实可买与退款仍待运行验证。',
          '皮肤/永久队列解锁、月卡/BP后续轨道、一键全购和动态自选暂不进首批。基础钻石、VIP及其包装、金砖、券本身、周特惠积分70105和累充积分都不翻倍。面额券继续匹配面额；通用券才覆盖候选池所有价位。',
          '其余P2可沿用：领取/持有倒计时、购买前立即使用/下次使用/关闭取消、可用包角标、支付成功扣券、到账动画与道具tips。P2画面不代表X3已经接入。',
          '', '## 录屏观察与代码依据', '',
          '源片132.415秒、1600×900。0–6秒“前往”进入猩迹秘宝；约78–90秒再次从入口回到同页，随后手动切到带×2的包；约109秒购买前出现立即使用/下次使用，随后付款；约128秒券数量由3变2，最后再次前往仍回默认页。到账画面只用于行为观察，没有据此推断服务端每项资产数或退款已核。',
          'P2 UIDoubleCouponPopup.OnGotoClick直接调用UIIAPMain.ShowIap()，没有适用包或券规则参数，解释了默认落点。X3需保留控件风格、修正路由语义。',
          '', '## 数据与验证边界', '',
          f"配置快照：dev_festival={cur['commit']}；master={live['commit']}。60个酒馆特供备选逐包追Pack→Reward→Item/PackPrice，并核Pack__WeekSpecial真实货架引用、日周月分组和ChainNext；8个独立包另核固定Item奖励链。",
          '销售只复用11-02归档的Datain窗口2026-10-03至11-01、1090/TRINO_HF、sum(pay_price)，不是11-09实时销量。不加总不同SKU买家当覆盖人数，不承诺发券会增加收入。',
          f"60个酒馆特供备选在历史窗口的实收GMV合计${result['historic_total_gmv']:,.2f}，不是推荐19个的合计；该数既非发券成本也非增量收益。这60个与master Pack关键字段不一致的SKU：{', '.join(result['master_core_differences']) or '无'}。Reward/Item当前分支是否等同各生产服、每位玩家可见性和券结算运行仍未验证。",
          '本轮只形成建议与取证，没有修改代码、prefab、业务TSV或部署活动。此方案等待用户确认；原任务的共享协议/界面协作约束保持。',
          '', '## 复跑入口', '',
          'build_candidate_proposal.py消费本目录冻结的master/dev_festival配置快照及旧白名单目录sales30.json；sku_proposal.json是机器数据真源；视频帧/为原录屏抽帧联系图。']
(ROOT/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({'skus':len(selected),'families':[(g['family'],g['count'],g['historical_gmv']) for g in groups],
                  'master_core_differences':result['master_core_differences'],'second_batch':extras},ensure_ascii=False))
