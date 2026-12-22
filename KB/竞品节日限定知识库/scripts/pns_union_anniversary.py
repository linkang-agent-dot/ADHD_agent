"""Check a permanent anniversary frame behind building progress, contribution and paid lane."""
import json
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from pns_probe import ROOT, rows

OUT=Path(__file__).resolve().parent.parent/'PuzzlesAndSurvival'
keyed=lambda n:{r['id']:r for r in rows(n)}
cfg=keyed('unionfestivalchallengebase')['1']
assert cfg['buildName']=='2周年纪念碑' and cfg['unionLevel']=='2' and cfg['castleLevel']=='6'
assert cfg['secondGiftId']=='105101' and cfg['delayRewardDay']=='1'
reward=keyed('unionfestivalchallengereward')['50']
assert reward['actId']=='1' and reward['grade']=='2'
assert reward['experience']=='17550' and reward['playerNeedExp']=='400'
assert json.loads(reward['rewardStr'])=={'count':1,'id':30101381,'type':9}
item=keyed('item')['30101381']
assert item['name']=='2周年头像框（永久）' and item['itemType']=='300' and item['value']=='-1'
assert '永久' in item['description'] and '头像框' in item['description']
gift=keyed('giftunionfestivalchallengebase')[cfg['secondGiftId']]
grade=keyed('platformgrade')[gift['gradeId']]
assert gift['actId']=='1' and grade['currency']=='USD' and Decimal(grade['money'])/100==Decimal('4.99')
all_rewards=[r for r in rows('unionfestivalchallengereward') if r['actId']=='1']
assert len(all_rewards)==75 and all(sum(r['grade']==g for r in all_rewards)==25 for g in ['1','2','3'])
code=lambda n:(ROOT/'code'/(n+'.lua')).read_text(encoding='utf-8')
data=code('unionfestivalchallengedata'); window=code('unionfestivalchallengeawardwin')
cell=code('unionfestivalchallengeawarditemlist'); gift_ui=code('unionfestivalchallengegiftview')
assert 'award[2] = lo' in data and 'grade = 2' in data
assert 'self.actData.playerActData.paySecond or 0' in window
assert 'buildExp = data.actData.buildingDto.exp' in cell and 'playerExp = data.actData.playerActData.exp' in cell
assert 'buildExp >= lo.experience and playerExp >= lo.playerNeedExp' in cell
assert 'data.gradeOpen2 > 0' in cell and 'HasGetLevelReward(data.actId, lo.id)' in cell
assert 'if state == 3 then' in cell and 'serverParam.id = lo.id' in cell and 'RequireReceiveReward(serverParam)' in cell
assert 'getGradeGiftPrice(self.challengeActLO.secondGiftId)' in gift_ui
assert 'RequireBuyUnionFestivalChallengeGift({giftId = self.challengeActLO.secondGiftId})' in gift_ui
assert 'getBaseDataLO("GiftUnionFestivalChallengeBase", giftFestivalId)' in data
for phrase in ['盟主及R4','建筑持续时间结束后消失','3天','1天领奖','10钻石']:
    assert phrase in cfg['desc']
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
    'version':'7.0.299/369/VersionTime7.2.654','config':cfg,'reward':reward,'item':item,
    'paid_product':gift,'platform_grade':grade,'USD_fallback':'4.99',
    'client_route':{'building_progress':'buildingDto.exp, or seasonBuildingDto.exp fallback',
                    'personal_progress':'playerActData.exp','paid':'playerActData.paySecond',
                    'click':'only row state3 sends its lo.id; previously received row becomes state4'},
    'limits':['three necessary client row gates, not a server grant or complete eligibility audit',
              '17550 building experience and400 personal contribution are different counters, not two personal thresholds or monetary costs',
              'payment alone not enough; USD fallback may be overridden by SDK region price',
              'temporary monument duration is not permanent-frame duration; exact building lifetime tiers not parsed',
              'no exact live date/year, actual building placement, membership switch behavior, contribution income or receipt',
              'no conversion of experience to a fixed material quantity or minimum cash spending',
              'three-day construction/one-day claim and leftover-material10diamond are rule text, not live state verified']}
(OUT/'union_anniversary_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','frame_item':30101381,'building_exp':17550,'personal_exp':400,
                  'paid_lane':2,'USD_fallback':'4.99'},ensure_ascii=False))
