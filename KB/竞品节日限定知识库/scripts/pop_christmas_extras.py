"""Check Christmas emoji contents and keep the linked stone-hammer gift mismatch explicit."""
import json
from datetime import datetime
from pathlib import Path
from pop_probe import BASE, rows, table, language

OUT=Path(__file__).resolve().parent.parent/'PopEpoch'
items=table('ItemSpec'); acts=table('ActivitySpec'); lang=language()
box=items['11153']
assert box['reward_list']==[{'id':i,'count':1,'__type__':'Item'} for i in [15006,15007,15008]]
assert box['reward_preview']==[]
emojis={r['item']:r for r in rows('EmojiSpec') if r['item'] in [15006,15007,15008]}
assert set(emojis)=={15006,15007,15008}
names=['自食其“饼”','歪鼻子雪人','贪心袜子']
for item_id,expected in zip([15006,15007,15008],names):
    assert lang[items[str(item_id)]['name']]==lang[emojis[item_id]['name']]==expected
assert acts['101103']['param']=='101103' and acts['101103']['type']==1012
tab=table('GiftPackTabSpec')['101103']; packs=table('GiftPackSpec')
assert tab['giftpack_id']==list(range(10110301,10110311))
linked=[packs[str(i)] for i in tab['giftpack_id']]
assert not any(r['id'] in [11095,11099] for p in linked for r in p['reward'])
assert all(any(r['id']==11201 for r in p['reward']) for p in linked[1:])
assert lang[items['11201']['name']]=='石锤' and '遗迹挖掘' in lang[items['11201']['desc']]
assert '寻找圣诞树' in lang[items['11095']['desc']]
code=lambda name:(BASE/'code'/(name+'.lua.txt')).read_text(encoding='utf-8')
const=code('activityconst'); gift_ui=code('uiactivitygift'); activity=code('utils_activity')
main=code('uiexcavaterelicmain'); grid=code('uiexcavaterelicitem'); floor=code('uiexcavaterelicfloorrewardcell')
assert 'GiftPackShop = 1012' in const
assert 'GetSubActivitySpecByType(self.activity.specId, EActivityType.GiftPackShop)' in gift_ui
assert 'string.split_to_numbers(self.gift_activity_info.param, ",")' in gift_ui
assert 'if sub_spec.type == sub_activity_type then' in activity
assert 'Game.spec.GiftPackTabSpec.get_by_id(tab_id)' in activity
assert 'table.select(tab_info.giftpack_id' in activity and 'Game.spec.GiftPackSpec.get_by_id(source)' in activity
assert 'Utils.Activity.GetGiftPackStatus(self.activity.specId, tab_id)' in gift_ui
assert 'local now = Game.time.timestamp_ms()' in activity and 'gift_pack_status.is_valid = true' in activity
assert 'local cost_item = self.layer_info.consume' in grid and 'Utils.Item.CheckItemEnough(cost_item, true)' in grid
assert 'GameRequest.ExcavateRelicExcavate(self.grid_id)' in grid
assert 'if value == Statue_value and table.index(excavate_relic.excavatedGridIds, grid_id) < 0 then' in grid
assert 'if excavate_relic.wipeFinish then' in grid and 'GameRequest.ExcavateRelicEnterNextLayer()' in grid
assert 'not excavate_relic.chooseRewardIndexes[self.layer_info.numberlayers]' in grid
assert 'if #floor_info.select > 0 then' in floor and 'for i, reward in ipairs(floor_info.rewards)' in floor
assert 'self:OpenGridItem(req.gridId, res.rewards)' in main and 'res.bombGridRewards' in main
def section(text,start,end):
    begin=text.index(start); return text[begin:text.index(end,begin)]
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS_WITH_GAPS',
    'scope':'unbound static table snapshot, not live game or package-version binding',
    'box':box,'box_name':lang[box['name']],
    'emoji_entities':[{'item':items[str(i)],'emoji':emojis[i],'name_zh':n} for i,n in zip([15006,15007,15008],names)],
    'gift_branch':{'link_status':'static Lua reader confirms subactivity type1012 -> param -> tab -> pack IDs; live timing/state not captured','activity':acts['101103'],'tab':tab,'packs':linked,
                   'actual_tool_item':items['11201'],'actual_tool_name':lang[items['11201']['name']],
                   'actual_tool_description':lang[items['11201']['desc']]},
    'reader_evidence':{'subactivity_lookup':section(activity,'function Activity.GetSubActivitySpecByType','---@param activity_id'),
                       'gift_infos':section(activity,'function Activity.GetGiftPackInfos','-- 重新排序礼包活动信息列表'),
                       'valid_tab':gift_ui[gift_ui.index('function UIActivityGift:GetValidTabIdList'):],
                       'grid_click':grid[grid.index('function UIExcavateRelicItem:OnButtonClick'):],
                       'server_response':section(main,'function UIExcavateRelicMain:OnServerResponse','function UIExcavateRelicMain:GotoNextFloor')},
    'limitations':['reward_list establishes three configured box content entries, not executed opening/grant behavior',
                  'no permanence or exclusive-duration claim from is_time_limit false alone',
                  'linked gift page contains stone hammer11201, no broom11095/hot-wine11099; do not price Christmas clearing from it',
                  'cannot choose which static branch is currently effective; raw tables and Lua not independently bound to base APK',
                  'grid positions/actual rewards come from server state; local predicted item.num decrement is not server deduction proof',
                  'no current server schedule, runtime mail/opening or free-to-level20 proof']}
(OUT/'christmas_extras_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':proof['result'],'emoji_items':[15006,15007,15008],
                  'gift_branch_tool':11201,'christmas_tool_price_resolved':False},ensure_ascii=False))
