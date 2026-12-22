import sys,pathlib,json,re,datetime as dt,hashlib,collections
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8');R=pathlib.Path(__file__).resolve().parent;TZ=dt.timezone(dt.timedelta(hours=8))
def read(n):return json.loads((R/n).read_text(encoding='utf-8-sig'))
def save(n,v):(R/n).write_text(json.dumps(v,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf8')
req=[]
for day in ['2026-10-29','2026-10-30','2026-10-31','2026-11-01','2026-11-02']:
 d=read('requests_'+day+'.json');assert d['returncode']==0 and not d['saturated'] and len(d['rows'])<1000
 assert dt.datetime.fromisoformat(d['to'])-dt.datetime.fromisoformat(d['from'])<=dt.timedelta(days=1)
 for x in d['rows']:
  h=re.search(r'ActivityMeta->(\w+):(.*)$',x['line']);req.append({'at_bjt':x['timestamp'],'request':h[1],'payload':json.loads(h[2]),'source':'requests_'+day+'.json'})
req.sort(key=lambda x:x['at_bjt']);save('request_timeline.json',req)
rewards=[]
for x in read('activity.json')['rows']:
 if x['activity_type']=='20':rewards.append({'at_bjt':x['created_at_str'],**json.loads(x['attribute1'])})
assert len(rewards)==8 and sum(x['finalScore'] for x in rewards)==730 and rewards[0]['taskCfgId']==9315001
msgs=read('latest_aics.json')['messages'];quotes=[{'at_bjt':dt.datetime.fromtimestamp(x['createdAt']/1000,TZ).isoformat(),'message_id':x['id'],'content':x.get('content'),'attachments':[f['name'] for f in x.get('files') or []]} for x in msgs if x['sender']=='PLAYER'];save('player_quotes_timeline.json',quotes)
assert len(msgs)==28 and len(read('attachment_manifest.json'))==3
images=[{'file':'3057.png','observed':'任务板原图：个人区两格各+60；公会区多张W toku(进行中)卡；头像和状态不能单靠画面绑定到具体UID。','use':'不能支持AI所说没有任何任务。'},{'file':'3058.png','observed':'个人区左侧建筑锤图标被选中；详情为Przyspiesz ulepszenia budynków o 250 min（建筑升级加速250分钟）、0/250、Przyjmij(接取)、Odśwież(刷新)；顶部Udziały 14/15。','use':'这是未接取个人格的进度，不是已接公会任务进度；并未显示该个人卡进行中。'},{'file':'3059.png','observed':'同一选择状态，黄色提示Możesz wykonywać tylko jedno zadanie naraz（你一次只能执行一个任务）；个人详情仍0/250和接取。','use':'互斥错误有真实画面佐证；不需要用AI描述代替。'}];save('screenshot_observations.json',{'method':'view_image逐张直接查看下载原图，无AI截图概述替代','images':images})
versions=read('client_version_summary.json');before=[x for x in versions if x['at_bjt']<'2026-10-31T17:16:22'];upgrade=next(x for x in versions if x['patchVer']==4710);assert before[-1]['patchVer']==4699 and upgrade['at_bjt']>'2026-10-31T17:32:39'
first=next(x for x in req if x['request']=='GuildRegattaTaskOpReq');release=next(x for x in req if x['at_bjt'].startswith('2026-10-31T17:31:37'));assert release['payload']=={'activityId':7701995844969693184,'type':2,'slot':7,'questId':1,'op':2}
summary={'request_count':len(req),'request_counts':dict(collections.Counter(x['request'] for x in req)),'earliest_task_request':first,'release_request':release,'rewards':rewards,'reward_count':8,'total_score':730,'last_login_before_screenshots':before[-1],'first_4710_login':upgrade,'first_success_before_upgrade':True,'watermarks':read('watermarks.json')['rows'],'screenshot_dims':'720×1600 (view_image)','historical_curTask_snapshot_obtained':False,'Ack_obtained':False};save('verified_summary.json',summary)
source_ref=read('source_manifest.json')[0]['ref']
conclusion={
'case':'AI-43902','user_id':'2863213','server_id':'2920','generated_at':dt.datetime.now(TZ).isoformat(),'phase':'diagnosed_read_only_recovery_confirmed',
'diagnosis':{'verdict':'NORMAL_MUTUAL_EXCLUSION_RECOVERY_CONFIRMED_NO_CONFIRMED_BUG','summary':'“同时只能一个任务”是个人与公会合计一个的正常规则。本案证据支持早期公会任务占用，玩家在放弃该任务后开始个人任务并连续成功领奖；没有已证程序BUG。截图中的个人250任务0/250处于接取前，不能当计数异常。','scope_of_verdict':'规则及已恢复有独立证据；历史公会curTask/cfgId/进度未取得，不绝对排除当时存在显示/引导体验问题。','confirmed_recovery':'10/31 17:31:37请求放弃公会slot7/quest1，17:31:41接个人slot0/quest5，17:32:39成功领取9315001建筑加速250分钟奖励；后续共8次领奖730分。','not_claimed':'不宣称由本次改代码修复、不把无Ack当成功、不把4710升级当恢复原因。'},
'confirmed_facts':[
{'fact':'最新AICS回拉28条，与旧原件同一完整会话，3附件均可读取并已下载、逐张查看。玩家最初明确说点个人任务接取弹“一次只能一个”。','evidence':['latest_aics.json','previous_aics.json','attachment_manifest.json','3057.png','3058.png','3059.png']},
{'fact':'3058个人建筑250分钟格显示0/250和接取按钮，并非进行中；3059真实互斥提示；顶部剩余额度14/15。公会区已有多张进行中卡，不能按AI文字断言未接任何任务。','evidence':['screenshot_observations.json','3057.png','3058.png','3059.png']},
{'fact':'最早10/31 05:21:43.518请求公会type2/slot7/quest1接取；之后不断尝试其他个人/公会格并刷新个人任务，至17:31前没有任务领奖或放弃请求。只凭首Req不判成功，结合14/15、后续针对同槽放弃与新任务成功链支持此前占用。','evidence':['request_timeline.json','verified_summary.json']},
{'fact':'17:31:37.398对公会slot7/quest1发GiveUp；17:31:41.881接个人slot0/quest5，17:32:02.484实际建筑加速，17:32:39.768独立任务type20确认9315001领奖60分。','evidence':['release_then_reward_context.json','activity.json']},
{'fact':'10/31 17:32~17:45成功领奖5次，11/1又3次，共8次730分；玩家10/31 17:48:21.151原话można już anulować poradziłem sobie=可以取消了，我自己解决了。','evidence':['activity.json','player_quotes_timeline.json']},
{'fact':'投诉截图前最近16:58登录上报patch4699/table113071；17:36:32才上报patch4710/table113137，首次3次个人成功领奖发生17:32~17:33，早于升级。不能将恢复归因于4710。','evidence':['client_version_summary.json','activity.json']},
{'fact':'固定master规则：个人/公会共用一个curTask；服务端curTask非空就拒接。客户端只有身份匹配格显示当前进度，选其他可接格显示0；自己的进行中/待领奖格会在所在区域排最前，公会别人的Taken不等于本人的curTask。','evidence':['source/ActivityMeta.GuildRegatta.cs:183','source/UIActvGuildRegattaBoard.cs:174','source/UIActvGuildRegattaBoard.cs:285','source/UIActvGuildRegattaBoard.cs:394']}
],
'normal_vs_bug':{'normal':['已有个人或公会任务时，接另一格提示一次只能一个。','未接取的个人格显示0/250，点击为接取；当前任务可能在公会区。','当前公会任务未释放前刷新其他个人格不解除占用。'],'bug_confirmed':[],'still_unverified':['历史实际curTask及公会slot7的cfgId/progress/completed，截图时两端任务身份完整数据。','是否存在玩家自己的公会任务入口不明显、对别人的进行中卡文案混淆等体验问题。','生产服务端SHA及4699/4710对应真实程序集，固定master不等于运行版本。']},
'plan':['本工单不再按持续无法参与的未修BUG跟进，记录为正常互斥规则且玩家自行解除，独立领奖证据已验证。','客服如需说明，只解释个人/公会合计一个任务，先查看当前进行中格；不要求此玩家再次消耗资源或重现。','若要进一步判历史UI缺陷，最小补证是截图同一时刻两端curTask(type/slot/questId/cfgId/progress/completed)及对应unionData.tasks[7]；没有这份数据不立孤儿占位/计数BUG根因。','不自动放弃玩家现有任务、不清槽、不重置/补偿、不承诺代码已修。'],
'next_step':'主对话在其余AICS清单中标“未证真BUG：已有公会任务互斥，已自行恢复且8次领奖可证”；保留历史UI体验待核范围，勿继续当未解决阻塞。',
'source_ref':source_ref,'production_ref':'未核；只读master快照不是生产部署证明','actual_changes':{'game_code':'none','config':'none','production':'none','jira':'none','external_messages':'none','evidence_only':str(R)},
'validation':{'status':'PASS','direct_image_review':3,'aics_messages':28,'requests':len(req),'reward_events':8,'reward_score':730,'source_integrity':'fixed ref snapshots SHA256 in source_manifest','queries':'all logs <=24h, limit1000 and not saturated; current user activity watermark11/2 09:56, server09:59','no_ack_success_inference':True},
'evidence_files':[{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(R.glob('*.json')) if p.name!='conclusion.json']}
save('conclusion.json',conclusion)
md='''# AI-43902：互斥规则正常，已自行解除并有领奖证据

本单没有已证程序BUG，不能继续算“仍无法参与”。玩家最初确实收到“一次只能一个任务”提示；调查支持其此前有公会任务占用，放弃后成功完成新任务。历史公会任务完整状态未取得，不绝对排除入口/显示体验问题。

三张原图已下载并逐张查看：`3058.png`选中的是个人“建筑加速250分钟”，显示**0/250和接取**；`3059.png`才弹互斥提示。它没有显示该个人任务进行中，不能用0/250指控计数异常。顶部14/15，公会区多张进行中卡；AI关于“没有任何任务”的说法不成立。

- 10/31 05:21:43最早请求接公会slot7/quest1。随后反复尝试其他个人/公会格并刷新，17:31前无任务领奖或放弃请求。
- 17:31:37对同一公会slot7/quest1发放弃；17:31:41接个人slot0/quest5，17:32:02使用建筑加速，**17:32:39成功领取9315001建筑加速250分钟任务奖励60分**。
- 当日17:32~17:45成功领奖5次，次日又3次，累计**8次、730分**。17:48玩家自己说“可以取消了，我自己解决了”。这有独立数据印证，并非只信客服AI或玩家自述。
- 截图前最近登录是patch4699；17:36才登录4710，前三次个人领奖已发生在17:32~17:33，不能归因于升级4710。

固定master `b5630381ff322b0de5f61095bae9b30e3ef39206`：个人/公会合计一个curTask，非空时拒绝新接取。任务板只给身份匹配的当前格显示真实进度，选另一可接格显示0；自己的进行中格排在本区域最前。源码可解释此现象，但不当作生产版本证明。

清单建议：标记**“正常互斥，已自行恢复；没有确认BUG”**。如要认定历史UI错配，仍需当时两端curTask完整字段及公会slot7对应板槽；当前没有。无需让玩家再消费、清槽或操作现有任务。

仅新增本目录证据、机器结论和报告；未改产品、配置、生产、Jira，未外发。日志全部≤24小时、limit1000且未饱和；3原图哈希及来源见attachment_manifest.json；完整结论见conclusion.json。
'''
(R/'findings.md').write_text(md,encoding='utf8')
assert read('conclusion.json')['normal_vs_bug']['bug_confirmed']==[]
print(json.dumps({'conclusion':str(R/'conclusion.json'),'report':str(R/'findings.md'),'request_count':len(req),'rewards':len(rewards),'score':730,'validation':'PASS'},ensure_ascii=False))
