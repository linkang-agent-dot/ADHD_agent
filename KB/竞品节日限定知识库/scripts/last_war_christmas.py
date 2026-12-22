"""Verify Last War 2025 Christmas exchange, board and activity multiplier chains."""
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
act=keyed('activity.csv'); reward=keyed('reward.csv'); goods=keyed('goods.csv')
assert act['99174']['tableInfo']=='rich_man' and act['99174']['tableInfoType']=='7'
assert act['99175']['tableInfo']=='activity_convert' and act['99175']['tableInfoType']=='27'
assert act['99177']['tableInfo']=='activity_multiple_config' and act['99177']['tableInfoType']=='3'
shop=[r for r in rows('activity_convert.csv') if r['type']=='27']
assert len(shop)==10
chains=[]
for sid,cost,gid in [('410',999,'610194'),('411',499,'610195'),('412',499,'610134')]:
    row=next(r for r in shop if r['id']==sid)
    assert json.loads(row['need_goods'])=={'654217':cost}
    assert row['count']=='1'
    rw=reward[row['reward']]
    assert rw['item']==gid and rw['num']=='1'
    item=goods[gid]
    assert '永久' in lang[item['name']] and '永久' in lang[item['description']]
    chains.append({'exchange':row,'reward':rw,'goods':item,
        'name':lang[item['name']],'description':lang[item['description']]})
assert '2025圣诞节兑换券'==lang[goods['654217']['name']]
board=[r for r in rows('rich_man.csv') if r['group']=='7']
assert len(board)==26
board_rule=lang['activity_desc_99174']
assert '双倍投掷2个骰子（奖励不翻倍）' in board_rule
assert '领取时会从当前探宝值中扣除' in board_rule
assert '回收比例:2025圣诞探宝币*1 回收为 通用加速1分钟*40' in board_rule
mult=[r for r in rows('activity_multiple_config.csv') if r['group']=='3']
assert [(r['id'],r['type'],r['param_num']) for r in mult]==[('1007','1','2'),('1008','2','2'),('1009','3','2')]
assert mult[2]['basevalue']=='10'
mult_rule=lang['activity_desc_99177']
for phrase in ['被掠夺损失也会增加','10人提升至20人','档位2，8，18','依然保留加成效果','立即失效']:
    assert phrase in mult_rule
assert lang['activity_multiple_buffdesc1']=='期间发出的货车完成奖励双倍。'
assert lang['activity_multiple_buffdesc3']=='期间新放置的挖掘机的奖励可抢人数双倍。'
pay=keyed('exchange.csv'); bp=[r for r in rows('battlepass_v2.csv') if r['type']=='99173']
assert act['99173']['para_3'].split('|')==['711239','711240']
assert [pay[x]['dollar'] for x in ['711239','711240']]==['4.99','19.99']
assert len(bp)==21 and all(r['pay_reward2'] for r in bp[1:])
assert next(r for r in bp if r['level']=='20')['levelTotalExp']=='7000'
proof={'version':'1.0.368 / 1905 / table_40092','activities':[act[x] for x in ['99173','99174','99175','99177']],
    'exchange_chains':chains,'currency':goods['654217'],'currency_name':lang[goods['654217']['name']],
    'board_group7':board,'board_parameters':keyed('rich_man_para.csv')['7'],
    'multiple_group3':mult,'bp_product_references':[pay[x] for x in ['711239','711240']],
    'rules':{k:lang[k] for k in ['activity_desc_99174','activity_desc_99175','activity_desc_99177',
        'activity_multiple_buffdesc1','activity_multiple_buffdesc2','activity_multiple_buffdesc3']},
    'limits':['historical test-marked static activity configuration, no live availability proof',
        'no claim of never-rerun exclusivity or free obtainable amount',
        'BP payment-to-column permission mapping not script-verified',
        'activity_cycle.guarantee4 is not interpreted as four-draw pity']}
(OUT/'christmas_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
result={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
    'checks':['99175->group27->reward->goods->CN permanent identities/costs verified for three rewards',
        '26-cell board group7, two dice not double rewards, score deduction and40-minute recycling text checked',
        'multiplier group3 and three distinct object rules/end-time treatment checked',
        'BP two cash product references verified separately from reward permissions'],
    'limits':proof['limits']}
(OUT/'christmas_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
