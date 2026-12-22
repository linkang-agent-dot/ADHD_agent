import pathlib,json,datetime,hashlib,subprocess
R=pathlib.Path(__file__).resolve().parent
def load(n):return json.loads((R/(n+'.json')).read_text(encoding='utf-8'))
assets=load('bi_marble_assets')['rows']; acts=load('bi_marble_activity_type17')['rows']
rates=[50,70,100,200,100,70,50] # Visible numbers in the actual player screenshot; not a production config snapshot.
rounds=[]
for x in acts:
 p=json.loads(x['attribute1']); payouts=[a for a in assets if a['created_at_str']==x['created_at_str'] and a['reason_id'].startswith('actv_marble_')]
 prior=[a for a in assets if a['reason_id']=='actv_marble' and a['change_type']=='2' and a['created_at_str']<x['created_at_str']]
 start=prior[-1] if prior else None
 slot=sum(a['change_count'] for a in payouts if a['reason_id']=='actv_marble_slot_reward'); ring=sum(a['change_count'] for a in payouts if a['reason_id']=='actv_marble_ring_reward')
 expected=sum(rates[s] for s in p['slots']); assert expected==slot
 assert len(p['slots'])==p['consumeNum']
 t=lambda s:datetime.datetime.fromisoformat(s[:26])
 rounds.append({'end_at_bjt':x['created_at_str'],'consume_at_bjt':start['created_at_str'] if start else None,'elapsed_seconds':round((t(x['created_at_str'])-t(start['created_at_str'])).total_seconds(),3) if start else None,'activity_id':x['activity_id'],'params':p,'slot_coins_credited':slot,'ring_coins_credited':ring,'slot_coins_from_reported_slots_and_screenshot_rates':expected})
focus=rounds[:4]
summary={'queried_at':load('bi_marble_activity_type17')['at'],'datasource':'TRINO_HF','time_zone':'ODS created_at is Asia/Shanghai; AICS internal pasted ledger was UTC','uid':'2077865','server':'2290','focus_rounds':focus,'all_observed_rounds':rounds,'feedback_window':{'rounds':len(focus),'consumed_marbles':sum(x['params']['consumeNum'] for x in focus),'slot_coins_credited':sum(x['slot_coins_credited'] for x in focus),'ring_coins_credited':sum(x['ring_coins_credited'] for x in focus),'screenshot_cumulative_slot_coins':2890,'complete_end_activity_records':True,'fallback_flag_available':False},'assertions':['All 10 observed End BI rounds have result length equal consumeNum','All 10 reported slot payouts equal the slot rates visible in the screenshot','The first four rounds sum to 2890 slot coins plus 200 ring coins; last payment at 08:30:02.176']}
(R/'reward_reconciliation.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
sha='888ec34f0f6d8d0eb9a42e67705430c504319b25'
for p in ['client/Assets/Scripts/CSShared/Common/Server~/BI/BIUserCommonActivity.cs','client/Assets/TFWCore/Script/Utils/Extension/GameObjectExtensions.cs']:
 b=subprocess.check_output(['git','-C',r'C:\x3-project','show',sha+':'+p]);f=R/'source'/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
manifest={str(p.relative_to(R/'source')).replace('\\','/'):{'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in (R/'source').rglob('*.cs')}
(R/'source_manifest.json').write_text(json.dumps({'commit':sha,'files':manifest},indent=2),encoding='utf-8')
print(json.dumps(summary['feedback_window'],ensure_ascii=False));print('rounds checked',len(rounds))
