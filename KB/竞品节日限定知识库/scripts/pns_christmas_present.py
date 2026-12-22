"""Verify Christmas paid march reward and the same progress feeding ally gifts."""
import json
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from pns_probe import ROOT, rows

OUT=Path(__file__).resolve().parent.parent/'PuzzlesAndSurvival'
keyed=lambda n:{r['id']:r for r in rows(n)}
cfg=keyed('festivalchallengeactconfig')['19']; rewards=[r for r in rows('festivalchallengereward') if r['actId']=='19']
items=keyed('item'); gifts=keyed('giftfestivalchallengebase'); grades=keyed('platformgrade')
assert cfg['openId']=='1241_1001' and cfg['itemId']=='49029003'
assert cfg['secondOpenType']==cfg['thirdOpenType']=='2'
assert len(rewards)==84 and all(sum(r['grade']==g for r in rewards)==28 for g in ['1','2','3'])
target=next(r for r in rewards if r['id']=='3498')
assert target['grade']=='3' and target['giftLevel']=='28' and target['experience']=='3530'
assert next(r for r in rewards if r['grade']=='1' and r['giftLevel']=='28')['experience']=='3530'
assert json.loads(target['rewardStr'])=={'count':1,'id':31105096,'type':9}
assert not any(json.loads(r['rewardStr']).get('id')==31105096 for r in rewards if r['grade'] in ['1','2'])
item=items['31105096']
assert item['name']=='圣诞鹿车（永久）' and '【行军】' in item['description'] and item['value']=='-1'
products=[]
for field,gid,price in [('diamondCount','103236','4.99'),('thirdPrice','103237','19.99')]:
    assert cfg[field]==gid and gifts[gid]['actId']=='19'
    grade=grades[gifts[gid]['gradeId']]
    assert grade['currency']=='USD' and Decimal(grade['money'])/100==Decimal(price)
    products.append({'field':field,'gift':gifts[gid],'grade':grade,'USD_fallback':price})
present=keyed('christmaspresentact')['1']
assert present['festivalId']=='19' and present['openId']==cfg['openId'] and present['maxTimes']=='10'
assert '每天可以领取10份' in cfg['actInfoStr'] and '联盟内的其他指挥官' in cfg['actInfoStr']
code=(ROOT/'code/christmaspresentdata.lua').read_text(encoding='utf-8')
assert 'if v.openId==self.baseLo.openId then' in code and 'curScore=currActDto.exp' in code
assert 'if curScore>=self.baseRewardLos[i].score then' in code and 'num=self.curDto.useTimes' in code
challenge=(ROOT/'code/festivalchallengedata.lua').read_text(encoding='utf-8')
assert 'levelLo.grade==3' in challenge and 'actDto.payThird>0' in challenge
pricecode=(ROOT/'code/buygiftdata.lua').read_text(encoding='utf-8')
assert 'PlatFormUtil.curUtil.itemPrice[sku]' in pricecode and '(kfd.money or 0)/100' in pricecode
gift_ui=(ROOT/'code/festivalchallengegiftview.lua').read_text(encoding='utf-8')
assert 'getGradeGiftPriceData(self.challengeActLO.thirdPrice)' in gift_ui
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
    'version':'7.0.299/369/VersionTime7.2.654','config':cfg,'terminal_reward':target,'item':item,
    'products':products,'social_activity':present,'social_level_rows':rows('christmaspresentgivereward'),
    'social_reader':'matching openId selects FestivalChallenge DTO.exp; gift level compares same exp to ChristmasPresentGiveReward.score',
    'limits':['USD4.99/19.99 are fallback config, SDK region pricing has priority; no actual purchase',
              'third paid permission and3530 experience are two conditions, payment alone not immediate march grant',
              'no proof that buying third automatically includes second paid lane',
              'same progress feeds gift level, not proof ally gifts return that progress or contain this march skin',
              'gift maxTimes10 aligns daily rule, actual server receipt/dedup/reset/union eligibility untested',
              'no exact live date/year, full gift/experience income, actual march activation or rerun promise',
              'gift exp2/exp3 and drop string rates are retained fields, not verified expected income or draw probabilities']}
(OUT/'christmas_present_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','paid_lane':3,'level':28,'experience':3530,'permanent_march':31105096,
                  'USD_fallback':'19.99','ally_claim_daily_rule':10},ensure_ascii=False))
