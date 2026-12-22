"""Verify Mermaid participation title, sign avatar, wheel and cross-theme shop payloads."""
import csv
import json
from datetime import datetime
from pathlib import Path

BASE = Path('D:/gamelab_cache/Wild_Water_World/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'WildWaterWorld'
def rows(name):
    return list(csv.DictReader((BASE / 'tables' / (name + '.csv')).open(encoding='utf-8-sig', newline='')))
items = {r['id']: r for r in rows('ItemCfg')}
sign = rows('MermaidSignCfg')
assert [int(r['signDay']) for r in sign] == list(range(1, 8))
assert ['美人鱼头像1', 1] in json.loads(sign[-1]['rewards'])
assert '永久' in items['美人鱼头像1']['desc']
dance = rows('MermaidDanceRewardCfg')
assert len(dance) == 1 and dance[0]['scoreId'] == '30'
assert ['美人鱼活动称号', 1] in json.loads(dance[0]['reward'])
assert json.loads(items['美人鱼活动称号']['descParams']) == ['无敌舞王', '攻击', '1%', '永久']
music_code = (BASE / 'code/MusicScoreRewardItem.ts').read_text(encoding='utf-8')
assert 'dance.playTimes>=this._itemCfg.scoreId' in music_code
assert 'claimDanceProgressReward()' in music_code
util = (BASE / 'code/MermaidUtil.ts').read_text(encoding='utf-8')
assert 't.playTimes>=i.scoreId' in util and 't.lucyScore>=i.score' in util
assert 'return t.filter((e=>e.season<=i))' in util
wheel = rows('MermaidTurntableRewardCfg')
assert len(wheel) == 16 and sum(int(r['weight']) for r in wheel) == 10000
assert [json.loads(r['fixedReward']) for r in wheel[:2]] == [['侃爷皮肤1', 1], ['远征船皮肤8', 1]]
assert all(r['weight'] == '5' and r['totalLimit'] == '1' for r in wheel[:2])
assert '永久' in items['侃爷皮肤1']['desc']
hero = next(r for r in rows('HeroSkinCfg') if r['actId'] == '侃爷皮肤1')
assert hero['skinId'] == '58001' and hero['skinName'] == '灵能大佬'
wheel_code = (BASE / 'code/MermaidLuckyWheelPop.ts').read_text(encoding='utf-8')
assert 'this._wheelDetail.lucyScore=t.lucyScore' in wheel_code
assert 'const e=t.wheelId;for(const t of e)this._leftTimes[t]&&this._leftTimes[t]--' in wheel_code
acc = rows('MermaidTurntableAccRewardCfg')
assert len(acc) == 60 and acc[-1]['score'] == '63600'
bp = rows('MermaidBattlePassCfg')
ticket_sums = {f: sum(n for r in bp for k, n in json.loads(r[f]) if k == '活动26美人鱼_抽奖券') for f in ['freeReward', 'payReward']}
assert len(bp) == 30 and ticket_sums == {'freeReward': 10, 'payReward': 75}
shops = {r['itemId']: r for r in rows('MermaidFestivalShopCfg')}
assert len(shops) == 78
for sid, name, amount in [('1', '远征船皮肤7', 5700), ('2', '远征船皮肤4', 7050), ('10', '蜜雪皮肤1', 4950), ('11', '肯德基皮肤1', 4950), ('12', '春节活动头像框', 2000), ('13', '春节活动聊天框', 3000), ('14', '春节活动称号', 5250), ('16', '美人鱼头像2', 200), ('17', '美人鱼头像3', 200)]:
    assert json.loads(shops[sid]['item']) == [name, 1]
    assert json.loads(shops[sid]['price']) == ['活动26美人鱼_货币', amount]
proof = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS',
         'version': '1.3.4 / 456 / IT.apk export', 'sign': sign, 'sign_avatar': items['美人鱼头像1'],
         'dance': dance, 'dance_title': items['美人鱼活动称号'], 'participation_counter': 'dance.playTimes',
         'wheel_rows': wheel, 'wheel_items': [items['侃爷皮肤1'], items['远征船皮肤8']], 'hero_skin': hero,
         'score_milestones': acc, 'battlepass': bp, 'ticket_sums_by_column': ticket_sums,
         'shop_rows': list(shops.values()), 'choice_library': rows('MermaidSelectRewardLibCfg'),
         'limits': ['playTimes is a server counter; not proof every launch or failed game counts',
                    'fixed raw weight sum10000 with totalLimit1 is not a stationary live drop probability or pity',
                    'wheel points and results come from server, client animation random is not draw algorithm',
                    'choice library filtered by world season; not all106 rows available at once',
                    'ship8 duration unspecified; permanent hero/title/avatar do not imply permanent every ship',
                    'old theme item reused in shop is not proof of live rerun, discount or equal currency value',
                    'BP columns totals10/75 tickets kept separate; no cash cost or full free income verified']}
(OUT / 'mermaid_evidence.json').write_text(json.dumps(proof, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'result': proof['result'], 'dance_participation_count': 30, 'sign_avatar_day': 7, 'wheel_slots': 16, 'shop_rows': 78, 'ticket_sums': ticket_sums}, ensure_ascii=False))
