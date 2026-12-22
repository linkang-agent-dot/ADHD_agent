import sys,pathlib,json,re,datetime as dt,hashlib,subprocess,collections
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).resolve().parent;P=R.parent;TZ=dt.timezone(dt.timedelta(hours=8))
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,v):(R/n).write_text(json.dumps(v,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf8')
files=[R/('requests_'+d+'.json') for d in ['2026-10-29','2026-10-30','2026-10-31','2026-11-02']]+[P/'app_2086290_2026-11-01.json']
timeline=[]
for f in files:
 d=load(f);assert not d['saturated'] and len(d['rows'])<1000 and d['returncode']==0
 assert dt.datetime.fromisoformat(d['to'])-dt.datetime.fromisoformat(d['from'])<=dt.timedelta(days=1)
 for x in d['rows']:
  hit=re.search(r'ActivityMeta->(\w+):(.*)$',x['line'])
  assert hit
  timeline.append({'at_bjt':x['timestamp'],'request':hit[1],'payload':json.loads(hit[2]),'source':str(f)})
timeline.sort(key=lambda x:x['at_bjt']);save('request_timeline.json',timeline)
count=collections.Counter(x['request'] for x in timeline)
assert len(timeline)==71 and count['GuildRegattaTaskRewardReq']==0 and not any(x['payload'].get('op') in [1,2] for x in timeline)
assert count['GuildRegattaBuyChanceReq']==3
versions=load(R/'client_version_summary.json');changes=[]
for x in versions:
 key=(x['patchVer'],x['tableDataVer'],x['msgVer'])
 if not changes or key!=(changes[-1]['patchVer'],changes[-1]['tableDataVer'],changes[-1]['msgVer']):changes.append(x)
msgs=load(R/'latest_aics_messages.json')['messages'];quotes=[{'at_bjt':dt.datetime.fromtimestamp(x['createdAt']/1000,TZ).isoformat(),'sender':x['sender'],'content':x.get('content'),'files':x.get('files')} for x in msgs if x['sender']=='PLAYER'];save('latest_player_quotes.json',{'queried_at':load(R/'latest_aics_messages.json')['queried_at'],'message_count':len(msgs),'player_messages':quotes,'player_attachments':sum(len(x.get('files') or []) for x in msgs if x['sender']=='PLAYER')})
manifest=load(P/'source_digests.json')
for x in manifest:assert hashlib.sha256((P/'source'/x['path']).read_bytes()).hexdigest()==x['sha256']
ref=load(P/'master.json')['sha'];path='gdconfig/tsv/ActvGuildRegatta__ActvGuildRegattaTask.tsv';txt=subprocess.check_output(['git','-C',r'C:\x3-project','show',ref+':'+path]).decode('utf8');cfg=[{'line':i+1,'cells':l.split('\t')} for i,l in enumerate(txt.splitlines()) if l.split('\t')[0]=='9315001'];save('candidate_task_config.json',{'ref':ref,'path':path,'rows':cfg,'not_player_state':True})
activity=load(R/'latest_activity.json');assert not any(x['activity_type']=='20' for x in activity['rows'])
limits={'basic':{'path':'/game_info/2086290/basic?serverId=2280','http':200,'success':True,'contains_curTask':False,'field1':None},'custom':{'path':'/game_info/2086290/custom?serverId=2280','http':200,'success':True,'data':[]},'categories':{'path':'/game_info/categories','http':404,'source':'parse_version_categories.py执行返回HTTPError；接口来自已安装igame-routes.json，并非猜测。'},'result':'现成只读basic/custom未给任务字段；类别入口404，停止继续猜接口，不运行生产GM/临时命令。'};save('runtime_state_read_limits.json',limits)
summary={'requests_total':len(timeline),'request_counts':dict(count),'first_join':next(x for x in timeline if x['request']=='GuildRegattaJoinReq'),'first_task_request':next(x for x in timeline if x['request']=='GuildRegattaTaskOpReq'),'last_request':timeline[-1],'reward_requests':0,'giveup_or_refresh_requests':0,'speedup_candidate':{'at_bjt':['2026-10-30T16:50:46.468+08:00','2026-10-30T16:50:52.747+08:00'],'buildingID':1406001,'speedUpType':2,'items':{'11012':5,'11002':59},'minutes_each':5,'nominal_total_minutes':320,'candidate_task':'9315001 building speedup250','actual_task_cfgId':'未核','completed':'未核，320>250不等于该玩家curTask.completed已证'},'client_version_changes':changes,'latest_task20_rows':0,'watermarks':load(R/'latest_watermarks.json')['rows'],'aics_messages':len(msgs),'new_player_task_details':False,'state_read_limits':limits};save('verified_summary.json',summary)
ui={
'personal_and_union_layout':'同一任务板Refresh同时FillTiles个人和公会两组；不存在此文件内“切个人/公会页自动改变任务身份”的逻辑。点击格子只改mSelType/mSelSlot。',
'normal_completed_task_hidden_by_selection':{'condition':'若curTask有效指向个人slot0/quest1且completed=true，对应personalTasks[0].questId也为1，则该格Done；选中公会slot10仍按另一格Available显示0/目标与接取按钮。','observable':'选回个人slot0后应出现领奖按钮并发送type1/slot0/quest1 TaskRewardReq；客户端没有全局自动跳回当前任务。','anchors':['UIActvGuildRegattaBoard.cs:127','UIActvGuildRegattaBoard.cs:285','UIActvGuildRegattaBoard.cs:350','UIActvGuildRegattaBoard.cs:394','UIActvGuildRegattaBoard.cs:493']},
'reopen_board':{'condition':'OnShown重置mSelSlot=-1，只清选中态，未更改curTask。','observable':'重新进任务板默认无详情领奖按钮，必须点中当前任务格；不能据此认定curTask丢失。','anchors':['UIActvGuildRegattaBoard.cs:54','UIActvGuildRegattaBoard.cs:374']},
'identity_mismatch':{'condition':'仅当curTask(type/slot/questId)与板中对应task不一致/槽缺失，IsMine=false，完成状态和领奖入口可能无处显示，服务端仍因curTask非空拒绝新接取。','observable':'同时比服务端/客户端curTask与personalTasks[slot]或unionData.tasks[slot]，缺一不能确诊。','not_confirmed':'历史无Refresh/GiveUp/TaskRewardReq，未证实本玩家slot0发生变化；普通选格不会造成identity mismatch。','anchors':['UIActvGuildRegattaBoard.cs:279','UIActvGuildRegattaBoard.cs:285','UIActvGuildRegattaBoard.cs:290','ActivityMeta.GuildRegatta.cs:183']},
'server_semantics':'CanAccept先判curTask非空再判剩余次数；完成仅标completed不清curTask；合法领奖后才补个人槽/questId++并ClearCurTask。当前个人槽禁止Refresh；买次数没有清curTask功能。',
'ack_handling':'客户端TaskOpAck交OnGuildRegattaAck：非0弹错误，再刷UI；服务端请求日志不包含Ack，0条Ack日志不是成功或无错误证据。',
'production_limit':'上述仅固定master源码的可验证条件，未取得玩家实际客户端程序集/生产服务端版本，不把本源码当生产实证。'};save('ui_state_hypotheses.json',ui)
conclusion={'generated_at':dt.datetime.now(TZ).isoformat(),'case':'AI-43992','user_id':'2086290','server_id':'2280','phase':'read_only_investigation_complete_pending_curTask_or_ack','diagnosis':{'verdict':'UNCONFIRMED','summary':'障碍早在购买前存在。首个个人slot0接取后有320分钟建筑加速，跨三天未见任务领奖/放弃；优先核旧任务仍占用及其领奖显示入口。尚无真实cfgId/curTask或错误Ack，不能确诊待领奖、孤儿占位、计数BUG或扣费未到账。','recovered':'没有恢复领奖的独立证据，查询水位至11/2 08:59；这不证明此后仍失败。','purchase_does_not_solve':'三次购买与资产扣费已由前次证据证实，本次不重复当作根因。购买只加接取额度，实际阻塞要以curTask和Ack判定。'},'confirmed_facts':[
'首次JoinReq=10/30 16:46:01.397；首次个人TaskOpReq=16:50:27.343，type1/slot0/quest1/op0。请求本身不证成功。',
'首次请求后同一建筑1406001，16:50:46使用11012×5、16:50:52使用11002×59，均5分钟，共名义320分钟；只支持加速250分钟候选，不证明真实任务cfg/completed。',
'10/29~11/2请求全链71条，包含个人slot0之后反复其他个人/公会槽接取；任务领奖请求0、放弃/刷新请求0。10/31的两个NodeRewardReq属于航道节点奖励，不能充当任务领奖。',
'11/1三次购买前已在反复接取，购买后继续公会slot10/quest13/op0；最晚11/1 22:45:18仍拉组信息，11/2到查询时点无远航请求。',
'首次接取与购买短窗UID上下文各31/22行；同窗warn/error/任务Ack精查均0，未获得实际拒绝码。',
'新鲜数仓本期任务type20仍0；玩家活动水位11/2 08:55:06、资产08:57:08，2280服活动水位08:59:59。',
'最新AICS回拉16条，玩家仅原3条文字，无新增任务名/进度/错误或附件。',
'登录DLC确有4710→4654→4710回退：11/1 21:30:55为4710，21:40:06和21:44:26为4654，22:01:57/22:19:13/22:43:33为4710；600钻发生22:09，故不能直接归因为购买时仍旧DLC。',
'iGame basic/custom只读调用成功但没有任务状态，custom=[]；已登记categories GET返回404；没有执行写GM、feval或临时生产命令。'],
 'ruled_out_or_not_supported':['不能把NodeRewardReq当任务领奖；它不能证明curTask已清。','没有可用证据支持三笔购买未到账；也不能只凭扣费推导玩家当前buyTimes存档。','没有本玩家公会/个人切页导致slot身份变化的实证；源码选格只改变本地选择，不修改curTask。','没有玩家刷新当前slot0的请求证据；master还禁止刷新当前个人任务。','DLC回退不是缺陷定案；购买前已恢复4710且无真实客户端当前任务数据。'],
 'unverified':['实际curTask.cfgId/type/slot/questId/progress/completed；第一请求是否成功。','服务端与客户端对应personalTasks[0]及unionData.tasks[10]的cfgId/questId/playerId/startTime，以及当前选择mSelType/mSelSlot。','三次购买后的buyTimes/usedTimes/passLevel/remaining次数存档及实际TaskOpAck.errCode。','生产服务端SHA、各DLC对应真实UI/config内容，回退是否造成此玩家当前状态不同步。'],
 'ui_state_conditions':ui,
 'plan':['最小只读补证：同一活动实例7701995844969693184的服务端guildRegattaData(curTask完整字段、personalTasks、unionData.tasks、buyTimes/usedTimes/passLevel/score/completedTasks/initUnionId/groupId)及对应客户端下发数据、mSelType/mSelSlot；同时保留下一次实际TaskOpAck.errCode，不再购买。','若curTask=个人slot0/quest1且completed=true、板槽身份一致，验证点选该格出现领奖入口；先定位为何玩家一直选其他格/重新打开无选择，不清任务。此路线不需要追加资源消耗。','若服务端合法curTask与客户端板槽身份不一致，复现数据下发/合并、DLC加载与刷新恢复，最小修复仅落已证不一致环节。','若两端板槽均与curTask身份不一致，再追槽变更/持久化，并按真实状态做源头修复与定向数据恢复；不能无条件清槽。','若curTask未完成，核真实任务cfg条件、320分钟生效计数及初始化基线；若curTask=null，按实际Ack追次数/锁盟/分组/公会槽占用等其他拒绝路径。','测试服验证：合法完成但未领奖仍占用；选其他格显示0但不覆盖旧进度；选回当前格可领奖一次；重进/切格不丢当前任务；身份错配有可诊断证据。'],
 'next_step':'root据此更新跟进为待真实任务状态/错误码；优先查旧个人slot0，不要求再花钻，不无条件清槽或退款。',
 'actual_changes':{'product_code':'none','config':'none','production':'none','jira':'none','outbound':'none','evidence_only':str(R)},
 'validation':{'status':'PASS for read-only evidence integrity; defect not confirmed','request_rows':71,'reward_requests':0,'giveup_or_refresh_requests':0,'all_log_queries_max24h_limit1000_not_saturated':True,'inherited_source_digests_match':True,'source_ref':ref,'production_ref':'未核','login_auth_fields_redacted':True},
 'evidence_files':[{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(R.glob('*.json')) if p.name!='conclusion.json'],'inherited_evidence':[str(P/'assets_2086290.json'),str(P/'source_digests.json'),str(P/'findings.md')]}
save('conclusion.json',conclusion)
report='''# AI-43992 · 600钻后仍无法接取：补充只读结论

实际阻塞尚未确诊；新证据应优先核旧个人任务占用和领奖入口，不能只解释购买用途，也不能认定扣费未到账。

- 10/30 16:50:27首次请求个人slot0/quest1，其后19秒对建筑1406001使用5+59个5分钟加速，共320分钟。若真实任务为9315001，则超过250分钟要求；实际cfgId/curTask未知，**不能写成该任务已完成**。
- 从10/29活动起到11/2，共71条远航请求，未见TaskRewardReq或放弃/刷新请求。10/31两个NodeRewardReq是航道节点奖，不能替代任务领奖。购买前已反复接取其他个人/公会槽，问题早于600钻购买。
- 首次接取和购买短窗的警告、异常与任务Ack查询均0；只拿到Req，**没有真实拒绝码**。最新任务领奖BI仍0，2280服数据水位到11/2 08:59:59；尚无恢复成功证据。
- 客户端11/1 21:30补丁4710→21:40/21:44补丁4654→22:01后回4710。购买在22:09，不能直接把旧DLC当购买时根因。最新AICS仍16条，无新增任务细节、错误或截图。

固定master `b5630381ff322b0de5f61095bae9b30e3ef39206` 的任务板同时展示个人和公会格。选格只改本地选择，重进会清空选择；详情/领奖按钮仅属于选中的格。**若**有效已完成curTask仍是个人slot0，选其他公会格会显示0和接取按钮，而服务端先因curTask非空拒绝接新任务；选回匹配的个人slot0才应显示领奖。**若**curTask与板槽type/slot/questId已不匹配，已完成入口也可能无处显示，但本玩家没有这份状态证据。见 `ui_state_hypotheses.json`、`source_anchors.json`；master不等于生产版本。

iGame现成只读basic返回基本资料、custom返回空列表，均没有curTask；官方登记的categories入口实际404，已停止尝试其他类别。下一步最少要取得同一实例的服务端和客户端curTask、personalTasks[0]、unionData.tasks[10]（含cfgId/questId/startTime/playerId）、buyTimes/usedTimes/passLevel，以及实际TaskOpAck.errCode和客户端当前选格。先分“有效待领奖/板槽错配/未完成/其他拒绝”再修；不让玩家再购买，不无条件清槽或退款。

仅新增本diamond_followup目录证据与报告，未改产品代码、配置、生产、Jira，未外发。原始SQL/日志、回拉原话、版本明细和机器结论均在本目录；登录授权字段已遮蔽。所有日志窗口≤24h、limit1000且未饱和，继承源码摘要已逐文件复核一致。
'''
(R/'findings.md').write_text(report,encoding='utf8')
assert load(R/'conclusion.json')['diagnosis']['verdict']=='UNCONFIRMED'
print(json.dumps({'conclusion':str(R/'conclusion.json'),'report':str(R/'findings.md'),'requests':len(timeline),'taskRewardReq':0,'validation':'PASS'},ensure_ascii=False))
