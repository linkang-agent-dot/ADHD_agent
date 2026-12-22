"""Read saved production evidence; never query/write game services. Re-run after collect_evidence.py."""
import pathlib,json,datetime,collections,re,csv,hashlib,itertools,sys
sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).resolve().parent
def read(n):return json.loads((R/n).read_text(encoding='utf-8'))
def save(n,x):(R/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def dt(s):return datetime.datetime.fromisoformat(s[:23]).replace(tzinfo=datetime.timezone(datetime.timedelta(hours=8)))
def utc(s):return dt(s).astimezone(datetime.timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
def table(name):
    lines=(R/'source'/name).read_text(encoding='utf-8-sig').splitlines()
    h=next(i for i,l in enumerate(lines) if l.split('\t')[0]=='ID');keys=lines[h].split('\t')
    return [dict(zip(keys,l.split('\t'))) for l in lines[h+1:] if l and l.split('\t')[0].isdigit()]
assets=read('player_assets_48h.json')['rows'];act=read('player_marble_activity_48h.json')['rows']
conf=read('configuration_chain.json')
reward=table('ActvMarble__ActvMarbleReward.tsv');rw={int(x['ID']):x for x in reward}
slot={int(x['Index']):int(x['ItemNum']) for x in reward if x.get('Group')=='85011'}
logs=[]
for filename in ['loki_oct30_marble_login.jsonl','loki_oct31_marble_login.jsonl']:
    for i,l in enumerate((R/filename).read_text(encoding='utf-8').splitlines(),1):
        x=json.loads(l);x.update(source=filename,source_line=i,utc=datetime.datetime.fromisoformat(x['timestamp']).astimezone(datetime.timezone.utc).isoformat(),epoch=datetime.datetime.fromisoformat(x['timestamp']).timestamp())
        logs.append(x)
req=[];res=[]
for x in logs:
    m=re.search(r'ServerPlayer\[2077865\]\.ActivityMeta->(\w+Req):(\{.*\})',x['line'])
    if m:
        y=dict(x);y.update(request=m[1],payload=json.loads(m[2]));req.append(y)
    m=re.search(r'\b(AddRes|UseRes) (\d+) (\d+) (\d+) (\S+)',x['line'])
    if m:
        y=dict(x);y.update(operation=m[1],item=int(m[2]),quantity=int(m[3]),post_balance=int(m[4]),reason=m[5]);res.append(y)
save('loki_requests_normalized.json',req);save('loki_asset_operations_normalized.json',res)
for x in assets:
    x['utc']=utc(x['created_at']);x['epoch_verified']=abs(dt(x['created_at']).timestamp()-x['timestamps'])<0.001
save('assets_normalized.json',assets)
assert all(x['epoch_verified'] and x['time_zone_name']=='Asia/Shanghai' and x['server_id']=='2290' for x in assets)
asset_key=lambda x:(x['event_id'],x['reason_id'],x['asset_id'],x['change_type'],x['change_count'],x['balance'])
assert len({asset_key(x) for x in assets})==len(assets)
assert len({x['event_id'] for x in act})==len(act)
assert all(x['repeat_count']==1 for x in assets+act)
deductions=[x for x in assets if x['reason_id']=='actv_marble' and x['change_type']=='2']
credits=[x for x in assets if x['reason_id'] in ['actv_marble_slot_reward','actv_marble_ring_reward','actv_marble_cave_reward'] and x['change_type']=='1']
rounds=[];used=set()
for i,a in enumerate(act,1):
    p=json.loads(a['attribute1']);end=a['timestamps']
    ds=[x for x in deductions if x['timestamps']<end and x['event_id'] not in used]
    assert len(ds)==1,(i,'deduction pairing ambiguity',len(ds))
    d=ds[0];used.add(d['event_id'])
    ar=[x for x in credits if x['event_id']==a['event_id']]
    assert all(abs(x['timestamps']-end)<.002 for x in ar)
    sr=[x for x in req if x['request']=='StartMarbleGameReq' and abs(x['epoch']-d['timestamps'])<.01]
    er=[x for x in req if x['request']=='EndMarbleGameReq' and abs(x['epoch']-end)<.01]
    assert len(sr)==len(er)==1
    assert sr[0]['payload']['marbleNum']==p['consumeNum']==d['change_count']==len(p['slots'])
    assert er[0]['payload']['result']==p['slots'] and er[0]['payload']['collideNum']==p['collideNums']
    assert str(sr[0]['payload']['activityId'])==str(er[0]['payload']['activityId'])==a['activity_id']
    expect_slot=sum(slot[v] for v in p['slots'])
    expect_ring=sum(int(rw[v]['ItemNum']) for v in p['ringRewardID'])
    actual_slot=sum(x['change_count'] for x in ar if x['reason_id']=='actv_marble_slot_reward')
    actual_ring=sum(x['change_count'] for x in ar if x['reason_id']=='actv_marble_ring_reward')
    assert expect_slot==actual_slot and expect_ring==actual_ring
    assert len([x for x in ar if x['reason_id']=='actv_marble_slot_reward'])==1
    for x in [d]+ar:
        matches=[y for y in res if abs(y['epoch']-x['timestamps'])<.01 and y['item']==int(x['asset_id'].split('_')[1]) and y['quantity']==x['change_count'] and y['post_balance']==x['balance'] and y['reason']==x['reason_id'] and y['operation']==('UseRes' if x['change_type']=='2' else 'AddRes')]
        assert len(matches)==1,(i,x,matches)
    rounds.append(dict(sequence=i,sequence_is_analysis_key_not_round_id=True,start_utc=d['utc'],end_utc=utc(a['created_at']),seconds=round(end-d['timestamps'],3),consume_asset=d['asset_id'],consume_quantity=d['change_count'],consume_post_balance=d['balance'],consume_event_id=d['event_id'],activity_event_id=a['event_id'],activity_id=a['activity_id'],session_id=a['session_id'],activity_cfg_id=p['activityCfgID'],is_welfare=p['isWelfare'],launch_port=p['launchPort'],reported_slots=p['slots'],reported_collisions=p['collideNums'],ring_reward_ids=p['ringRewardID'],expected_slot_coins=expect_slot,actual_slot_coins=actual_slot,expected_ring_coins=expect_ring,actual_ring_coins=actual_ring,reward_event_ids=[x['event_id'] for x in ar],start_log_ref=sr[0]['source']+':'+str(sr[0]['source_line']),end_log_ref=er[0]['source']+':'+str(er[0]['source_line']),accounting_difference=expect_slot+expect_ring-actual_slot-actual_ring,physical_entitlement='UNKNOWN_NO_TRAJECTORY_OR_FALLBACK_FLAG'))
assert len(used)==len(deductions)==len(rounds)==10
save('round_reconciliation.json',rounds)
balance=[]
for aid in ['Item_1214','Item_1215','Item_1241']:
    rows=sorted([x for x in assets if x['asset_id']==aid],key=lambda x:(x['timestamps'],x['balance']))
    initial=rows[0]['balance']-(rows[0]['change_count'] if rows[0]['change_type']=='1' else -rows[0]['change_count'])
    running=initial;chain=[]
    for x in rows:
        running+=x['change_count']*(1 if x['change_type']=='1' else -1)
        assert running==x['balance'],(aid,x,running)
        chain.append({'utc':x['utc'],'event_id':x['event_id'],'delta':x['change_count']*(1 if x['change_type']=='1' else -1),'balance':running,'reason':x['reason_id']})
    balance.append({'asset':aid,'inferred_opening_balance':initial,'closing_observed_balance':running,'events':chain})
save('balance_reconciliation.json',balance)
cur=conf['ActvOnline__ActvOnline.tsv'][0];old=conf['historical_ActvOnline__ActvOnline.tsv'][0]
changes={k:{'historical':old.get(k),'current':cur.get(k)} for k in set(cur)|set(old) if cur.get(k)!=old.get(k)}
save('historical_ao_changes.json',changes)
stage=[x for x in assets if x['reason_id']=='actv_marble_task_reward']
no_recovery=[x for x in logs if 'settle unfinished marble game' in x['line']]
focus=[x for x in rounds if x['start_utc']<'2026-10-31T01:00:00.000Z']
summary={'utc_window':'[2026-10-30T00:00:00Z,2026-11-01T00:00:00Z)','server_id':2290,'uid':2077865,'activity_cfg_id':101042,'content_id':8511,'activity_type':86,'bi_activity_type':17,'activity_instance':'7701221264797728768','asset_rows':len(assets),'rounds':len(rounds),'consumed_1214':sum(x['consume_quantity'] for x in rounds),'slot_1215':sum(x['actual_slot_coins'] for x in rounds),'ring_1215':sum(x['actual_ring_coins'] for x in rounds),'focus_rounds':len(focus),'focus_consumed_1214':sum(x['consume_quantity'] for x in focus),'focus_slot_1215':sum(x['actual_slot_coins'] for x in focus),'focus_ring_1215':sum(x['actual_ring_coins'] for x in focus),'stage_rewards':stage,'server_recovery_log_count':len(no_recovery),'requests_by_name':dict(collections.Counter(x['request'] for x in req)),'all_round_accounting_differences_zero':True,'unpaired_deductions':0,'unmatched_slot_or_ring_credit_rows':len(credits)-sum(len(x['reward_event_ids']) for x in rounds),'duplicate_exact_asset_keys':0,'nonunique_asset_event_ids_due_to_distinct_slot_ring_rows':4,'end_to_reward_link':'exact shared event_id; deduction to End uses unique chronological candidate and request payload','all_asset_repeat_count_one':True,'all_balance_chains_pass':True,'epoch_timezone_verified':True,'physical_entitlement_sufficiency':'UNPROVEN','compensation_list':None,'compensation_unavailable_reason':'No proven missing server award; actual hypothetical no-stuck physics outcome not observable','historical_ao_changes':changes}
save('summary.json',summary)
control=read('asset_count_control_48h.json')['rows']
assert sum(int(x['row_count']) for x in control)==len(assets)
assert len(read('player_stage_item_1241_48h.json')['rows'])==1
verified_sources=0
manifests=read('source_manifest.json')['files']+read('extra_source_manifest.json')
for m in manifests:
    assert hashlib.sha256((R/m['snapshot']).read_bytes()).hexdigest()==m['sha256']
    verified_sources+=1
assert all(not read(n)['at_limit'] for n in ['loki_focus.metadata.json','loki_oct30_marble_login.metadata.json','loki_oct31_marble_login.metadata.json'])
verification={'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'result':'PASS','rounds_checked':10,'deduction_to_end_pairing':'unique chronological candidate with Start payload cross-check','end_to_reward_pairing':'exact event_id plus timestamp and AddRes','asset_count_control':33,'balances_checked':['Item_1214','Item_1215','Item_1241'],'source_sha256_files_verified':verified_sources,'filtered_loki_results_below_limit':True,'raw_unfiltered_day_logs_are_truncated_and_excluded':True,'physical_entitlement_proven':False,'product_changes':False}
save('verification.json',verification)
with (R/'round_reconciliation.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rounds[0].keys());w.writeheader();w.writerows(rounds)
print(json.dumps({k:v for k,v in summary.items() if k not in ['stage_rewards']},ensure_ascii=False,indent=2))
