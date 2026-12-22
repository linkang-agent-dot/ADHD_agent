# Project Memory

> 规则：一行一指针，明细进 topic 文件。缩写 R:/F:/P:/W:=reference_/feedback_/project_/workflow_ +`.md`；链接里 `KB/`=`C:\ADHD_agent\KB\`；`P:idx_ovf#N`=超长行原文在 project_idx_ovf.md 的 ## #N。
> ⚠️ 上限按字符数（24980，判据 `len(io.open(...,encoding="utf-8").read())`）且 <200 行，超了尾部静默截断；目标 ≤17k。单行 >150 字=迁明细；删明细前先确认 topic 文件已有。
> 🔴用户12-01：memory 别堆知识类内容（链路/做法/范本放 KB 就够），memory 只留铁律+指针+偏好。
> 两级：本文只放铁律(☠/⚠️/🔴)+指针，在途状态一律进P:case_board；找东西=R:memory_index_lookup，P2/X2=R:memory_index_p2x2，闭环案子=P:x3_closed_cases_index。旧规则/精简史=P:idx_ovf#0，早期快照=R:memory_index_archive。
## 在途案子（状态已搬出）
- **在途案子状态板=P:case_board** — 涉及任何在途案子先读它(状态/卡在谁/下一步/入口);推进只改board对应块+更新日期,☠MEMORY不再写在途状态/MR号 …P:idx_ovf#84
- 从案子行抽出的通用铁律:☠P2皮肤搬X3先过风格评估页(A/B/C) · ☠seedance贴近镜头会漂写实→prompt加STYLE LOCK+出两条择优 · ☠信物ID只认英雄基准行 …P:idx_ovf#85
## 平台 / 工具入口
- 买量素材选片库Creative Desk取全量+脚本分析口径=R:creative_desk_web_selection — ☠数据在同源data/desk.json;JS返回1500字截断→写进DOM再读;别只看「推」档下结论
- gamelab(游戏包/美术资产站,可下竞品包解包查逻辑)=R:gamelab_competitor_unpack · 后台计划任务清单=R:background_scheduled_tasks · 策略游戏雷达=R:game_radar · 无头调claude CLI=R:headless_claude_cli …P:idx_ovf#49
- ☠Codex报「browser access host is unavailable」=线程跑在managed daemon非桌面端,桌面端新开对话即可=R:codex_browser_host_unavailable
- 163邮箱批量下发票(接口取mid/附件;☠首次下载要用户点允许(截图看不到);☠一封可合并十几张发票,附件编号要扫到连续空;页面访问127.0.0.1被拦)=R:163mail_invoice_download
- 从GitHub装第三方skill=R:github_skill_install — ☠curl报REVOCATION_OFFLINE加`--ssl-no-revoke`;git clone会断 …P:idx_ovf#86
- 🔴GUI SOP门禁 hook 已于11-10按用户令从settings.json移除(备份settings.json.bak_gui_sop_20261110;脚本gui_sop.py仍在)=`KB\方法论\GUI开发与验收SOP.md`末节
- 发demo站/报表一式两份=R:demo_deploy_history_encoding — ☠历史文件是GBK,按utf-8读会炸;工具`tools\demo_publish.py` …P:idx_ovf#87
- ☠本机几十个explorer.exe=各窗口explorer/start/os.startfile开文件残留的/factory COM进程(每个~140MB),判别看命令行带/factory,开HTML直接调浏览器=R:explorer_factory_process_leak
- 录屏过程稿写`D:\KB_录屏过程稿\<KB相对路径>`,KB只落成片;拆帧中间产物>3天直接删(mp4成品/会话根目录散图不删)=F:recording_drafts_on_d
- **三盘清理统一入口**=`KB\方法论\三盘空间自动清理.md`(末节为准) — `KB\方法论\tools\disk_cleanup.py scan/auto/report`(三档,规则表disk_cleanup_rules.py);计划任务ClaudeDiskCleanup每1h自动执行(含小红书MCP容器垃圾);☠E盘爆先看分页+Docker vhdx;☠禁uv cache prune --force(删坏UnityMCP)
- 腾磁盘空间地图=R:disk_migration_20260713(过期过程稿每天自动清=计划任务ClaudeDiskAutoPurge;☠盘爆头号元凶=x3全量worktree/独立Unity开worktree …P:idx_ovf#88
- GRFal实现+Prompt=`KB\方法论\GRFal工具实现与内部Prompt逻辑总览.html`末节 — ☠09-16协议换/api/tasks;完成JSON无status;别用--submit-only …P:idx_ovf#70 …P:idx_ovf#89
- ☠GRFal音效+豆包audio_scene都拦吻/吮吸措辞,合成颗粒被否「像弹珠」→长吻音=视频模型(seadance25)图生视频取音轨,不行再走授权音效库=R:grfal_sfx_blocks_kiss
- X3真机图白/`bundleName is Null`=R:x3_bundle_name_null_white_image …P:idx_ovf#51 …P:idx_ovf#90
- 竞品拆包查规则=gamelab(SS=State_of_Survival,先搜corpus键名再拉csv/lua;下载用main_url,去)=R:gamelab_competitor_unpack
- ☠Gemini命令行=Antigravity CLI(`agy`,winget已装);可派单窗口=`AgyDispatchgy_chat.cmd`+`send.py`;Gemini CLI个人账号06-18已停服;agy报「地区不可用」=账户BUG非网络(11-23已修,直连可用);多模型协同落地入口=`KB/方法论/多模型协同/README_落地方案.md`=R:gemini_cli_antigravity
- **多模型分工定案(11-23)**:Claude总指挥;客户端=Gemini方案→GPT写→Claude审;配置=GPT做Claude审;数据=GPT做+Claude/Gemini各审;DEBUG=Gemini主导Codex执行;音视频=Gemini;☠美术不给GPT=P:multi_model_roles
## P2 / X2（已下沉二级索引）
- **P2/X2 专用指针全表 → R:memory_index_p2x2** …P:idx_ovf#53
## 配置表知识库（P2/X2/X3）
- 节日活动形式知识图谱=R:festival_knowledge_graph — 39种形式,节日设计先读 · [P2节日形式T级排行] — 现行v2按活动窗口算ARPC+渗透 …P:idx_ovf#91
- Config Library=R:config_library · X2权威源=R:x2_config_library …P:idx_ovf#92
- X3本地服三服起法=R:x3_local_server_truth …P:idx_ovf#55 · X3配置真源=x3-project子树=R:x3_gdconfig_truth …P:idx_ovf#28 …P:idx_ovf#93
- 本地 GM 批量走客户端 `GMDebug.Instance.DispatchGM`(~1s/条)别走 telnet(~15s/条且会丢)；同 BaseActvID 换期要重登清玩家副本=W:x3_local_ser …P:idx_ovf#94
- X3养成投放四通道=R:x3_progression_delivery_channels — 独占信物才是护城河 · X3节日付费梯度(超R每天≈$24~25 …P:idx_ovf#95
- 活动换界面不改类型=ActvOnline.UIOverride填类名;累充复用UIActvCumRecharge(皮肤SBS/表情气泡/代币图标)=R:x3_actv_ui_override_cumrecharge  …P:idx_ovf#96
- X3配置MR审查过了我自己合(df)=F:x3_mr_auto_merge_after_review — 工具`x3_mr_wait_review_merge.py`;报问题不合 …P:idx_ovf#97
- X3配置知识库=R:x3_config · TimeCycle=R:x3_timecycle · Reward写入规则=R:x3_reward_table_rules …P:idx_ovf#57
- 查TGS平台(mcp-tgs,X3线上=goldus3)=R:x3_tgs_mcp_login — ☠必须点带access-key的链接登录,直接登后台不算；☠线上控制台=tgs-console.a3games.com(钉钉SSO)，console.tap4hub.com只有dev/betaus2
- X3港湾之夜(感恩节联盟做菜504)数据口径+监控=R:x3_harbor_nights_data
- 累充隔离=R:x3_recharge_isolation(☠断档期充值进度补不上⇒必人工补) · 积分活动=R:x3_score_activity …P:idx_ovf#99
- X3预购连锁各档解锁=活动开始+N小时=R:x3_preorder_chain_unlock — ☠挪开始日领取日跟着平移 …P:idx_ovf#58 · X3福箱=ActvCrafting=R:x3_lucky_box_crafting(含☠锚点PackType30付费=活动总限购非每日) …P:idx_ovf#74
- ☠X3成就礼包按活动cfgID硬绑(入口按钮/解锁/列表取首个Target)，活动换AO号必改TriggerParameter=R:x3_achievepack_activity_binding
- X3 ActvGroupSchedule关行只影响以后开的主活动(子活动新建时派生一次,已开不删)/BaseActvID互斥防双开/航海储蓄罐14期共用=R:x3_actv_group_schedule
- X3链式礼包每日/本期限购开关=ActvOnline.PackDailyRefresh(非Pack表)=R:x3_chain_pack_daily_refresh
- X3 Pack列位权威表=R:x3_config_library#-pack__packtsv-列位权威表 — ☠**92行表头**,限购=[20]BuyCount(非[39]Priority) …P:idx_ovf#100
- ☠X3礼包折扣券(Pack.Allowance)折后价只能落现有PackPrice档;持券自动用券只是客户端行为,服务端认useDiscount=false(11-16核,复选框只改客户端)=R:x3_pack_allowance_discount
- ☠X3节日册被装进普通册界面(底栏藏品宝箱/互赠/回收=普通册)→黑金牌字看不见/大奖弹使用窗;languageKey区分大小写=R:x3_festival_cardbook_in_ordinary_ui
- ☠X3导表int列填「a|b」不报错⇒eval成按位或非0静默生效(100594/100595 ForbidRestartOpen串列=重启不重开)=R:x3_exporter_int_eval_pitfall
- X3礼包挂权益(BP/月卡加权益)=R:x3_pack_privilege_perks — 纯配置=Pack.Privilege+Privilege type2解锁专属商店;☠type6双倍BP奖励无代码
- X3活动列表排序=R:x3_activity_list_order — ☠同Priority按AO号升序;☠活动从节日入口消失=实例快照了旧GroupId,修法GM下掉重开;☠组页签混进无组活动=分组坏非排序坏 …P:idx_ovf#101
- ☠X3 HUD组入口代表活动=直达页签(集卡册106113)⇒点入口绕过活动中心直跳,面板内防护挡不住;修/验从真实HUD入口点=R:x3_hud_group_entry_direct_window
- ☠X3 gold热更(x3-svr-hotfix)凭据11-24已配齐,卡在kadmin账号只在x2组织、无X3(Inner)组织(freeze报「无权操作」),需管理员拉进X3组织=R:x3_gold_hotfix_permission
- X3 AIDocs索引=R:x3_aidocs_index · 工程仓skill盘点=`KB\方法论\X3工程仓_skill与AIDocs盘点_20260923.md` …P:idx_ovf#102
- X3聊天分享新增类型手册=R:x3_chat_share_playbook — 四改点;☠最易漏SocialEx两个switch;☠protogen只吃message上方第一行注释 …P:idx_ovf#103
- X3真机/Mac包feval直连=R:x3_feval_device_probe(调试面板IP=设备IP;9999=feval;中文输出GBK用Base64绕) …P:idx_ovf#104
- 线上报「已修好的BUG」先查玩家DLC号含不含修复(客服单version末段=DLC号)=`KB/方法论/tools/x3_dlc_has_fix.py`,见R:x3_dlc_eligibility末节
- 活动界面露中文占位文本(活动标题几个字)=F:x3_ui_placeholder_text_triage — 先对截图时刻资源号/会话,再查OnShown数据空早返;☠开期不推客户端(在线跨开期必现,11-16 4035已修!5631/!5632);☠封包前grep `TODO[i18n]`/写死中文
- 玩家报「活动消失/界面变旧」先查DLC回退=`KB/方法论/tools/x3_player_dlc_history.py <uid>`(☠点「修复」=清DLC回母包;rawAssembly空=本地缺热更DLL …P:idx_ovf#105
- X3 IAP发货giftId契约=R:x3_iap_delivery_giftid_race — 「有购买邮件但界面还显示Buy」先读 …P:idx_ovf#107
- X3按路径加载资源Editor里Exists判false(自定义收集不被Editor校验认)=加BuildConfigValidatorSettings白名单=R:x3_editor_buildconfig_whit …P:idx_ovf#108
- ☠X3共享Unity卡「Importing (iteration N)」数小时=主仓文件整体重写后首刷全量重导+逐轮扫描越导越慢;诊断看标题+SourceAssetDB时间;重开须问用户=R:x3_unity_full_reimport_stuck
- ☠X3新皮提前进分支=ShowReq加actvstart藏(Id=0恒藏);至尊换装属性会叠加须清零;克隆道具带旧节日ObtainID;老皮换装行要暂存(配色珠不看可见性);DK列注释须含DK_;黑金礼包壳外框被隐藏;节日册多本写死点=R:x3_skin_prelaunch_hide_and_chroma
- ☠X3俱乐部互动遮罩(摸头判成身体)=R:x3_heroclub_interact_mask — 红头绿身蓝手;21款觉醒皮方块遮罩11-25重画MR!6205;重画工具`tools/x3_heroclub_mask_regen/`
- ☠X3主城/船只套装上线前必关客户端开关`ClientConst.HideSkinSuitEntrances`(写死true,两套共用 …P:idx_ovf#110
- ☠X3排行卡皮肤视频裁切=R:x3_rankcard_video_framing — 取景走新表HeroSkinRankCard+fit/sim流水线;☠HeroSkin表尾加列会挤服务端AffixInfos字段号
- ☠X3任务440(道具消耗)把活动结束ItemRecycle也计分(只排除钓鱼);消耗积分榜与回收活动同TimeCycle=线上白送榜分(挖孔106031/108502)=R:x3_task440_counts_item_recycle
- ☠X3跨服活动的内容表本服榜(ServerRank)须在ServerActivityRankMeta按ActvType放行,否则静默不结算(11-07万圣弹珠2033漏发);至尊皮缺前置传说皮=卡显示锁=R:x3_crossactivity_serverrank_settle
## 数据查询 / 数仓
- **X3周年庆整体回归FINAL**=`KB\产出-数据分析\X3_周年庆_整体回归_20261008\` — 🔒最终标准=节日期ARPC vs上次节日(周年$100.9 vs马戏$86.3=+16.9%) …P:idx_ovf#22
- **X3万圣整体回归FINAL**=`KB\产出-数据分析\X3_万圣_整体回归_20261109\` — 🔒ARPC $114.0 vs周年$100.9=+12.9%;净增非替代;换期复跑照README
- 其余节日回归/付费结构/弹珠/外显投放线/形式排行/货架体检产物指针=`KB\方法论\节日活动数据回归索引.md`末节「X3 节日回归产物指针」(双节口径入口=`KB\产出-数据分析\深海节&世界杯回归\数据口径统一.md`)
## 产出路径 / 生产
- X3配置通用小工具全目录=R:x3_kb_tools_catalog — `KB\方法论\tools\`，**用前先读它的条目**(30个工具+坑) …P:idx_ovf#112
- 全链路产出路径=R:output_paths — **发出去的HTML必出单文件自包含版**(`html_inline_assets.py`) …P:idx_ovf#113
- 纪念卡face1别照搬皮肤立绘姿势/场景,face2放大查躯干扭曲=F:memorial_card_face_not_skin_copy
- 感恩节/黑五美术禁用南瓜(跟万圣撞)=F:thanksgiving_no_pumpkin
- 「搬运」美需先解图验主题=F:reskin_art_source_theme_check · 出图前先确认画什么物件=F:art_subject_confirm_before_generating(风格锚=现役件) · 复用旧资源必须开图看=F:reuse_asset_open_and_look
- X3节日美术20类开单清单=R:x3_festival_art_type_checklist — **开节日美术单前逐类过** · X3美术规范=R:x3_art_resource_spec · 透明资源差分验真=F:transparent_asset_diff_check
- [X3 9-12月美需缺口台账](KB/产出-本地化与美术/X3_9-12月美需缺口盘点_20260904.md) — 提美需/过单唯一入口;☠美需状态只看KB不查Jira=F:art_request_status_in_kb_not_jira
- X3互动视频(QTE)中文→外语嘴型成片=`KB\方法论\X3互动视频_多语嘴型SOP.md`(工具`x3_qte_lipsync.py`配置驱动;Seedance视频编辑+自念人声+langT;星璃/艾琳娜四语11-16定稿!5687)
- ☠俱乐部亲密互动视频别铺垫:开场≤3s进亲密、首个QTE≈10s、字幕UI(p11样式)+玩家2~4句文字回应=F:heroclub_interaction_pacing
- X3俱乐部互动边框格式=F:heroclub_interact_frame_format — ☠必须贴满画布四边(照凌霜/柳柳)·轻量不抢戏·后处理禁裁边;万圣四框10-12三轮返工
## 工作流
- X3本人提交定期审查=计划任务X3CommitReview(周二20:00/周四09:30,只读,钉钉报告)→`KB\_自动流水\周提交审查` …P:idx_ovf#114
- 节日BUG判定(机器人+日报BUG汇总页签同口径,改一边同步另一边;☠auto-L2单只看标题+玩家原话)=`skills/x3-festival-monitor/_halloween_bug_digest.py`,见R:x3_festival_monitor末节 · ☠换节日必在`x3_bug_dingtalk_loop.py` FESTIVALS加条目(11-16黑五漏加+盘满缓存0字节+dws掉登录⇒停摆2天)
- 节日BUG钉钉闭环(只筛节日;10-27起每5分钟全天+先报后查(AICS/舆情只报不查,要查跑`--investigate`);来源=AICS直连+舆情群预警+Jira X3NEW,客服群只作复核 …P:idx_ovf#115
- **数据分析三件套**: 开工必过清单=W:data_analysis_must_check · ★模块库=R:data_analysis_module_registry …P:idx_ovf#117
- 节日What's New出稿=W:whats_new_festival — 模块名/卡号必现查Text表 · 玩家向公告=包装优先=F:whats_new_player_facing_wrapping …P:idx_ovf#118
- **铁律升级台账=R:rule_ladder** — 新踩高代价坑先登记级别(L0文档/L1清单/L2工具/L3 hook);L3统一入口`~/.claude/scripts/rule_gate.py`(已拦:裸jolt_export.py、xlsx_to_tsv.py)
- 仓内skill装家目录=薄包装=W:repo_skill_thin_wrapper · memory矛盾回写=只加标注不删+🔴未统一=W:memory_contradiction_annotation …P:idx_ovf#120
- **通用查找类 → R:memory_index_lookup** …P:idx_ovf#65 · X3界面动效方案=W:x3_motion_plan_from_recording · ☠动效方案只写反馈时刻 …P:idx_ovf#121
- X3 jolt/Jenkins导表仅历史CI参考(功能开发按11-03新规只本地ExportTable,见CLAUDE.md)=W:x3_auto_jolt_export · 🔴手动导表默认读废弃老仓⇒必传`config_source=new`,判据console`FLOW=new` …P:idx_ovf#122
- X3「云Unity」AWM=借mac13真机截图录屏(暂禁跑Editor);冒烟脚本+新号GM跳FTE(skipallguide+sirentrackingfinishnpc 1);☠日志带JWT=`KB\方法论\活动程序开发\X3云Unity接入_20261117.md`；🆕已打DLC可直接真机跑、没进DLC用Jenkins拿分支打包发AWM
- X3共享Unity连续录屏流程坑(切语言重载主界面/购买弹VIP只有前往查看/HUD图标位置会变按sprite定位/每步核顶层窗口/合成两步防爆内存)=R:x3_recording_flow_pitfalls
- X3界面效果图/改前改后三联=编辑模式PreviewScene离屏渲染真prefab(不进Play不叠主仓)=W:x3_offline_ui_render
- 共享 client 挂别人分支时临时放另一分支内容录屏+逐字节还原=W:x3_shared_client_temp_record — ☠先问是否有人在用 Unity/本地服 …P:idx_ovf#123
- 从git历史找回被清理删掉的资源=W:x3_restore_deleted_assets_by_guid — ☠按GUID判断是否只是搬家(防重复GUID)+按资源归位后的目录放(防Android未打包)+LFS smudge
- ☠x3-project 主仓 LFS 存储=E:/x3-lfs-store(11-18 挪,C 盘回 29G;E 断开则 LFS 取不到)=R:x3_worktree_cleanup末节
- X3 worktree清理三步=R:x3_worktree_cleanup — ☠盘爆先量主仓`.git`+`%TEMP%`,清worktree只回血4G …P:idx_ovf#124
- X3 冲突MR干净重提(导表产物不带/row_sync不收新表/协议reserved号)+客户端离线csc全量编译(不占Unity)+手改i18n bytes漏外层包装=登录卡死=W:x3_clean_mr_rebuild_and_offline_compile
- X3服务端Meta热更=CopyFields拷在途锁+不调OnStart,要在OnReload清锁重挂timer;公会启动清理会把未开始活动置actvFinish(!4726只豁免远航赛)=R:x3_server_meta_hotfix_reload
- ☠X3 ConstCfg加键=连带提交生成的proto+ConstCfg.cs、新键追加表尾、别在主仓跑GenCSharp(用假client单独生成)=W:x3_constcfg_add_key_codegen
- ☠删/重建ActvExchange兑换行按ContentID圈+查ActvOnline谁指向,别按号段(钓鱼重建误删挖孔8501货架)=F:x3_exchange_rows_delete_by_contentid
- 节日分支只搬部分功能进dev=W:x3_selective_port_to_dev — ☠以tip+blame为准,合并提交里的让号/挪目录必漏;dev图标库已拆分页图集,新图放ItemIcons/New
- 数值文档六节范式=W:x3_module_numerical_doc · 策划案模板=W:x3_festival_design_doc · 受保护分支+MR=W:x3_protected_branch_mr …P:idx_ovf#125
- ☠X3稀疏worktree提交DK资源要把/.agents/加进sparse，否则pre-commit的displaykey闸只警告就放行；补跑check_dk_integrity --ref HEAD --base HEAD~1 --fail-incremental=`KB/产出-数值设计/X3_11月黑五节日/大富翁通行证表情/_目录说明.md`末节
- ☠X3推送禁--no-verify;钩子被本地改过=去干净sparse worktree推(MSYS_NO_PATHCONV+restore .githooks)=F:x3_never_no_verify_push
- X3纯服务端Hotfix改动=D盘sparse worktree+mklink /J编译/跑Tests(不爆C盘)=W:x3_sparse_server_build
## Feedback（已下沉二级索引）
- **Feedback 指针全表(协作姿态/用户偏好/配置数据真源/换皮环境脚本坑,约90条) → R:memory_index_feedback** — ☠涉及 leader派单/验收、汇报格式、美术/界面效果图、配置改动、数据口径、换皮、脚本环境坑 先读它;新 feedback 指针加到那边不加这里
- ☠回复一律中文(含hook自检回报)=F:reply_in_chinese
- ☠改ActvOnline等宽表按英文字段名行定位列号,禁数第几列=F:actvonline_column_by_header_name
- 🔴给用户看的东西默认走网页(浏览器开HTML/并进看板),不用VS Code;md只当真源=F:open_md_with_vscode(10-08改) …P:idx_ovf#126 · 🔴未统一：待用户定(与F:html_open_local_not_artifact「本地打开不发Artifact」、F:open_page_in_user_browser 三条口径冲突,12-01清理未合并)
- ☠leader 不亲自干活，只分配+验收；自己收尾的单交业务窗口（如海妖 linkang-53）验收=F:leader_no_hands_on …P:idx_ovf#127
- 被用户指定为 leader 时才读 P:codex_dispatch_leader(规则段+最新一份快照;历史快照已归档KB) — leader守则全集=F:leader_no_hands_on(☠主动实时推进度别等用户问) …P:idx_ovf#128
- ☠GUI 完成=「实机/离线预览 vs 定稿同位置」并排图+差异清单，不许报「好了/写完/编译0错/已推」=F:gui_done_means_side_by_side(钓鱼3749 11-10 被批)
- ☠临时屏蔽/占位/先留空必登记恢复截止日;禁止改PlayerTitle.Category屏蔽铭牌(0=穿不上)=F:temp_hide_needs_restore_deadline · 机检BG-01/SKIN-01/TITLE-*必带--client
- F:feedback_ui_reskin_independent_acceptance — UI复刻/换皮每轮独立agent交三栏表(原件|当前|差异)，执行方不改表、清零才交唯一demo；裁决：工作日10-19给用户、其余时间agy自决并记录；已写入GEMINI.md第4节
