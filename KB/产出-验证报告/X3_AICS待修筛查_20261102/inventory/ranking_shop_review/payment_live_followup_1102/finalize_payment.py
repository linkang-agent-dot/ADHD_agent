import pathlib,json,datetime as dt,hashlib,subprocess,csv,io
R=pathlib.Path(__file__).resolve().parent;TZ=dt.timezone(dt.timedelta(hours=8));REF='888ec34f0f6d8d0eb9a42e67705430c504319b25'
def read(n):return json.loads((R/n).read_text(encoding='utf-8-sig'))
def save(n,d):(R/n).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
periods=read('activity_periods.json')['rows'];gifts=read('bp_gift_events.json')['rows'];rewards=read('bp_reward_results.json')['rows'];orders=read('orders_raw.json')['rows']
assert len(periods)==20 and len(gifts)==8 and len(rewards)==8
old=('2026-10-24 08:00:00.000','2026-10-31 07:59:59.000');new=('2026-10-31 08:00:00.000','2026-11-07 07:59:59.000')
cases=[]
for uid,server,ai in [('2167197',2370,'AI-43895'),('2625964',2690,None)]:
 b=read(f'basic_{uid}.json')['data'];reg=dt.datetime.fromtimestamp(b['registerDate']/1000,dt.timezone.utc);origin=reg.replace(hour=0,minute=0,second=0,microsecond=0)+dt.timedelta(days=7)
 windows=sorted({(x['activity_start_time'],x['activity_end_time']) for x in periods if x['user_id']==uid});assert windows==[old,new]
 for start,end in windows:
  s=dt.datetime.fromisoformat(start).replace(tzinfo=TZ);e=dt.datetime.fromisoformat(end).replace(tzinfo=TZ);assert (s-origin).total_seconds()%(7*86400)==0 and e-s==dt.timedelta(days=7,seconds=-1)
 selected=[x for x in orders if x['user_id']==uid and x['iap_id'] in ['130190','130191']];platform=read(f'platform_orders_{uid}.json')['response'];assert platform['success'] and platform['total']<=100
 po={x['orderId']:x for x in platform['data']};mapped=[]
 for x in selected:
  assert x['pay_status']==1 and x['order_id'] in po
  p=po[x['order_id']];assert str(p['iapId'])==x['iap_id'] and p['payStatus']=='1'
  t=dt.datetime.fromisoformat(x['created_at_str'][:26]).replace(tzinfo=TZ);idx=next(i for i,(s,e) in enumerate(windows) if dt.datetime.fromisoformat(s).replace(tzinfo=TZ)<=t<=dt.datetime.fromisoformat(e).replace(tzinfo=TZ));s,e=windows[idx]
  mapped.append({'time_bjt':x['created_at_str'],'pack':x['iap_id'],'pay_price_usd_nominal':x['pay_price'],'currency':x['currency_type'],'actual_charge':x['actual_charge'],'pay_status':x['pay_status'],'platform_status':p['status'],'platform_refundStat':p['refundStat'],'platform_voidedTime':p['voidedTime'],'order_id_sha256':hashlib.sha256(x['order_id'].encode()).hexdigest(),'period_start_bjt':s,'period_end_bjt':e,'hours_until_end':round((dt.datetime.fromisoformat(e).replace(tzinfo=TZ)-t).total_seconds()/3600,3),'BI_and_platform_order_match':True})
 assert len(mapped)==(1 if uid=='2167197' else 4)
 gs=[dict(x,payload=json.loads(x['event_paramter'])) for x in gifts if x['user_id']==uid];assert len({x['payload']['giftId'] for x in gs})==4
 cases.append({'AI':ai,'uid':uid,'server':server,'classification':'不同合法期次重锁，非同一期付费权益丢失','register_at_utc':reg.isoformat(),'weekly_origin_utc':origin.isoformat(),'actual_periods_bjt':windows,'orders':mapped,'gift_creation_instances':gs,'reward_results':[x for x in rewards if x['user_id']==uid],'receipt_boundary':'user_activity_result证实该期有领奖，但购买即时自动发奖不一定走该表；不把所列普通领奖认定为完整付费发货清单。'})
source_paths=[
 'server/GameServer.Hotfix/PlayerMeta/TimeCycleMeta.cs',
 'server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.cs',
 'server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.BattlePassScore.cs',
 'client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityBattlePassScoreCondition.cs',
 'client/Assets/Scripts/CSSharedHotfix/Common/Server~/Module/Ark/ArkModule.Players.cs',
 'client/Assets/Scripts/CSSharedHotfix/Game/Server~/BI/BIUserActivity.cs',
 'client/Assets/Scripts/CSSharedHotfix/Game/Server~/BI/BIUserEvent.cs',
 'client/Assets/Scripts/CSShared/Common/Server~/BI/BIUserCommonActivityResult.cs']
S=R/'source';S.mkdir(exist_ok=True);manifest=[]
for p in source_paths:
 raw=subprocess.check_output(['git','show',REF+':'+p],cwd=r'C:\x3-project');out=S/pathlib.Path(p).name;out.write_bytes(raw);manifest.append({'ref':REF,'path':p,'snapshot':str(out.relative_to(R)),'sha256':hashlib.sha256(raw).hexdigest()})
save('source_manifest.json',manifest)
gm=[]
for op in [6994,6995]:
 proc=read(f'gm_existing_{op}_getProcess.json');detail=read(f'gm_existing_{op}_detail.json');contents=detail['response']['data']['contents'];assert all(c['returnInfo'] is None and c['executeTime']==0 for c in contents)
 gm.append({'operation':op,'queried_at':proc['queried_at'],'statuses':[x['status'] for x in proc['response']['data']],'returnInfo':None,'executeTime':0,'meaning':'原流程仍待审、未执行；本轮只GET原getProcess/detail各一次，不再轮询'})
save('existing_regatta_read_status.json',gm)
all_context=read('regatta_full_context_review.json');assert len(all_context['ticket_metadata'])==2 and all(not x['task_or_query_matches'] for x in all_context['message_sources'])
conclusion={'goal':'确认海誓付费重锁两例是否同一期权益丢失，取得订单/实例周期/礼包创建与领奖实证；不扩样本。','verified_at':dt.datetime.now(TZ).isoformat(),'classification':'NORMAL_NEW_WEEKLY_PERIOD_RELOCK','confirmed_functional_bug':False,'direct_answer':'两例均为不同合法7日期次重新锁付费轨，非已证同一期purchased丢失。实际start/end、两组gift实例、注册UTC锚点和五笔平台/BI订单交叉吻合。无需据此修复MR或补偿。','cases':cases,'time_basis':'仓库created_at_str及activity_start_time/end_time均以Asia/Shanghai展示；basic registerDate为epoch毫秒，先转UTC日00:00后+7d并7d循环，两位分别注册于UTC7/4与8/8、均周六，吻合真实10/24与10/31周六UTC00:00窗口。','late_entry_experience_risk':'两人首次本轮记录的入口/创建发生于10/29，但对应实例早在10/24开始，首个可见窗口已进入尾段；2167197付款时仅余约6.482小时。此为剩余有效期/每期重新付费预期的体验风险，未证明同一期状态损坏；不擅定BUG、退款或补数。','receipt_limits':'8条user_activity_result包含旧新期真实领奖内容；不能当完整现金购买即时发货明细。平台目标5单payStatus均1、refundStat/voidedTime均null，仅表示本次读取未标退款，不声称全外部渠道绝无退款。','regatta_side_findings':{'complete_AICS_context':'两案含SYSTEM/AI及工单customParams/clientAppCollectedLogs已核，无任务状态/查询工具入口；customParams只有ru/playerId，collectedLogs均null。','counter_freshmaster':'既有两探针manifest合并25路径，4cdb→888ec34 diff空；无新修复/条件差异。','old_read_operations':gm,'actual_cur_state_still_missing':True},'mutations':'仅新增本payment_live_followup_1102目录取证脚本/SQL/JSON/源码快照/报告；未改游戏、配置、生产业务、Jira或外发消息，未提交或审批GM。','next':'两例付费状态从确认待修移除；若产品希望晚接入首期也保证7天权益，另立明确规则/体验需求。玫瑰钻石继续等官方服务器查询入口按已有两案查询包取curTask，不把其未定因改成非BUG。'}
save('conclusion.json',conclusion)
(R/'结论.md').write_text('''# 海誓付费档重锁：两例已核实跨期

两例均为不同合法7日期次重锁，非同一期付费权益丢失；不据此制作修复MR或补偿。

| 玩家 | 已成功购买 | 对应真实活动期（BJT） | 结果 |
|---|---|---|---|
|2167197 / 2370（AI-43895）|10/31 01:31 至尊19.99 USD|10/24 08:00—10/31 07:59:59|15:17投诉发生于新期，旧购买距结束约6.482小时|
|2625964 / 2690|10/30 20:25/20:28 高级/至尊；10/31 16:55各再购一次|前组旧期；后组10/31 08:00—11/7 07:59:59|各期各买一次，TOKEN实扣999/1999，不称同一期重复扣款|

真实周期来自BI的activity_start_time/end_time，不是把activity_start事件时刻当起点。注册时间的UTC日锚点+7天、每7天循环与两期完全一致；8条创建事件显示每人两轨在新期生成不同giftId。五笔相关订单同时获BI与iGame只读订单接口逐orderId交叉核对，payStatus均1，当前未标void/refund。另取得8条带期次的真实领奖，未将普通领奖误称完整现金即时发货。

两人10/29才首次出现本轮入口/创建记录，对应期却已从10/24开始。这会造成晚看到、付款不久就换期的体验风险，需明确剩余有效期与每期付费预期；不自行判成状态BUG或承诺退款。

远航旁证：两案完整客服SYSTEM/AI/表单/元数据无curTask或工具入口；原6994/6995本轮各GET流程/详情一次，仍待审、returnInfo为空、executeTime0。两案既有计数manifest25路径在4cdb→888ec34无变化。玫瑰/钻石仍未取真实任务，不由本报告判非BUG。

原件与逐单/逐期对照见conclusion.json，源代码哈希见source_manifest.json；原有报告未覆盖。
''',encoding='utf-8')
evidence=[p for p in R.glob('*.json') if p.name!='evidence_manifest.json']
save('evidence_manifest.json',[{'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in evidence])
assert all(hashlib.sha256((R/x['snapshot']).read_bytes()).hexdigest()==x['sha256'] for x in manifest)
print('VERIFIED',len(cases),'cases;',sum(len(x['orders']) for x in cases),'matched paid orders;',len(gifts),'gift instances;',len(periods),'activity rows;',len(rewards),'reward rows;',len(manifest),'source hashes')
