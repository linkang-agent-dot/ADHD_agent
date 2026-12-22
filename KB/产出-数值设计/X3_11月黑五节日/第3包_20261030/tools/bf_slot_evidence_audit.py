"""Read-only sanitized protocol and local Mongo evidence for the slot QA case."""
import datetime
import json
from pathlib import Path
import re
from pymongo import MongoClient

AID = 7702295041772879872
out = Path(r'D:\X3RuntimeEvidence\bf_business_20261030')
source = Path(r'D:\X3RuntimeEvidence\bf_full_restart_20261030T031000Z\final_ready_v2\bootstrap-game-3080-20261030T031545014860Z.log')
events = []
for line in source.open(encoding='utf-8', errors='replace'):
    if line[:19] < '2026-10-30 11:52:00':
        continue
    match = re.search(r'->(\w+):(\{.*\})', line)
    if not match:
        continue
    kind = match[1]
    if kind not in {'LoginReq', 'LoginAck', 'SlotMachineSpinReq', 'SlotMachineSpinAck',
                    'SlotMachineClaimDailyReq', 'SlotMachineClaimDailyAck',
                    'ReceiveActivityRewardReq', 'ReceiveActivityRewardAck'}:
        continue
    data = json.loads(match[2])
    if kind == 'LoginReq':
        if data.get('playerID') != 30978:
            continue
        data = {k:data[k] for k in ('playerID', 'serverID') if k in data}
    elif kind == 'LoginAck':
        data = {k:data[k] for k in ('errCode', 'isNewPlayer') if k in data}
    elif data.get('activityId') != AID:
        continue
    events.append({'time':line[:23], 'type':kind, 'data':data})
daily = [e['data'] for e in events if e['type']=='SlotMachineClaimDailyAck']
stages = [e['data'] for e in events if e['type']=='ReceiveActivityRewardAck']
assert {d['taskId'] for d in daily if d['errCode']==0 and not d['alreadyClaimed']} == set(range(211597265,211597271))
assert all(sum(x['num'] for x in d['rewards'] if x['itemID']==19001)==1 for d in daily if d['errCode']==0 and not d['alreadyClaimed'])
assert any(d['alreadyClaimed'] and not d['rewards'] for d in daily)
assert any(d['dailyDate']==20261029 and d['errCode']==10 and not d['rewards'] for d in daily)
assert {d['subId'] for d in stages if d['errCode']==0}==set(range(90379101,90379110))
assert any(d['subId']==90379101 and d['errCode']==1017003 for d in stages)
summary = {'status':'SLOT_REAL_PROTOCOL_PASS', 'sid':3080,'uid':30978,'aid':AID,
           'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
           'source':str(source), 'daily_successes':6,'stage_successes':9,
           'daily_replay_no_reward':True,'prior_day_rejected':True,'stage_replay_rejected':True,
           'events':events,'note':'Login credentials and session tokens omitted; QA configuration only.'}
(out/'slot_protocol_audit.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
p=Path(r'C:\x3-project\server\Resource\config\env')
base=json.loads((p/'env.json').read_text(encoding='utf-8-sig'))
local=json.loads((p/'env.local.json').read_text(encoding='utf-8-sig'))
uri=local['Common']['dbUrls']
uri=uri if uri.startswith('mongodb://') else 'mongodb://'+uri
client=MongoClient(uri,serverSelectionTimeoutMS=5000)
db=client[base['Common']['gameDB']+'_3080']
projection={f'activity.activityDict.{AID}':1}
row=db.ServerPlayer.find_one({'_id':30978},projection)
a=row['activity']['activityDict'][str(AID)]
d=a.get('slotMachineData',{})
passed=d.get('totalSpinCount')==47 and d.get('totalCost')==442 and len(d.get('claimedDailyTasks',[]))==6 and all(a.get('finishSubItems',{}).get(str(i),{}).get('received') is True for i in range(90379101,90379110))
mongo={'status':'MONGO_DURABLE_SLOT_PASS' if passed else 'PENDING_PERIODIC_SAVE',
       'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(), 'sid':3080,'uid':30978,'aid':AID,'activity':a,'read_only':True}
(out/'slot_mongo_persistence.json').write_text(json.dumps(mongo,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
print(json.dumps({'protocol':summary['status'],'events':len(events),'mongo':mongo['status'],
                  'spins':d.get('totalSpinCount'),'cost':d.get('totalCost'),'claimed':d.get('claimedDailyTasks')},ensure_ascii=False))
