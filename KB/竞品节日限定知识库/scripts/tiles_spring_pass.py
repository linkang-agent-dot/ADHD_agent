"""Check Spring title in select-pass paid lane; keep name card/frame navigation separate."""
import csv
import json
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/tiles_survive/probe_20261116')
OUT=Path(__file__).resolve().parent.parent/'TilesSurvive'
def rows(name):
    with (BASE/'tables'/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def table(name,key='InternalId'):return {r[key]:r for r in rows(name)}
lang=json.loads((BASE/'lang/zh-CN.json').read_text(encoding='utf-8'))
items=table('itemlist');navigation=table('get_more');group=table('select_pass_level_group')['55700054']
choose=table('select_pass_choose_group')['55800103'];packages=table('iap_package','Id');platform=table('iap_platform')
assert group['Id']==choose['Id']=='select_pass_2026spring'
assert choose['NewHeroGroup']=='55700054' and json.loads(choose['ChooseHeroGroup'])==[55700054]
assert choose['LastTime']=='604800' and len(json.loads(choose['PassDailyTaskGroup']))==7
levels=[r for r in rows('select_pass_level_main') if r['GroupId']=='55700054']
assert len(levels)==20
first=next(r for r in levels if r['Level']=='1')
assert first['TotalScore']=='0' and {'i_id':209429,'num':1} in json.loads(first['ItemReward_2'])
assert all(not any(z.get('i_id')==209429 for z in json.loads(r[f] or '[]'))
    for r in levels for f in ['ItemReward_0','ItemReward_1'])
paid=[]
for field,price in [('UnlockIapId','4.99'),('UnlockIapId_2','9.99')]:
    package=packages[group[field]];pay=platform[package['PayId']]
    assert pay['DefaultPrice']==price and package['Times']=='1'
    paid.append({'field':field,'package':package,'platform':pay})
assert items['209429']['Type']=='title_outlook' and '永久' in lang[items['209429']['Description']]
assert items['209428']['Type']=='lord_title' and '头像框' in lang[items['209428']['Description']]
assert items['209427']['Type']=='outlook_name_card' and '名片' in lang[items['209427']['Description']]
help=table('help_inside')[choose['HelpInside']];rule=lang[help['Description']]
assert '奖励中心' in rule and '每日任务和目标任务' in rule
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
    'version':'2.6.400 /1546/config1793617318', 'choose':choose,'group':group,
    'first_level':first,'levels':20,'last_level':next(r for r in levels if r['Level']=='20'),
    'paid_lanes':paid,'help':help,'rule_zh':rule,
    'cosmetics':[{'item':items[k],'name':lang[items[k]['Name']],
        'description':lang[items[k]['Description']],
        'navigation':[navigation[str(v)] for v in json.loads(items[k]['GetMore'])]} for k in ['209427','209428','209429']],
    'limits':['second paid lane contains title; payment/permission activation not executed or verified',
        'default prices4.99/9.99 have no currency or live regional SDK confirmation',
        'higher lane automatically including lower lane not established',
        'Spring description does not establish custom text or gifting like Valentine title',
        'name card/frame acquisition remains navigation-only; IAP blank RewardItem is not no-reward proof',
        'seven-day template is not an actual live start/end date; runtime reward-center delivery not verified']}
(OUT/'spring_pass_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','title_item':'209429','first_level':1,'first_score':0,
    'paid_default_prices':[4.99,9.99],'levels':20,'last_score':proof['last_level']['TotalScore']},ensure_ascii=False))
