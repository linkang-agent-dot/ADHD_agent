"""Check Christmas cooperation rules and preserve conflicting configuration sources."""
import csv
import json
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/dark_war_survival/probe_20261116')
OUT=Path(__file__).resolve().parent.parent/'DarkWar'
def read(folder,name):
    with (BASE/folder/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def keyed(name):return {r['id']:r for r in read('tables',name)}
lang=json.loads((BASE/'lang/ChineseSimplified.json').read_text(encoding='utf-8'))
panel=keyed('activity_panel.csv'); goods=keyed('goods.csv'); deco=keyed('decoration.csv')
assert panel['640003']['story']=='1050525' and panel['640003']['needMainCityLevel']=='8'
rule=lang['1050525']
for phrase in ['每制作完成一个圣诞礼物，可获得1个礼物兑换券','最高等级为7级',
    '宴会结束后，可继续捐献','三种奖励类型中任选其一','随机获得1种']:
    assert phrase in rule
main=read('curated','l_christmas_main.csv')
dt=next(r for r in main if r['id']=='640003' and r['source']=='datatable')
net=next(r for r in main if r['id']=='640003' and r['source']=='lua_msgs')
assert dt['gift_good_id']==net['gift_good_id']=='241711'
assert dt['ticket_good_id']==net['ticket_good_id']=='241712'
assert dt['tree_items']=='241713;1;1;1|241714;1;5;5|241715;1;10;10'
assert net['tree_items']=='241713;1;10;1|241714;1;20;2|241715;1;30;3'
assert dt['tree_pass_giftid']==net['tree_pass_giftid']=='324200023'
assert len(dt['tree_pass'].split('|'))==7 and len(net['tree_pass'].split('|'))==2
levels=read('curated','l_christmas_tree_levels.csv')
dt_levels=[r for r in levels if r['activity_id']=='640003' and r['source']=='datatable']
net_levels=[r for r in levels if r['activity_id']=='640003' and r['source']=='lua_msgs']
assert [r['exp_upgrade'] for r in dt_levels]==['500','1000','1500','2000','3000','4000','0']
assert [r['exp_upgrade'] for r in net_levels]==['100']*6+['0']
assert goods['241702']['para1']=='30041' and '14天' in lang[goods['241702']['name']]
assert deco['30041']['para_gain']=='241702;1209600'
assert '捐赠战令' in lang[deco['30041']['gain_desc']]
assert goods['241703']['para1']=='60004' and deco['60004']['para_gain']=='241703;2592000'
assert '30天' in lang[goods['241703']['name']]
assert len(read('tables','Christmas2026_MergeItems.csv'))==0
orders=read('tables','Christmas2026_MergeOrders.csv')
assert len(orders)==10 and set(orders[0])=={'id','char_asset'} and {r['char_asset'] for r in orders}=={'1'}
proof={'version':'1.250.670 / 1631 / datatable1627 / lua1758',
    'activity':[panel[x] for x in ['640003','640004','640007']],
    'cooperation_rule':rule,'datatable_main':dt,'lua_msgs_main':net,
    'datatable_levels':dt_levels,'lua_msgs_levels':net_levels,
    'source_boundary':'curated tables preserve both source variants; runtime selection is not resolved',
    'title':{'goods':goods['241702'],'name':lang[goods['241702']['name']],
        'entity':deco['30041'],'entity_name':lang[deco['30041']['name']],
        'acquisition_text':lang[deco['30041']['gain_desc']]},
    'chatframe':{'goods':goods['241703'],'name':lang[goods['241703']['name']],'entity':deco['60004']},
    'merge_stub':{'items':0,'orders':len(orders),'columns':list(orders[0]),'char_asset_values':['1']},
    'limits':['datatable vs lua_msgs source selection unresolved; no effective upgrade threshold/cost claim',
        'tree-pass reward-group payloads not obtained; acquisition text is not verified server award',
        'no live schedule, gift price, actual random weights or free obtainable total',
        '640003/640016 are variants, not proof of two live event periods']}
(OUT/'christmas_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
result={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS_WITH_GAPS',
    'checks':['alliance tree->banquet level and gift creation->ticket->ally exchange rules',
        'dual-source material/level/pass differences preserved explicitly',
        '14-day title entity and purchase-source text;30-day chatframe identity',
        '2026-named merge files checked as empty/stub data, not a reconstructed feature'],
    'gaps':proof['limits']}
(OUT/'christmas_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
