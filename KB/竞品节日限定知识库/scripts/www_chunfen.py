"""Join equinox paid progress to a production-utility building skin; keep units unresolved."""
import csv
import json
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/Wild_Water_World/probe_20261116')
OUT=Path(__file__).resolve().parent.parent/'WildWaterWorld'
def rows(name):
    with (BASE/'tables'/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def code(name):return (BASE/'code'/name).read_text(encoding='utf-8')
items={r['id']:r for r in rows('ItemCfg')}
rewards=rows('ChunfenFinishTaskRewardCfg')
assert len(rewards)==14 and {r['season'] for r in rewards}=={'1','3'}
for season in ['1','3']:
    selected=[r for r in rewards if r['season']==season]
    assert [r['day'] for r in selected]==list(map(str,range(1,8)))
    assert [r['recharge'] for r in selected]==['98','298','648','1998','3998','6998','9998']
    target=selected[2]
    assert ['海水厂皮肤1',1] in json.loads(target['rechargeReward'])
    assert all(not any(i=='海水厂皮肤1' for i,n in json.loads(r['taskReward'])) for r in selected)
item=items['海水厂皮肤1']; entity=next(r for r in rows('BuildingSkinCfg') if r['item']=='海水厂皮肤1')
assert item['show_name']=='海水提取厂·超级净水器' and item['type']=='建筑皮肤'
assert '工厂自动生产不再消耗淡水' in item['desc']
assert entity['id']=='11' and entity['name']=='超级净水器'
assert json.loads(entity['effects'])==['工厂自动生产不再消耗淡水']
assert '春分活动' in items['活动26春分_银叶']['desc'] and '春分活动' in items['活动26春分_风筝线']['desc']
util=code('ChunfenUtil.ts');panel=code('ChunfenTaskPanel.ts');cell=code('ChunfenFinishTaskItem.ts');model=code('ChunfenModel.ts')
time_reader=code('GameUtils.ts')
assert 'static getOpenDays(e){const t=p.timer.startOfDay(1e3*e),i=p.timer.getServerTimeMS()-t;return Math.floor(i/864e5)+1}' in time_reader
assert 't=r.model.chunfen.taskSeason' in util and 'i=Math.max(i,n.season)' in util
assert 'return s.get(i)' in util and 'e.set(n.day,n)' in util
assert 'a.model.chunfen.paidMoney>=s.recharge?a.model.chunfen.dayPaidIsGot(this._now_day)?1:0:2' in panel
assert 'this._isAllTaskFinish()?a.model.chunfen.dayAllTaskIsGot' in panel
assert 'this._itemCfg.day>n.getOpenDays(h.model.activity.chunfen.startTime)' in cell
assert 'this._itemCfg.taskReward:this._itemCfg.rechargeReward' in cell
assert 'EquinoxGotTaskPaidRequest",{day:this._itemCfg.day}' in cell
assert 'EquinoxGotTaskFinishRequest",{day:this._itemCfg.day}' in cell
assert 'this.paidMoney=t.paidMoney' in model and 'dayPaidIsGot(t)' in model and '.gotPaid' in model
assert 'n.showPopReward(t.reward)' in cell
assert len(rows('ChunfenFestivalShopCfg'))==42 and set(rows('ChunfenFestivalShopCfg')[0])=={'id','sortId'}
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS','version':'1.3.4 / 456',
       'reward_rows':rewards,'target_item':item,'target_entity':entity,
       'season_selector':'highest configured season <= server taskSeason (rows ordered 1 then3); not simultaneous reward tracks',
       'client_claim':{'paid_gate':'model.chunfen.paidMoney >= row.recharge; gotPaid separate from gotFinish',
                       'day_gate':'getOpenDays(activity.chunfen.startTime) >= row.day; floor((serverTimeMS-startOfDay(startTime*1000))/86400000)+1',
                       'request':'EquinoxGotTaskPaidRequest day','actual_reward':'server response reward'},
       'client_files':[str(BASE/'code'/n) for n in ['ChunfenUtil.ts','ChunfenTaskPanel.ts','ChunfenFinishTaskItem.ts','ChunfenModel.ts','GameUtils.ts']],
       'limits':['648 is recharge/paidMoney threshold, not independently established currency, price or SDK quote',
          'one model paidMoney field; server accumulation/reset definition not obtained, do not require each day separately spending the threshold',
          'third activity day gate is not a calendar date or full event length',
          'skin permanence/expiry and actual production effect not runtime verified; isShow no retained',
          'paid lane is separate from all-task lane in client; server still validates and supplies reward',
          'shop table only id/sortId, no inferred silver-leaf skin exchange or kite-height skin source']}
(OUT/'chunfen_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'result':'PASS','season_variants':2,'target_day':3,'paid_money_threshold':648,'skin_entity':11,'currency_verified':False},ensure_ascii=False))
