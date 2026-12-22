"""Resolve SS numeric refs by InternalId and check collection milestones/free coupons."""
import csv
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path('D:/gamelab_cache/State_of_Survival/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'StateOfSurvival'


def rows(name):
    with (ROOT / 'tables' / (name + '.csv')).open(encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))


def table(name):
    return {r['InternalId']: r for r in rows(name)}


group, suit, decoration, dress, collection, reward, items, getmore, goto = (table(n) for n in [
    'activity_festival_navigation_decoration_group', 'activity_festival_navigation_decoration_suit',
    'activity_festival_navigation_decoration', 'dress_up_main', 'storehouse_collection_main',
    'activity_festival_navigation_decoration_suit_reward', 'itemlist', 'get_more', 'goto'])
assert 281000046 in json.loads(group['83900085']['DecorationSuit'])
s = suit['281000046']
assert s['CollectionSuit'] == '175200213'
decos = [decoration[str(k)] for k in json.loads(s['DecorationId'])]
assert len(decos) == 7
assert {int(d['Resource1']) for d in decos} == set(json.loads(collection['175200213']['CollectionComponentDressup']))
assert all(d['Getmore'] == '27000983' for d in decos)
assert getmore['27000983']['Name_zh'] == '晶核抽奖机'
assert goto[getmore['27000983']['Goto']]['Param'] == 'ActivityPointsLottery'
assert dress['29201543']['Name_zh'] == '星帆启航' and dress['29201544']['Name_zh'] == '星帆工坊'
assert '永久' in items['224880']['Name_zh'] and '永久' in items['224881']['Name_zh']
rewards = [reward[str(k)] for k in json.loads(s['ChestReward'])]
assert [int(r['Num']) for r in rewards] == list(range(1, 8))
assert json.loads(rewards[0]['RewardItem']) == [{'i_id': 225193, 'num': 20}]
assert all(json.loads(r['RewardItem']) == [{'i_id': 215361, 'num': 1}] for r in rewards[-2:])
assert '不会回收' in items['215361']['Description_zh']
assert '2026-10-27' in items['225193']['Description_zh']
preview = (ROOT / 'code/bigfestivalsuitpreviewuimediator.lua').read_text(encoding='utf-8')
claim = (ROOT / 'code/bigfestivalsuitcollectprogresspopupslotcell.lua').read_text(encoding='utf-8')
assert 'StoreHouseModule:GetCollectionNumNow(suitId)' in preview
assert 'curActiveDecorationCount >= collectNum' in claim and 'parameter.Args.target_id' in claim
count_source=ROOT/'code/storehousemodule.lua'
count_code=count_source.read_text(encoding='utf-8')
start=count_code.index('function StoreHouseModule:GetCollectionNumNow(i_suit)')
end=count_code.index('\nfunction ',start+1)
count_function=count_code[start:end]
assert 'local db = self:GetSuitDB(i_suit)' in count_function
assert 'for k,v in pairs(db.ids) do' in count_function and 'num = num + 1' in count_function
assert 'DBRefer.UserBoxroomSuitDatabase:FindCell(ModuleRefer.PlayerModule.Uid, i_suit)' in count_code
count_evidence={'file':str(count_source),'function':'GetCollectionNumNow','database':'UserBoxroomSuitDatabase(uid,suit).ids',
                'body':count_function,'scope':'count database entries, no own permanence/expiry test in this method',
                'limit':'database registration/retention criteria and actual player records not inspected; temporary-item counting unresolved'}
pass_rows = [r for r in rows('activity_commercial_pass_level') if r['Id'].startswith('2026anniversary_official_pass_level_common_group_stage_')]
sums = {k: 0 for k in ['225190', '225191', '225195']}
for r in pass_rows:
    for z in json.loads(r['ItemRewardBase']):
        if str(z['i_id']) in sums:
            sums[str(z['i_id'])] += z['num']
assert sums == {'225190': 12, '225191': 12, '225195': 8}
sources = []
for f in sorted(ROOT.rglob('*.receipt.json')):
    r = json.loads(f.read_text(encoding='utf-8')); p = Path(r['output'])
    assert r['http'] == 200 and r['exit'] == 0 and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '1.27.200 / 5155 / config1793005693', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
(OUT / 'probe_evidence.json').write_text(json.dumps({'suit': s, 'components': decos, 'collection': collection['175200213'], 'rewards': rewards, 'reward_items': [{k: items[str(json.loads(r['RewardItem'])[0]['i_id'])][k] for k in ['InternalId', 'Id', 'Name_zh', 'Description_zh']} for r in rewards], 'getmore': getmore['27000983'], 'goto': goto['6302288'], 'free_coupon_counts': sums,'collection_count_source':count_evidence}, ensure_ascii=False, indent=2), encoding='utf-8')
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('ss_choice_boxes.py'))],check=True)
choice_proof=json.loads((OUT/'choice_boxes_evidence.json').read_text(encoding='utf-8'))
assert choice_proof['result']=='PASS'
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('ss_christmas_exchange.py'))],check=True)
christmas_proof=json.loads((OUT/'christmas_exchange_evidence.json').read_text(encoding='utf-8'))
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('ss_redpacket_native.py'))],check=True)
native_proof=json.loads((OUT/'source_trace_evidence.json').read_text(encoding='utf-8'))
native_manifest=json.loads((OUT/'source_trace_manifest.json').read_text(encoding='utf-8'))
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('ss_anniversary_pool_limits.py'))],check=True)
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': christmas_proof['result'], 'anniversary_checks':'PASS', 'source_files': len(sources), 'source_bytes': sum(r['bytes'] for r in sources), 'suit': '281000046 / collection175200213', 'components': 7, 'milestones': 7, 'free_pass_rows': len(pass_rows), 'coupon_counts': sums, 'choice_boxes': {'count':3,'choice_entries':36,'milestone_thresholds':[2,3,5]}, 'additional_cases':['周年收集返奖的三种景观自选箱.md / choice_boxes_evidence.json','圣诞三款永久城装兑换与红包分歧.md / christmas_exchange_evidence.json'], 'native_trace':{'result':native_proof['result'],'range_bytes':native_manifest['cached_range_bytes'],'selected_inner_bytes':native_manifest['selected_inner_bytes'],'manifest':'source_trace_manifest.json'}, 'limitations': ['getmore navigation is not drop proof', 'temporary costume collection counting unresolved', 'no server schedule/odds/price proof']+christmas_proof['limits']+native_proof['limits']}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
