"""Check Thanksgiving identity despite Christmas names, tier-four trail and client timing gates."""
import json
from datetime import datetime
from pns_probe import ROOT, OUT, rows

act = rows('christmasbanquetact')[0]
assert act['id'] == '1' and act['openId'] == '1227_1001'
assert act['duration'] == '31' and act['giftTime'] == '30'
levels = rows('christmasbanquetlevel')
assert [int(r['level']) for r in levels] == [1, 2, 3, 4]
assert [int(r['needScore']) for r in levels] == [5000, 12000, 35000, 60000]
assert {'type': 9, 'id': 31106009, 'count': 1} in json.loads(levels[-1]['rewardsEnd'])
assert all(not any(z['id'] == 31106009 for z in json.loads(r['rewardsEnd'])) for r in levels[:-1])
items = {r['id']: r for r in rows('item')}
trail = items['31106009']
assert trail['name'] == '喷火南瓜（永久）' and '【拖尾】' in trail['description'] and trail['value'] == '-1'
ingredients = rows('christmasbanquetitem')
assert [(r['itemId'], r['scroe']) for r in ingredients] == [('49031008', '1'), ('49031009', '100')]
assert all('感恩节宴会' in items[r['itemId']]['description'] for r in ingredients)
lang = json.loads((ROOT / 'lang/zh-cn.json').read_text(encoding='utf-8'))
assert lang['christmasbanquet/text15'] == '感恩节宴会'
code = (ROOT / 'code/christmasbanquetdata.lua').read_text(encoding='utf-8')
opening = (ROOT / 'code/christmasbanquetopenwin.lua').read_text(encoding='utf-8')
assert 'function ChristmasBanquetData:CanFetchBanquetReward(christmasBanquetMapDto)' in code
assert 'local preGiftTime = preGiftTimeSec * 1000;' in code
assert 'ChristmasBanquetData:CheckHasSelfArmyAttened() == false' in code
assert 'curTime >= endTime - 1000' in code
assert 'actLo.duration * 60 * 1000' in code
assert 'function ChristmasBanquetData:IsLeftTimeNotEnoughtToOpenBanquet(dto)' in code
assert 'UnionData:IsHasAuthority("CHRISTMAS_BANQUET")' in opening
assert 'self.isEnought == false' in opening
assert 'RequireOpenChristmasBanquetAct (data)' in opening
assert 'score >= allScore' in opening
assert 'ChristmasBanquetData.playerActUnionId == 0 or ChristmasBanquetData.playerActUnionId == PlayerData:GetPlayerDto().unionId' in code
proof = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS',
         'act': act, 'levels': levels, 'permanent_trail': trail,
         'ingredients': [{'row': r, 'item': items[r['itemId']]} for r in ingredients],
         'identity_language': {k: lang[k] for k in ['christmasbanquet/text15', 'christmasbanquet/label2', 'christmasbanquet/text10', 'christmasbanquet/text31', 'christmasbanquet/text34']},
         'client_gates': {'gift_stage_seconds': 30, 'new_open_required_remaining_minutes': 31, 'actual_duration_verified': False,
                          'attendance_army_required': True, 'normal_ingredient_score': 1, 'premium_ingredient_score': 100},
         'limits': ['tier-four rewardsEnd payload is not proof of server eligibility or mail delivery',
                    '60000 is the tier-four threshold, not a verified deducted/cumulative total or cash price',
                    'joinUnionsTime0 vs twelve-hour language cannot establish effective membership eligibility',
                    'highGiftInterval5, visual ADV_REWARD_NUM6, openCd5/goTime10000 not interpreted as real reward cadence or duration',
                    'no active date, full ingredient income, actual draw probabilities or cash cost']}
(OUT / 'banquet_evidence.json').write_text(json.dumps(proof, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'result': proof['result'], 'theme': lang['christmasbanquet/text15'], 'tier4_trail': 31106009, 'gift_stage_seconds': 30, 'new_open_required_remaining_minutes': 31, 'limits': proof['limits']}, ensure_ascii=False))
