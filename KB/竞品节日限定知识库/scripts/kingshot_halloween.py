"""Check Halloween rank duration tiers from corrected snapshot and decompiled preview code."""
import json
from datetime import datetime
from pathlib import Path
from kingshot_probe import BASE,load

OUT=Path(__file__).resolve().parent.parent/'Kingshot'
items=load('item_config');skins=load('skin_config');lang=load('lang')
act=next(r for r in load('place_base_config') if r['activity_id']==2901001)
ranks=sorted([r for r in load('place_rank_reward') if r['activity_id']==2901001],key=lambda r:r['rank_range'])
assert [r['rank_range'] for r in ranks]==[1,2,3,5,10,25,50,200,500]
assert all(r['rank_reward'][:2]==[302533,1] for r in ranks[:5])
assert ranks[5]['rank_reward'][:2]==[302534,1]
assert all(not {302533,302534}&set(r['rank_reward'][::2]) for r in ranks[6:])
assert items['302533']['result_condition']==[6000150,-1]
assert items['302534']['result_condition']==[6000150,2592000]
assert skins['6000150']['skin_type']==1 and skins['6000150']['permanent_item']==302533
assert lang['skin_ui_04']=='城镇'
assert '永久' in lang[items['302533']['name']] and '30天' in lang[items['302534']['name']]
assert '攻击力+2%' in lang[items['302533']['desc']] and '攻击力+2%' in lang[items['302534']['desc']]
assert act['jackpot_reward']==620197 and lang[items['620197']['name']]=='万圣节糖果'
assert lang['halloween_ui_01']=='女巫大作战'
read=(BASE.parent/'lua/game_read_HalloweenPumpkinRead.lua').read_text(encoding='utf-8')
view=(BASE.parent/'lua/game_module_ui_view_halloween_HalloweenPumpkinRankRewardView.lua').read_text(encoding='utf-8')
assert 'slot0.rank_range < slot1.rank_range' in read
assert 'slot7 + 1' in view and 'slot12.rank_range' in view
assert 'slot7.rank_range > 5 and slot7.rank_range <= 10' in read
intervals=[];previous=0
for rank in ranks:
    intervals.append({'from':previous+1,'to':rank['rank_range'],'config':rank})
    previous=rank['rank_range']
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
    'version':'1.12.11 /164/164_28 corrected deliverable','activity':act,'rank_intervals':intervals,
    'permanent':{'item':items['302533'],'name':lang[items['302533']['name']],
        'description':lang[items['302533']['desc']]},
    'thirty_days':{'item':items['302534'],'name':lang[items['302534']['name']],
        'description':lang[items['302534']['desc']]},'entity':skins['6000150'],
    'jackpot_item':{'id':620197,'name':lang[items['620197']['name']]},
    'code':{'reader':'game_read_HalloweenPumpkinRead.lua','view':'game_module_ui_view_halloween_HalloweenPumpkinRankRewardView.lua',
        'format':'decompiled Lua text, not executed','preview':'ascending rank_range; previous+1 to current range',
        'mail_helper':'GetRankRewardConfigsForMail only builds up to10; lower-tier delivery unresolved'},
    'limits':['static rank config and preview, not actual current server schedule or award receipt',
        'rank score/cost distribution and required spending not established',
        'mail helper excludes lower tier; no claim about actual30-day mail delivery',
        'same skin different duration; not two distinct castle appearances',
        'Kingshot source cannot fill WOS missing numeric config despite template similarity']}
(OUT/'halloween_rank_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','permanent_rank_config':[1,10],'thirty_day_rank_config':[11,25],
    'same_skin':6000150,'duration_seconds':2592000,'intervals':len(intervals)},ensure_ascii=False))
