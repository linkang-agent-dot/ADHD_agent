import sys
sys.dont_write_bytecode=True
import pathlib,json,datetime as dt,hashlib
R=pathlib.Path(__file__).parent;I=R.parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,d):(R/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
allr=read(I/'candidates.json')['candidates'];byid={r['ticketId']:r for r in allr};rank=byid['6ae783e8f46a0266109d58a7'];shop=byid['6ae6f654f46a0266109b85b4'];v=read(R/'validation.json');p=read(R/'probe_results.json');assert v['exit_code']==0 and p['scenarios'][1]['openedRank']==2032
images=[a for a in read(I/'priority6_attachments.json')['read_only_downloads'] if a['ticketId']==rank['ticketId']]
for a in images:a['directly_viewed_this_review']=True
save('images_direct_review.json',{'images':images,'observations':[{'file':'01.png','facts':['Halloween Adina Pinball主界面，左上World Ranking和Sea Ranking两个独立入口可见。','World入口预览两件奖励，Sea入口预览一件英雄头像/皮肤图。'],'not_proven':'静态图没有记录点击哪个按钮。'},{'file':'02.png','facts':['Ranking Rewards弹窗，前几名展示#157/#63/#115等不同服玩家。','本人#112[Oops]Galadaras，131600分，Not ranked。','下方原文Score 150,000 or higher to make the leaderboard。'],'not_proven':'标题本身未写World Ranking，不能仅靠标题定榜；150000阈值与跨服列表共同支持世界榜，结合配置与真实方法实证。'}],'upload_order_not_click_video':True})
anchors={}
for f,needles in {'UIActvMarble.cs':['private void RefreshRanks()'],'ActvRank.cs':['public void ShowRank(long activityId, int rankId','private void OnBtnBtnRankTrigger'],'UIHelper.Rank.cs':['public static void ShowActivityRank'],'ActivityMeta.cs':['public (Type, UIData) GetActivityRank'],'PlayerActivityTriggerConditionBase.cs':['public virtual Type GetActivityRankUIType','public virtual (Type, UIData) GetActivityRank'],'ActivityLuckyWheelCondition.cs':['public override (Type, UIData) GetActivityRank']}.items():
 lines=(R/'source'/f).read_text(encoding='utf-8-sig').splitlines();anchors[f]=[{'symbol':n,'line':next(i for i,l in enumerate(lines,1) if n in l)} for n in needles]
save('source_anchors.json',anchors)
result={'checked_at':dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).isoformat(),'phase':'read_only_diagnosis_complete','cases':[{'ticketId':rank['ticketId'],'user_id':1859440,'server_id':2110,'classification':'CONFIRMED_CURRENT_MASTER_CLIENT_ROUTING_BUG','needs_fix':True,'conclusion':'Sea Ranking入口传入本服2033，活动条件基类丢弃参数，最终仍打开主榜2032；真实方法已复现。','production_boundary':'玩家重复原话+截图与缺陷一致；未核玩家安装程序集等同当前master，不冒充线上热修验收。当前master本身缺陷确定，足够给程序修复。','fixed_ref':p['fixedRef'],'source_chain':['AO101042/Content8511/MainRank2032','ActvMarble8511.ServerRank2033','UIActvMarble.RefreshRanks→mDailyRankWidget.ShowRank(activityId,2033)','ActvRank.OnBtnBtnRankTrigger→UIHelper.ShowActivityRank(activityId,mRankType)','ActivityMeta.GetActivityRank→ActivityMarbleCondition inherits default','ActivityMarbleCondition未覆盖GetActivityRank','base.GetActivityRank choosescfg.MainRankID, ignores2033 forUIWorldTrendRank','UIWorldTrendRank receives2032'],'config_fact':'2032世界榜入榜150000；2033海域榜80000。截图实际150000且131600未入榜。','probe':p,'minimal_fix_direction':'只给ActivityMarbleCondition补明确榜ID处理（可参照ActivityLuckyWheelCondition.GetActivityRank），使默认主榜2032、指定ServerRank2033分别传入UIRankData；不要改通用基类或榜分/发奖配置。复测两个入口和两榜奖励/门槛。','actual_product_change':False,'raw_player_messages_file':str(I/rank['raw_messages_file']),'direct_image_evidence':'images_direct_review.json'},{'ticketId':shop['ticketId'],'ai_key':'AI-43974','user_id':2716328,'server_id':2790,'classification':'PLAYER_WITHDREW_PURCHASE_MISUNDERSTANDING','needs_fix':False,'conclusion':'玩家后续明确承认之前已买过打折英雄，自己搞错并请忽略工单；本单应从待修候选移出。','decisive_quote':next(m for m in shop['player_messages'] if 'realised i made a mistake' in m['plain_original']),'quote_at_bjt':'2026-11-01T16:39:19.356+08:00','latest_followup':'11/2仅问服务器100日在哪里看，非商店复发。','boundary':'这是玩家主动撤回个案，不外推所有商店刷新/限购均无BUG；不需要无商品ID继续猜重置机制。','raw_player_messages_file':str(I/shop['raw_messages_file']),'actual_product_change':False}],'verification':{'probe_exit':v['exit_code'],'real_methods_extracted':True,'entire_actual_marble_condition_compiled':True,'image_count_directly_viewed':2,'no_new_api_or_player_state_queries':True,'production_changes':0,'jira_changes':0,'messages_sent':0},'next_step':'root将SeaRanking列为明确客户端待修并安排修复/验收；AI43974移出待修。保留本轮原件，不覆盖inventory旧快照。'}
files=['source_manifest.json','source_anchors.json','config_chain.json','images_direct_review.json','probe_results.json','validation.json','Program.cs','fixture.cs.txt','extracted_probe_fixture.cs.txt','probe_run.log']
result['evidence_files']=[{'file':f,'sha256':hashlib.sha256((R/f).read_bytes()).hexdigest()} for f in files];save('conclusion.json',result)
(R/'findings.md').write_text('''# 排行榜与商店两案复核

受众重要关心的是：哪项有明确程序缺陷需要修、哪项只是先前候选应移除。

SeaRanking（1859440/2110，ticket `6ae783e8f46a0266109d58a7`）为当前master确定的客户端路由BUG。已直接看2原图：主界面有世界/海域双入口；弹窗展示不同服玩家、本人131600分未入榜且写需150000分。固定配置AO101042→Marble8511，世界2032门槛150000、海域2033门槛80000。

真实方法执行证实：点击2032打开2032，点击2033也打开2032，exit0。UI入口确实传2033，UIHelper和ActivityMeta继续转交；但ActivityMarbleCondition没有GetActivityRank覆盖，默认基类只取MainRankID2032，丢掉指定榜号。探针抽取真实点击/路由方法，并编译完整原ActivityMarbleCondition；仅配置/玩家/窗口基础设施为测试壳，没有改产品。源码固定`4cdbb11f1114365b904bd557a05d15209e4e597b`，不是生产程序集确认；玩家原话和图与此缺陷吻合，但未冒充线上热修验收。

最小修复方向是在Marble条件类明确接收榜ID，参照现有LuckyWheel覆盖实现，保留默认世界主榜、指定海域本服榜。避免改通用基类或榜积分、发奖配置。修后验证双入口、不同门槛与奖励预览。

AI-43974（2716328/2790）应移出待修。完整原话中，11月1日16:39:19.356玩家说“I realised i made a mistake…heroine purchases on sale i already bought…forget my ticket”，即自己已买过打折英雄，并主动撤回。11月2日仅改问服务器100日。首条售罄控诉不能覆盖后续自解；这个判断仅限本单，不推断整个商店机制。

机器结论入口`conclusion.json`；源码/配置哈希、真实探针结果、直接看图观察均在本目录。仅新增只读证据，无生产、配置、业务代码、Jira或消息操作。
''',encoding='utf-8')
extraids=['6ae59534f46a02661098bd5d','6ae5ada2f46a02661098e930','6ae78deaf46a0266109d5c8e','6ae76e2df46a0266109d5027','6ae77c43f46a0266109d55dd','6ae6919ef46a0266109b1726','6ae67510f46a0266109b0d3c']
save('additional_high_signal.json',{'selection_explanation':'原priority6是首批明确原话便于分派，不是147候选严格风险排序，不是穷尽清单；追加高信号从现成155原件有界抽取，没有扩API。','entries':[{'ticketId':byid[t]['ticketId'],'AI':byid[t]['ai_keys'],'uid':byid[t]['user_id'],'server':byid[t]['server_id'],'original_player_messages':byid[t]['player_messages'],'attachments':byid[t]['attachments'],'linked_X3NEW':byid[t]['linked_X3NEW'],'raw_messages_file':str(I/byid[t]['raw_messages_file']),'not_yet_diagnosed':True} for t in extraids],'notes':['前2单海誓付费权益次日重锁，优先核付费/周期机制及订单。','AI44019称资金/竞价币三次异常，保留待核。','AI44007已找到币邮件但第四名奖励仍未见；AI44015另一玩家第二名奖励未收，2图；两例可并组核查榜奖，不能把币找到当全诉求解决。','AI43955榜分与个人任务分不同且3图、AI43946采集条满但仍采集且1图，均另留待核，不因不在6项就丢弃。']})
print('RANKING_BUG_CONFIRMED_SHOP_WITHDRAWN; additional7 indexed')
