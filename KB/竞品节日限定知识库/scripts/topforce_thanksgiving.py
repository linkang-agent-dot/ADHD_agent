"""Check Thanksgiving login building paint and first-level paid map emoji separately."""
import csv
import json
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/Top-Force/probe_20261116/tables')
OUT=Path(__file__).resolve().parent.parent/'TopForce'
def rows(name):
    with (BASE/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def table(name):return {r['ID']:r for r in rows(name)}
acts=table('ActivityConf');login=table('ActivitySevenLoginTemplateConf');items=table('ItemConf')
building=table('BuildingSkinConf');skins=table('SkinConf');bp=table('ActivityBattlePassTemplateConf')
rules=table('RuleDescConf')
assert acts['100302']['TemplateID']=='2' and acts['100302']['TemplateType']=='SevenLoginTemplate'
rewards=json.loads(login['2']['Reward']);assert len(rewards)==7
assert rewards[0]==rewards[6]=={'Typ':1,'Id':102315,'Val':1}
assert items['102315']['SkinID']=='315' and items['102315']['Type']=='102'
assert building['315']['ItemID']=='102315' and building['315']['SkinName__CN']=='火鸡元帅'
assert '每日登入' in rules[acts['100302']['RuleDesc']]['Text__CN']
levels=[r for r in rows('BuildingSkinLevelConf') if r['ID']=='315']
assert next(r for r in levels if r['SkinLevel']=='0')['SkinCost']=='1'
assert next(r for r in levels if r['SkinLevel']=='1')['SkinCost']=='2'
assert acts['100301']['TemplateID']=='21' and bp['21']['DailyTaskGroup']=='4901'
bpr=[r for r in rows('ActivityBattlePassRewardConf') if r['BattlePassType']=='21']
assert len(bpr)==20 and {r['ScorePara'] for r in bpr}=={'1351'}
first=next(r for r in bpr if r['Level']=='1')
assert first['LevelTotalExp']=='200' and {'Typ':1,'Id':650008,'Val':1} in json.loads(first['PayReward'])
assert all(not any(x['Id']==650008 for x in json.loads(r['FreeReward'])) for r in bpr)
assert items['650008']['SkinID']=='6008' and json.loads(skins['6008']['UnlockPara'])==[650008]
assert skins['6008']['Name__CN']=='吃饱了' and skins['6008']['HaveAttr']==skins['6008']['UseAttr']=='[]'
assert bp['21']['PackageGroupID1']=='7941' and bp['21']['PackageGroupID2']=='0'
group=table('PackageGroupConf')['7941'];head=table('PackageHeadConf')[group['PackageID']]
product=table('PackageProductConf')[head['PackageProductID']]
assert product['Price']=='4.99' and product['ProductID']=='thanks_giving_day_battlepass_5'
tasks=[r for r in rows('TaskConf') if r['TaskGroup']=='4901'];assert len(tasks)==6
points=[sum(x['Val'] for x in json.loads(r['Reward']) if x['Id']==1351) for r in tasks]
assert points==[200,200,200,200,300,300]
assert bp['21']['IfUnlimited']=='True' and bp['21']['UnlimitedPoint']=='1000'
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
    'version':'com.project.idle.cd / 3.5.1 / 100002 / ria_release',
    'login':{'activity':acts['100302'],'template':login['2'],'item':items['102315'],
        'entity':building['315'],'levels':levels,'rule':rules['102']},
    'pass':{'activity':acts['100301'],'template':bp['21'],'first_level':first,'levels':20,
        'max_level_total_exp':max(int(r['LevelTotalExp']) for r in bpr),'item':items['650008'],
        'entity':skins['6008'],'group':group,'head':head,'product':product,'tasks':tasks,'rule':rules['21']},
    'limits':['seven ordered login reward positions; no server receipt or missed-day catch-up behavior verified',
        'two copies of one building paint, not two skins; upgrade consumption algorithm and permanence unverified',
        'emoji duration unverified; empty attribute arrays do not prove every external effect absent',
        '4.99 config price has no currency or live SDK price verification; level1 needs 200 points',
        'no exact server dates, actual task refresh count, lifetime total, exclusivity or rerun promise']}
(OUT/'thanksgiving_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','login_reward_positions':7,'same_paint_copies':2,
    'paid_emoji_first_level_points':200,'daily_task_rows':6,'pass_levels':20,'price_without_currency':'4.99'},ensure_ascii=False))
