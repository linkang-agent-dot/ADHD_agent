"""Verify Spring game missions to seven fifteen-day construction appearances."""
import json
from datetime import datetime
from pathlib import Path

ROOT=Path('D:/gamelab_cache/sgzzlb/probe_20261116')
OUT=Path(__file__).resolve().parent.parent/'Sgzzlb'
def read(name):return json.loads((ROOT/'config_json'/name).read_text(encoding='utf-8-sig'))
act=read('39d17fcf_act_extra_try_autochess.json')['77001']
missions=read('24066606_2025春节任务成就.json')
city=read('10bc722a_city_marvel.json'); skins=city['city_marvel_skin']
terms=json.loads((ROOT/'game_text/tips.json').read_text(encoding='utf-8'))
assert act['mission_cfg']=='2025春节任务成就' and len(missions)==7
expect=[('101',1,8,236141,'荷池花灯','坊市'),('102',2,8,236142,'迎春戏台','坊市'),
        ('103',3,8,236143,'灯彩长廊','坊市'),('104',1,3,236140,'吉运鼓楼','坊市'),
        ('105',2,3,236138,'祈愿古树','广场'),('106',3,3,236139,'新春不夜城','城墙'),
        ('107',1,None,236137,'万象更新殿','主殿')]
chains=[]
for mid,count,rank,sid,name,part in expect:
    mission=missions[mid]; conditions=list(mission['condition_datas'].values())
    assert len(conditions)==1 and conditions[0]['params']['target_value']==count
    if rank is not None:assert conditions[0]['params']['rank']==rank
    assert {'count':1,'id':sid,'type':'marvel_skin'} in mission['reward']
    skin=skins[str(sid)]; desc=terms[str(skin['desc'])]
    assert skin['id']==sid and skin['show_name']==name and skin['skin_suit']==3
    assert skin['limit_time']==1296000 and skin['default_get'] is False
    assert '效果持续15天' in desc and part in desc
    chains.append({'mission':mission,'skin':skin,'description':desc,'part':part})
assert '组队' in missions['107']['desc']
suit=next(r for r in city['city_marvel_skin_suit'] if r['id']==3)
assert suit['name']=='奇观春节套装'
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
       'version':'2085.1803 /2085/build1800/script1914, static exports',
       'activity_extension':act,'mission_chains':chains,'suit':suit,
       'duration_text_days':15,'duration_raw':1296000,
       'text_source':'game_text/tips.json numeric description IDs61205-61211, not lang.json string substitutions',
       'limits':['actual mission counting/claiming and current event schedule not executed or independently bound to live state',
                 'participation1/2/3, top3 one/two/three, teamone are task descriptions and parameters, not proof entering/leaving a match qualifies',
                 'fifteen-day duration explicitly in text; activation start, repeat stacking, expiry and automatic suit assembly untested',
                 'seven marvel_skin rewards are construction appearances, not seven hero skins or a simultaneously granted whole-city permanent skin',
                 'skin_suit3 group membership is not proof all seven fit every city at once or a collect-all bonus',
                 'autochess_task_type is a different task enum set, not used to interpret these condition_datas IDs',
                 'other item/material rewards retained by type, no unverified cash/free eligibility conversion']}
(OUT/'spring_marvel_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','extension_id':77001,'missions':7,'appearance_rewards':7,'duration_text_days':15,
                  'permanent':False},ensure_ascii=False))
