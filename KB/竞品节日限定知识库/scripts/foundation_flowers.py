"""Check social dual ranks and gifting copies; retain missing activity-entry binding."""
import json
from datetime import datetime
from pathlib import Path
from foundation_probe import BASE,load,language,flatten

OUT=Path(__file__).resolve().parent.parent/'Foundation';lang=language()
items={r['id']:r for r in load('item')};skins={r['id']:r for r in load('dress_up_main')}
main=next(r for r in flatten(load('activity_send_flower')) if r['Id']==8740001)
assert main['SendEventItem']==105300050 and main['SendPointNum']==main['ReceivePointNum']==1
assert main['SendRankReward']==8741001 and main['ReceiveRankReward']==8741002
assert main['SendRankCondition']==main['ReceiveRankCondition']==1000
ranks=list(flatten(load('activity_send_flower_rank')))
sent=[r for r in ranks if r['GroupID']==8741001];received=[r for r in ranks if r['GroupID']==8741002]
assert len(sent)==len(received)==7
assert [(r['RankHigh'],r['RankLow']) for r in sent]==[(1,1),(2,2),(3,3),(4,10),(11,20),(21,50),(51,100)]
assert [(r['RankHigh'],r['RankLow']) for r in received]==[(1,1),(2,2),(3,3),(4,10),(11,20),(21,50),(51,100)]
assert [r['RankItem'][0][0] for r in sent]==[34070011,34070011,34070011,34070012,34070013,34070014,60005]
assert [r['RankItem'][:2] for r in received[:3]]==[
    [[34010081,1],[34010082,3]],[[34010081,1],[34010082,2]],[[34010081,1],[34010082,1]]]
assert received[3]['RankItem'][0]==[34010082,1]
assert received[4]['RankItem'][0]==[34010081,1]
assert received[5]['RankItem'][0]==[34010083,1]
assert items[34010081]['useParam1']==items[34010082]['useParam1']==items[34010083]['useParam1']==34010081
assert items[34010081]['useParam2']==items[34010082]['useParam2']==-1
assert items[34010083]['useParam2']==2592000
assert '可赠送给其他行商，亦可自己使用' in lang[items[34010082]['desc']]
assert skins[34010081]['DressType']==1 and skins[34070011]['DressType']==7
assert set(skins[34010081]['GetwayParam1'])=={34010081,34010082,34010083}
assert [items[k]['useParam2'] for k in [34070011,34070012,34070013,34070014]]==[-1,2592000,604800,259200]
assert '永久连杀特效' in lang[items[34070011]['desc']]
rule=lang['Valentine_2026_flower_event_rule'];lottery=lang['Valentine_2026_flower_event_draw_rule']
assert '小时榜没有排行榜奖励' in rule and '仅有总榜' in rule
assert '每个服务器中奖玩家数量是平均的' in lottery
draw=[r for r in flatten(load('activity_send_flower_draw')) if r['GroupID']==main['DrawReward']]
assert len(draw)==6 and {r['ProgressNum'] for r in draw}=={99} and {r['DrawNum'] for r in draw}=={50}
assert all(r['DrawReward']==[[105300037,20]] for r in draw)
details=list(flatten(load('festivals_activity_details')))
bindings=[r for r in details if any(str(k) in str(r) for k in [8740001,8740002,8740003])]
assert bindings==[]
cosmetics=[34010081,34010082,34010083,34070011,34070012,34070013,34070014]
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS_WITH_GAPS',
    'version':'1.1.197.247850 /base only','activity':main,'send_rank':sent,'receive_rank':received,
    'flower':{'row':items[105300050],'name':lang[items[105300050]['name']],
        'description':lang[items[105300050]['desc']]},
    'cosmetics':[{'item':items[k],'name':lang[items[k]['name']],'description':lang[items[k]['desc']]} for k in cosmetics],
    'ship_entity':skins[34010081],'kill_effect_entity':skins[34070011],
    'rule':rule,'draw_rule':lottery,'draw':draw,'token_name':lang[items[105300037]['name']],
    'entry_bindings_in_current_details':bindings,
    'limits':['no direct8740001/2/3 binding in current festivals_activity_details; server attachment/live opening unverified',
        'ship self/friendship useParam2=-1; no independent runtime permanent-expiry or gift transaction check',
        'Send/ReceiveRankCondition1000 but display string says >; exact eligibility boundary not tested',
        'DrawNum50 scope and server balancing algorithm unknown; no per-player equal odds claim',
        'hourly leaderboard has no rank reward; total ranking only per rules',
        'no rose free total, price, rank spending cost or actual server reward receipt']}
(OUT/'flowers_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':proof['result'],'send_rank_tiers':len(sent),'receive_rank_tiers':len(received),
    'friendship_ship_rewards':True,'draw_rounds':len(draw),'entry_bindings':0},ensure_ascii=False))
