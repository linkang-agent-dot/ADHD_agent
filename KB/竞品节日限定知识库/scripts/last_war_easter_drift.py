"""Verify trophy-count milestone to Easter emoji and separate social currencies."""
import csv
import json
import re
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/last_war/probe_20261116')
OUT=Path(__file__).resolve().parent.parent/'LastWar'
def table(name):
    with (BASE/'tables'/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return {r['id']:r for r in csv.DictReader(f)}
def code(name):return (BASE/'code'/(name+'.lua.dis')).read_text(encoding='utf-8')
def function(text,first_line):
    headers=[]
    for match in re.finditer(r'^(\s*)function <@[^\n]*:(\d+),(\d+)>[^\n]*$',text,re.M):
        headers.append((match.start(),len(match[1]),int(match[2]),int(match[3])))
    start,indent,_,last=next(r for r in headers if r[2]==first_line)
    end=next((r[0] for r in headers if r[0]>start and r[1]<=indent),len(text))
    return text[start:end]
lang=json.loads((BASE/'lang/zh_CN.json').read_text(encoding='utf-8'))
activity=table('activity')['99144']; cfg=table('activity_easter_egg')['1']; goods=table('goods')
assert activity['tableInfo']=='activity_easter_egg' and activity['tableInfoType']=='1'
assert activity['para1']=='2025-4-20-0-0-0' and activity['desc2']=='内网测试中'
assert lang[activity['name']]=='彩蛋漂流记' and cfg['score_item_id']=='992003'
milestones=[list(map(int,x.split(';'))) for x in cfg['task_stage_reward'].split('|')]
assert [r[0] for r in milestones]==[5,10,15,20,25] and milestones[3]==[20,992004,1]
assert lang[goods['992004']['name']]=='表情：爱心小兔'
assert '获得后自动使用' in lang[goods['992004']['description']]
assert '永久' not in lang[goods['992004']['description']]
assert lang[goods['992003']['name']]=='彩蛋奖杯'
assert cfg['throwing_cost']=='992001;1' and cfg['thumbs_up_give']==cfg['comment_give']=='992002;5'
assert cfg['coins_limit']=='100;100'
template=code('ActEasterEggTemplate'); manager=code('ActEasterEggTaskManager'); goal=code('ActEasterEggTaskGoalItem')
parse=function(template,181); progress=function(manager,188); receive=function(manager,36); gate=function(goal,38)
assert 'task_stage_reward' in parse and 'K"progress"' in parse and 'K"itemId"' in parse and 'K"count"' in parse
assert 'GetItemRealCount' in progress and 'score_item_id' in progress
assert 'K"progress"' in gate and 'LE if (R4 LE R3)' in gate
assert 'CheckTaskStageComplete' in gate and 'EasterReceiveStageReward' in gate
assert 'boxReceive' in receive and 'AddRewardsAndRes' in receive
rule=lang['activity_desc_99144']
for text in ['每个赞可获得','每收到1个评论','每抽消耗','每天最多放出99个彩蛋','放出彩蛋时始终为匿名状态']:
    assert text in rule
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
    'version':'1.0.368 /1905/table40092; script patch not independently bound',
    'activity':activity,'config':cfg,'milestones':milestones,
    'items':[{ 'item':goods[i],'name':lang[goods[i]['name']], 'description':lang[goods[i]['description']]}
             for i in ['992001','992002','992003','992004']],
    'reader_functions':{'parse_milestones':parse,'get_progress':progress,'claim_gate_and_request':gate,'stage_response':receive},
    'rule':rule,'limits':['twenty trophy item count checked by GetItemRealCount, not twenty task completions or twenty coins',
                         'claim response recorded/processed by client; no actual server receipt/grant executed',
                         'no explicit permanent duration or never-rerun/exclusivity promise for emoji',
                         'configured task IDs retained but their full income and free eligibility unresolved',
                         'social coin caps are separate from trophy progress; no cash cost/zero-spend guarantee',
                         '2025 test-marked activity is not silently joined to2026 Easter exchange29',
                         'surprise-egg display weights/probability text not treated as server verified probability']}
(OUT/'easter_drift_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','activity':99144,'progress_item':992003,'emoji_item':992004,'threshold':20,
                  'milestone_count':5,'permanent_verified':False},ensure_ascii=False))
