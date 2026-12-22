"""Static checks for Last War gift-train conversion and actual decoration reward."""
import csv
import json
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/last_war/probe_20261116')
OUT=Path(__file__).resolve().parent.parent/'LastWar'
def rows(name):
    with (BASE/'tables'/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def keyed(name):return {r['id']:r for r in rows(name)}
lang=json.loads((BASE/'lang/zh_CN.json').read_text(encoding='utf-8'))
activity=keyed('activity.csv')['99165']; cfg=keyed('activity_cycle.csv')['1']
reward=keyed('reward.csv'); goods=keyed('goods.csv'); shop=keyed('activity_cycle_shop.csv')
assert activity['tableInfo']=='activity_cycle' and activity['tableInfoType']=='1'
assert cfg['show_item']=='705201' and cfg['draw_item']=='992101|1'
assert cfg['draw_box_get']=='1|500|14' and cfg['ticket_dayadd']=='1000'
weighted=[]
for part in cfg['reward_weight'].split('|'):
    weight,rid=part.split(';')
    weighted.append({'weight':int(weight),'reward':reward[rid]})
assert [r['weight'] for r in weighted]==[2500]*4
tree=reward['279280093']
assert tree['item'].split('|')[0]=='705201' and tree['num'].split('|')[0]=='1'
assert goods['705201']['para1']=='210005111'
assert lang[goods['705201']['name']]=='缤纷圣诞树装饰'
assert '永久' in lang[goods['705201']['description']]
assert shop['4']['currency_cost']=='7;2270000;1'
assert reward[shop['4']['reward_id']]['item']=='992100' and reward[shop['4']['reward_id']]['num']=='40'
assert shop['17']['currency_cost']=='7;701000;1'
assert reward[shop['17']['reward_id']]['num']=='10'
assert shop['23']['currency_cost']=='7;992100;10' and shop['23']['buy_time_limit']=='3'
carpet=reward[shop['23']['reward_id']]
assert carpet['item']=='992103' and carpet['num']=='1'
rule=lang['activity_99165_des']
for s in ['每日服务器0点增加1000','累计至次日','圣诞礼券】×500','不在献礼车厢生效','1m加速*2','1m加速*100','1m加速*10']:
    assert s in rule
carpet_desc=lang[goods['992103']['description']]
for s in ['4小时','持续时间不叠加','不提供属性增益']:assert s in carpet_desc
scripts={name:(BASE/'scripts'/name).read_text(encoding='utf-8') for name in ['ActivityCycleTemplate.lua.dis',
    'ActRecycleManager.lua.dis','LWUIActRecycleDrawInfoPreviewItemComponent.lua.dis']}
assert 'GetBoxItemGetLimit' in scripts['ActivityCycleTemplate.lua.dis']
assert 'GetLotteryProbabilityDataList' in scripts['ActivityCycleTemplate.lua.dis']
assert 'R2 DIV K100' in scripts['LWUIActRecycleDrawInfoPreviewItemComponent.lua.dis']
assert 'activity_99165_reward2_2' in scripts['LWUIActRecycleDrawInfoPreviewItemComponent.lua.dis']
for s in ['RecycleLottery','OnLotterySuccess','AddRewardsAndRes']:
    assert s in scripts['ActRecycleManager.lua.dis']
proof={'version':'1.0.368 / 1905 / table_40092 (tables/lang)',
    'script_version_boundary':'same gamelab project Lua disassembly; no independent script patch number obtained',
    'activity':activity,'config':cfg,'weighted_rewards':weighted,
    'decoration':{'goods':goods['705201'],'name':lang[goods['705201']['name']],'description':lang[goods['705201']['description']]},
    'conversion_examples':[shop[x] for x in ['4','17','23']],
    'carpet':{'reward':carpet,'goods':goods['992103'],'description':carpet_desc},'rule':rule,
    'script_anchors':{'ActivityCycleTemplate.lua':[126,136,146],
        'LWUIActRecycleDrawInfoPreviewItemComponent.lua':[76],
        'ActRecycleManager.lua':[120,126]},
    'limits':['UI probability preview25% is not a verified server draw probability',
        'guarantee4 execution, reset scope, independence and pity not recovered',
        'no claim of free inventory sufficiency, rerun exclusivity or runtime availability']}
(OUT/'cycle_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
result={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
    'checks':['99165->cycle1->four reward groups->705201 actual decoration chain',
        'two-way material/ticket shop examples and4h cosmetic carpet identity',
        '1000 daily capacity,500 tickets/box and recycling ratios from rule text',
        'client preview divider and server-response reward handling read; unbound script patch retained as limit'],
    'limits':proof['limits']+[proof['script_version_boundary']]}
(OUT/'cycle_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
