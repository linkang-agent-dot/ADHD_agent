import sys
sys.dont_write_bytecode=True
import pathlib,json,datetime as dt,hashlib
R=pathlib.Path(__file__).parent;I=R.parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,d):(R/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
allr=read(I/'candidates.json')['candidates'];byid={r['ticketId']:r for r in allr};ids=['6ae59534f46a02661098bd5d','6ae5ada2f46a02661098e930'];cfg=read(R/'payment_rules_config.json')
anchors={}
for f,needles in {'ActivityBattlePassScoreCondition.cs':['public override void OnAddActivity','public override void OnRemoveActivity'],'ActivityMeta.BattlePassScore.cs':['public List<EndowItemData> ReceiveActivityBattlePassScoreReward','private void RecycleScoreBattlePassReward'],'TimeCycleMeta.cs':['private void InitPlayerCreateTimes'],'ActivityMeta.cs':['private void OnTimeCycleStart','private List<long> AddNewActivityIds(Dictionary','Data.activityDict[activityId] = new ActivityItem()'],'TimeCycleConst.cs':['TRIGGER_TIME_TYPE_REGISTER = 3','CYCLE_TYPE_INTERVAL = 1']}.items():
 lines=(R/'payment_source'/f).read_text(encoding='utf-8-sig').splitlines();anchors[f]=[{'symbol':n,'line':next(i for i,l in enumerate(lines,1) if n in l)} for n in needles]
save('payment_source_anchors.json',anchors)
cases=[{'ticketId':byid[t]['ticketId'],'AI':byid[t]['ai_keys'],'uid':byid[t]['user_id'],'server':byid[t]['server_id'],'raw_messages_file':str(I/byid[t]['raw_messages_file']),'original_player_messages':byid[t]['player_messages'],'attachments_original':byid[t]['attachments'],'latest_substantive_statement':'11/1 16:41仍说付费已用道具、次日重锁，未自解' if t==ids[0] else '10/31明确说至尊/高级各999+1999前后买两次，未自解','order_or_payment_success_verified':False,'refund_verified':False,'same_cycle_verified':False} for t in ids]
result={'phase':'bounded_rules_review_complete_player_period_unknown','classification':'PAYMENT_ENTITLEMENT_REPORT_NEEDS_VERIFICATION','needs_direct_followup':True,'confirmed_bug':False,'conclusion':'两玩家的海誓付费权益重锁反馈值得优先查，但不能仅按次日就说BUG或正常。现规则是注册锚定7日循环，不是单日重买；合法换期可重新锁付费轨。同一期内单纯跨日不应清购买位。','player_cases':cases,'rule_findings':{'activity':'AO102290/Content2290/ActvType22 积分BP','task_progress':'ScoreMode1，配置备注7级每日登录1级；每日推进等级不等于每日清购买。','packages':'130190高级9.99、130191至尊19.99（配置价，非玩家真实订单币种/实付额核验）。玩家999+1999仅保留原话。','schedule':'TimeController1104，Attribution1，TriggerType3=注册时间；以注册UTC当日00:00+7d为最初锚点，持续6d23h59m59s，ReOpenTime7d循环。不是UTC固定周几，也不是固定开服日100。','period_identity':'OnTimeCycleStart将addActivityIds[cfgId]=cfgId；新一期可以复用activityId102290，但startTime/endTime变化、Data.activityDict[activityId]换新ActivityItem。不能只凭同activityId就断言同一期。','paid_state':'购买成功回调ReceiveActivityBattlePassScoreReward在该期battlePassScoreData.purchased上OR档位；没有在已核BP条件/奖励文件中发现单纯每日清付费位。','new_cycle':'OnAddActivity按新的activityItem.startTime/actvEndShowTime新建两轨gift，并写giftId2RewardType；新期购买位初始免费1，因此跨期重新买有正常机制。','refund':'RecycleScoreBattlePassReward会只清对应退掉档位的purchased位与已领位；这是代码路径，不是两玩家发生退款的证据。','history':'AO102290在master历史a101b4ff46a(2026-10-27 12:22)由停用改为TimeController1104每周心意通行证；当前配置不能当当时生产实际状态。'},'source':{'fixed_ref':cfg['fixed_ref'],'config_chain':'payment_rules_config.json','anchors':'payment_source_anchors.json','not_production_snapshot':True},'not_verified':['两笔/多笔成功订单、pack/giftID、是否重复扣款及各自关联周期。','购买前后activity.startTime/endTime与purchased位，是否恰逢正常7日切期或异常重建。','是否存在退款/回收日志。','玩家当时生产/DLC配置版本。','跨全历史Jira检索未执行；现407张索引未精确匹配，此不能称无旧案。'],'minimal_next_read':['先比两玩家购买时与重锁时AO102290的startTime/endTime/活动开启流水，或注册UTC日期推算1104窗口。只比activityId不够。','取130190/130191的成功订单与giftID/绑定期、购买回调和退款记录：同一期成功购买却purchased位丢失且无退款才进入权益异常修复；不同正常周期则解释每期付费。','未核订单前不认定重复扣款，不自动补发/退款，也不让玩家再买试错。'],'actual_changes':{'product_code':False,'config':False,'production':False,'jira':False,'outbound':0,'new_gm':0,'new_business_state_queries':0,'local_files_only':str(R)},'evidence_files':[{'file':f,'sha256':hashlib.sha256((R/f).read_bytes()).hexdigest()} for f in ['payment_rules_config.json','payment_source_anchors.json','additional_high_signal.json']]}
save('payment_conclusion.json',result)
(R/'payment_findings.md').write_text('''# 海誓航程付费重锁两例

两名玩家末条均没有自解：AI-43895（2167197/2370）11月1日仍说买后已用道具，次日付费轨重锁；另一玩家2625964/2690称999+1999前后买了两次。它们是优先待核的付费权益反馈，尚无成功订单/重复扣款证据。

固定master规则：AO102290→积分BP2290，礼包130190/130191为高级9.99/至尊19.99；TimeController1104按注册UTC当日+7日锚点、每7日循环、单期6日23:59:59。每日登录推进等级，**不是每日清购买**。

购买成功回调会OR该期purchased位，已核BP条件/奖励源码未见单纯每日清位。正常换期则替换为新ActivityItem，重新建两档gift，购买位回免费1；这里**activityId102290可能复用，须比startTime/endTime才能判同一期**。退款回收也可只清退掉的档位，但两玩家是否退款未知。

所以当前不能判BUG，也不能拿“活动循环”直接判正常。最小补证是购买时与重锁时的周期startTime/endTime、两礼包成功订单/gift关联期及退款记录。若同一期购买位丢失且无退款才查权益异常；正常跨期则说明每期购买。不要让玩家再买试错，不自动补偿或退款。

源码/配置快照与锚点见payment_rules_config.json、payment_source_anchors.json；原话已附payment_conclusion.json。没有额外拉生产订单、提交GM、改Jira或发消息。现407索引未精确匹配并不代表全历史无旧案。
''',encoding='utf-8')
print('PAYMENT_ENTITLEMENT_REPORT_NEEDS_VERIFICATION; weekly notdaily; compare startTime not just ID')
