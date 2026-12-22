"""Check Spring free-track terminal city skin, preserving income and live-gate gaps."""
import json
from datetime import datetime
from pathlib import Path
from pns_probe import ROOT, rows

OUT=Path(__file__).resolve().parent.parent/'PuzzlesAndSurvival'
cfg=next(r for r in rows('festivalchallengeactconfig') if r['id']=='11')
rewards=[r for r in rows('festivalchallengereward') if r['actId']=='11']
items={r['id']:r for r in rows('item')}
assert cfg['openId']=='1032_1020' and cfg['getOpenId']=='1032_1021'
assert '春节' in cfg['actInfoStr'] and '活动开启3天' in cfg['actInfoStr'] and '1天的领奖时间' in cfg['actInfoStr']
assert len(rewards)==87 and all(sum(r['grade']==g for r in rewards)==29 for g in ['1','2','3'])
free=sorted([r for r in rewards if r['grade']=='1'],key=lambda r:int(r['giftLevel']))
assert [int(r['giftLevel']) for r in free]==list(range(1,30))
assert [int(r['experience']) for r in free]==sorted(int(r['experience']) for r in free)
last=free[-1]
assert last['id']=='2702' and last['giftLevel']=='29' and last['experience']=='5530'
assert json.loads(last['rewardStr'])=={'count':1,'id':30102767,'type':9}
item=items['30102767']
assert item['name']=='灵蛇启运（永久）' and '永久' in item['description'] and item['itemChildType']=='6111'
surfaces=[r for r in rows('castlesurfaceconfig') if r['itemChildType']==item['itemChildType']]
assert len(surfaces)==1 and surfaces[0]['id']=='1072' and surfaces[0]['name']=='灵蛇启运'
code=(ROOT/'code/festivalchallengedata.lua').read_text(encoding='utf-8')
def fn(name):
    start=code.index('function FestivalChallengeData:'+name+'(')
    end=code.find('\nfunction ',start+1)
    return code[start:end if end!=-1 else len(code)]
level=fn('GetCurLevel'); flag=fn('GiftRewardCanGetFlag'); free_level=fn('getCurrActFreeLevelLo')
assert 'local lo = actCache[giftLevel] and actCache[giftLevel][1]' in level
assert 'exp >= totalExp' in level and 'totalExp=lo.experience' in level
assert 'currActFreeLevelLo = lvMap[1]' in free_level
assert 'levelLo.grade==2' in flag and 'actDto.paySecond>0' in flag
assert 'levelLo.grade==3' in flag and 'actDto.payThird>0' in flag
assert 'else\n                    canFlag=FestivalChallengeLevelType.GiftType_1' in flag
assert 'curLevel >= levelLo.giftLevel' in flag and 'actDto.receivedRewardSet' in flag
visit_targets={40306063,49029004}
exchange=rows('exchangegoods')
assert len(exchange)==365
matches=[r for r in exchange if any(x.get('id') in visit_targets for x in json.loads(r['costRewardStr'] or '[]'))]
assert not matches
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
    'version':'7.0.299/369/VersionTime7.2.654, static exports',
    'config':cfg,'free_track':free,'terminal_reward':last,'item':item,'city_surface':surfaces[0],
    'progress_item':items[cfg['itemId']],
    'reader_functions':{'free_level':free_level,'level':level,'claim_flag':flag},
    'visit_followup_limits':{'configs':[r for r in rows('festivalactconf') if r['id'] in ['11','21']],
                             'currencies':sorted(visit_targets),'exchangegoods_rows':365,
                             'festivalactmallitem_rows':len(rows('festivalactmallitem')),
                             'currency_matches':matches,
                             'limit':'inspected legacy mall and generic exchange only; visit output list is not limited-item source proof'},
    'limits':['free-track entitlement is not zero-spend attainability at5530 experience',
              'three-day acquire/one-day claim is rule text, not captured live server dates',
              '2/5/10 critical multipliers text does not establish probabilities, expected item use, or complete income',
              'surface.serverOpenDays19872000 retained raw; unit/effective account gate unresolved',
              'no actual grant, activation, currently active script patch or exclusive rerun promise',
              'paySecond/payThird gates are independent from free grade1; no paid price or automatically included lane claim']}
(OUT/'spring_pass_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','free_track_level':29,'experience':5530,'city_surface':1072,
                  'permanent_item':30102767,'zero_spend_attainability_verified':False},ensure_ascii=False))
