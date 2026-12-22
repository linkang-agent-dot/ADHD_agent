"""Resolve the seven-day title enum and Halloween preview/server-reward separation."""
import csv
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/dark_war_survival/probe_20261116')
OUT=Path(__file__).resolve().parent.parent/'DarkWar'
def source(name):return (BASE/'code'/name).read_text(encoding='utf-8-sig')
def section(name,first):
    raw=source(name); parts=re.split(r'(?=^function <)',raw,flags=re.M)
    for p in parts:
        m=re.match(r'^function <.*:(\d+),(\d+)>',p)
        if m and int(m[1])==first:return p
    raise AssertionError((name,first))
def table(name):
    with (BASE/'tables'/name).open(encoding='utf-8-sig',newline='') as f:
        return {r['id']:r for r in csv.DictReader(f)}
enum=source('EnumType.lst'); cfg=source('HalloweenMinigameConfig.lst')
marker=enum.index('; "DecorationType_TitleName"')
enum_fragment=enum[marker:marker+220]
assert re.search(r'SETTABLE\s+4 5 \d+k\s*; 3',enum_fragment)
for key,value in [('HalloweenNormalProgression','halloween_progression_normal'),
                  ('HalloweenChallengeProgression','halloween_progression_challenge')]:
    fragment=enum[enum.index('; "'+key+'"'):][:260]
    assert '; "'+value+'"' in fragment and 'SETTABLE' in fragment
assert all(k in cfg for k in ['"NightmareChallengeLevel"','"HalloweenChallengeProgression"',
                              '"NightmareLevel"','"HalloweenNormalProgression"'])
manager=source('HalloweenMinigameDataManager.lst')
assert '"DataCenter.HalloweenMinigame.HalloweenMinigameConfig"' in manager
preview=section('HalloweenMinigameDataManager.lst',227)
finish=section('HalloweenMinigameDataManager.lst',78)
request=section('HalloweenMinigameDataManager.lst',74)
icon=section('DecorationTemplateManager.lst',144)
assert all(k in preview for k in ['"reward_show"','"itemId"','"count"','"GetShowRewardList"'])
assert all(k in finish for k in ['"result"','"reward"','"UpdateFromFinish"','"AddOneReward"'])
assert all(k in request for k in ['"HalloweenMinigameFinish"','activityId','stageId','mode','result'])
assert all(k in icon for k in ['"type"','"DecorationType_TitleName"','"UITitleIcon"'])
normal=table('halloween_progression_normal.csv');goods=table('goods.csv');decor=table('decoration.csv')
lang=json.loads((BASE/'lang/ChineseSimplified.json').read_text(encoding='utf-8'))
assert [351110,1] in json.loads(normal['10']['reward_show'])
assert goods['351110']['para1']=='30055' and decor['30055']['type']=='3'
assert decor['30055']['para_gain']=='351110;604800' and lang[goods['351110']['name']]=='南瓜杀手（7天）'
bauble=table('bauble.csv')['100033']
assert goods['351109']['type']=='120' and goods['351109']['para1']=='100033' and bauble['goods']=='351109'
assert json.loads(bauble['name'])==[[1,1140057]] and lang['1140057']=='魔心南瓜'
assert json.loads(bauble['effect_description'])==[220053] and lang['220053']=='部队防御力'
build_marker=enum.index('; "BUILD_BAUBLE"')
assert re.search(r'SETTABLE\s+3 4 \d+k\s*; 120',enum[build_marker:build_marker+180])
stamp=section('HalloweenMinigameData.lst',122)
stamp_update=section('HalloweenMinigameData.lst',93)
assert all('"'+k+'"' in stamp for k in ['totalStamp','currentStamp','collectedThisTime','stampReward'])
assert '"stampInfo"' in stamp_update and '"ParseStampInfo"' in stamp_update
files=['EnumType.lst','HalloweenMinigameConfig.lst','HalloweenMinigameDataManager.lst','DecorationTemplateManager.lst','HalloweenMinigameData.lst']
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
       'type':'title / DecorationType_TitleName=3','item':'351110','entity':'30055','duration_seconds':604800,
       'enum_fragment':enum_fragment,'module_table_aliases':{'NightmareLevel':'halloween_progression_normal','NightmareChallengeLevel':'halloween_progression_challenge'},
       'client_preview_function':preview,'server_finish_function':finish,'finish_request':request,
       'title_type_consumer':icon,
       'pumpkin_wonder':{'entity':bauble,'goods':goods['351109'],'effect_label':lang['220053'],
                         'effect_value_unit':'raw1, not resolved as flat amount or percent'},
       'stamp_state_reader':stamp,'stamp_state_from_finish':stamp_update,
       'sources':[{'file':str(BASE/'code'/n),'sha256':hashlib.sha256((BASE/'code'/n).read_bytes()).hexdigest()} for n in files],
       'limitations':['reward_show remains preview; response handling does not prove server actually grants title',
           'module local Config aliases are resolved; not global Config or the unrelated nightmare_level table',
           'current effective AB/hotfix data source, actual schedule and receipt unverified',
           'seven-day duration does not establish activation-start or stacking/expiry policy',
           'five-seal wonder actual claim/payload/duration still unresolved']}
(OUT/'halloween_reader_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'result':'PASS','resolved_type':'seven-day title','preview_server_separation':True,'new_case_added':False},ensure_ascii=False))
