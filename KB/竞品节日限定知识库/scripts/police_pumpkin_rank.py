"""Verify Pumpkin Chase rank rewards are one city skin with two durations."""
import json
from datetime import datetime
from pathlib import Path
from police_probe import BASE, rows, table, language

OUT=Path(__file__).resolve().parent.parent/'PoliceChief'
lang=language(); items=table('item'); skins=table('setting_skin')
activity=table('activity')['10129']; base=rows('activity_pound_base_config')[0]
assert base['activity_id']=='10129' and base['rank_reward']=='101291'
assert base['attack_cost']=='22806001;20' and base['daily_reward_requirement']=='300'
assert lang[activity['text_title']]=='Pumpkin Chase'
ranks=[r for r in rows('rank_reward') if r['rank_group']==base['rank_reward']]
assert len(ranks)==8
assert [(r['rank_min'],r['rank_max']) for r in ranks]==[('1','1'),('2','2'),('3','3'),('4','5'),('6','10'),('11','25'),('26','50'),('51','200')]
assert all(r['reward'].split('|')[0]=='23501013;1' for r in ranks[:5])
assert ranks[5]['reward'].split('|')[0]=='23501014;1'
assert all('23501013' not in r['reward'] and '23501014' not in r['reward'] for r in ranks[6:])
for item_id,duration in [('23501013','-1'),('23501014','2592000')]:
    assert items[item_id]['para1']=='10011' and items[item_id]['para2']==duration
    assert item_id in skins['10011']['unlock_item'].split('|')
assert 'permanently' in lang[items['23501013']['desc']]
assert '30 days' in lang[items['23501014']['desc']]
assert skins['10011']['type']=='1' and skins['10011']['condition']=='10129;1'
code=lambda n:(BASE/'code'/(n+'.decompiled.lua')).read_text(encoding='utf-8')
model=code('ActivityHalloweenPumpkinData'); preview=code('ActivityHalloweenPumpkinRankRewardWindow')
ranking=code('ActivityHalloweenPumpkinRankWindow'); const=code('ExteriorConsts')
assert 'CITY = 1' in const
assert 'if row:activity_id() == self.activityId_ then' in model
assert 'return row and row:rank_reward() or 0' in model
assert 'self.activity_:getRankRewardGroup()' in preview and 'RankRewardTable:getIdsByRankGroup(groupId)' in preview
assert 'item:showRewards(RankRewardTable:getRewardItemList(id))' in preview
assert 'self.myScore_ = params.my_score or 0' in ranking
assert lang['ACTIVITY_HALLOWEEN_POUND_ATTACK_RANK_SUBTITLE_3']=='Capture Points'
assert 'xyd.mid.POUND_ATTACK, msg' in model and 'poolShareNum = params.pool_share_num or 0' in model
monsters=rows('activity_pound_monster_config'); drop=table('dropbox')
dropids={r[k] for r in monsters for k in ['attack_reward','defeat_reward'] if r[k]!='0'}
assert dropids=={'6003001','6003002','6003003'}
assert all('23501013' not in drop[k]['show_rate'] and '23501014' not in drop[k]['show_rate'] for k in dropids)
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
       'scope':'static tables and reconstructed LuaJIT UI/model, not server settlement',
       'activity':activity,'base':base,'rank_rows':ranks,
       'items':[items[k] for k in ['23501013','23501014']],'skin':skins['10011'],
       'names':{k:lang[items[k]['name']] for k in ['23501013','23501014']},
       'monsters':monsters,'normal_dropboxes':[drop[k] for k in sorted(dropids)],
       'rank_label':'Capture Points','rank_reward_reader':'model.getRankRewardGroup -> RankRewardTable.getIdsByRankGroup -> getRewardItemList',
       'limitations':['no runtime leaderboard/settlement/mail, ranking scope, live dates or minimum spending verified',
                     'table open_days8 is a template, not actual eight-day live proof',
                     'top10 permanent and11-25 thirty-day city skin differ from activity10134 player-card rank rewards',
                     'server returns points/attack rewards/pool shares; local preview floor formula or show_rate not a verified probability',
                     'twenty apples is normal configured attack cost, not proof free combos charge twenty or all attacks have same cost',
                     'absence from three normal dropboxes does not rule out other acquisition routes',
                     'no exclusive-to-festival or never-rerun promise; reconstructed bytecode not live execution']}
(OUT/'pumpkin_rank_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','city_skin':'10011','permanent_ranks':'1-10','thirty_day_ranks':'11-25',
                  'source_rank_group':'101291','normal_attack_apples':20},ensure_ascii=False))
