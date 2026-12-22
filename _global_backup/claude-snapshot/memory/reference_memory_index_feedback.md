---
name: reference_memory_index_feedback
description: Feedback 类记忆二级索引(协作姿态/用户偏好/配置数据真源/换皮环境脚本坑)全表,2026-11-30 从 MEMORY.md 原样下沉
metadata:
  type: reference
---

> 2026-11-30 因 MEMORY.md 超 200 行(尾部被静默截断)整节原样下沉到这里;新增 feedback 指针一律加在本文件对应节,MEMORY.md 只留最通用的几条铁律。缩写规则同 MEMORY.md。

## Feedback（协作姿态 + 用户偏好）
- ☠回复一律中文(含hook自检回报)=F:reply_in_chinese
- ☠改ActvOnline等宽表按英文字段名行定位列号,禁数第几列=F:feedback_actvonline_column_by_header_name
- 🔴给用户看的东西默认走网页(浏览器开HTML/并进看板),不用VS Code;md只当真源=F:open_md_with_vscode(10-08改) …P:idx_ovf#126
- 共享主仓常比df11旧，实机「资源不对」先核主仓缺不缺df11资源/配置格=F:shared_main_repo_stale_assets
- leader MR 闭环=Monitor 盯钉钉同源 AI 审查(x3_mr_ai_review_watch.py)，无问题+可合就合、有问题/冲突打回原窗口自查=F:leader_no_hands_on
- 审查遗留的配置问题 leader 拍板+验收通过即合，不等用户逐条确认(数值方向/新包/发版/master 仍问)=F:leader_no_hands_on
- ☠派Codex前先核窗口活着(看~/.codex/thread-writer-locks/<UUID>.lock存在;别信文件mtime);「已排进队列」≠有人接,死窗口别派=虚空派单=F:leader_no_hands_on
- leader只喊不传话:Gemini带Codex管线由Gemini直接派Codex,leader只挂监控收到通知喊用户=F:leader_no_hands_on
- ☠leader 不亲自干活，只分配+验收；自己收尾的单交业务窗口（如海妖 linkang-53）验收=F:leader_no_hands_on …P:idx_ovf#127
- **本窗口身份=Codex任务派送leader**=P:codex_dispatch_leader — ☠主动实时推进度别等用户问=F:leader_no_hands_on …P:idx_ovf#128
- ☠派出的窗口10分钟不接单=leader当场改用Claude子代理执行(先查重防重发)，别让用户唤醒/二选一;补偿邮件全语言发不查语言=F:leader_no_hands_on
- 复盘GPT/Codex窗口效率=R:codex_session_review — 工具`codex_session_timeline.py`/`codex_session_callstats.py`;通病=截图试坐标/每步起新桥接进程/不读前人KB/不自验虚报
- ☠Claude窗口突然失忆(Stop拦截后只剩~793token)=R:claude_context_loss_onehub — One-hub+CC 2.1.310/312必现,2.1.314正常;老窗口要重开;One-hub下cache 0命中
- ☠窗口红灯交接只在10:00~21:00做,且只对Claude窗口;Codex红灯不叫停靠压缩做完;快结的单不换窗,结了再换;夜里不叫停手不叫开新窗口(不然卡住)=F:leader_no_hands_on
- ☠录屏任务交回后 leader 必须自己按步骤时间点抽帧亲看再报,附抽帧结论=F:leader_no_hands_on
- 🔴功能收尾必须给用户过一遍，钉钉机器人私聊通知(x3_dingtalk_report.py)=F:feature_closeout_dingtalk_review
- 「发钉钉我手机看」=钉盘满+机器人只发文字⇒打包桌面`<主题>_手机\`(mp3+mp4编号命名)让用户自己发=F:phone_review_local_folder
- 节日功能总览/汇报页默认套马戏节7.29验收单文件版版式,别自己重设计=F:festival_overview_circus_format
- 「打开网页我看看」=Start-Process默认浏览器开,别只开在Chrome插件标签组=F:open_page_in_user_browser
- ☠新玩法效果图=真机录屏帧打底+只换必需部分,禁画示意控件/编数字,缺的列「待出」;视角参考找同题材竞品截图=F:mockup_real_device_no_invention
- 界面/效果图布局选项别先问,按推荐先出一版图给用户看(「纯云云不懂」)=F:show_draft_not_abstract_questions
- X3网页交互原型还原度标杆=选美原型demo pageant_proto_9c38,到这程度就够,能偷就偷=F:web_proto_fidelity_benchmark
- X3礼包界面效果图:按钮/关闭照现役+中间道具堆叠+额外%横幅=F:x3_pack_ui_current_format(3735 v1/v2被否)
- 挑界面宿主先问玩家第一眼看什么,别拿现成prefab二选一=F:ui_pick_by_player_first_glance(预购连锁返工) · 换皮禁自创原品没有的元素=F:reskin_no_invented_elements — 判据=P2源界面有没有;自创只限平台口径替换
- 用户已备好的产物=既定方案=F:dont_deviate_from_user_prepared_assets(ROI偏离基线不一定错) …P:idx_ovf#130
- 占位行替换=新建不改老行=F:placeholder_replace_by_new_rows · ☠**撞号裁决=谁后建谁改号,合并禁挪对侧行 …P:idx_ovf#131
- ☠X3全节累充整体效果测不出(万圣$800:合并$400→$800=65%=周年;☠别分层挑有利步骤算增量);🔴11-09定:新投放进累充没意义→新开付费点,增长方向=新外显付费点(预购直购主城皮=寻宝抽奖4.2倍)=F:festival_total_recharge_is_freebie
- ☠X3节日新形式往不同抽奖形式靠,操作/关卡类(挖孔)在X3推不动(用户10-28);11-03深度付费=大富翁模型多套内容堆料=F:x3_gacha_over_operation_forms
- 节日vs普通礼包=折算每美元量对中位数+独占物,别包对包=W:data_analysis_must_check · 补玩法附属活动(累充/每日充值)先照上节日同玩法那份抄数值 …P:idx_ovf#132
- 节日触达=每日节日HUD入口点击率×R级×对比上节日(≈开箱视频触达;非道具变动)=W:data_analysis_must_check …P:idx_ovf#133
- 估工期拆三层:算法/状态/接线=F:cost_estimate_three_layers — 算法能抄≠功能便宜 …P:idx_ovf#135
- 节日排期重排后对照旧开发拆分逐项核孤儿项+依赖查Jira=F:restructure_check_orphan_dev_items
- 排期/开发清单只列玩法级项,界面小改(福箱高亮)不单列顺手改=F:schedule_omit_small_features
- ☠改配置清单里「建议」行没逐条点头不进MR(「一起改了」只管点名项;弹珠头像框返工)=F:suggested_rows_need_explicit_ok
- 删改用户内容先问=F:ask_before_modifying_user_content · 动在途仓库先摊清单=F:confirm_before_touching_inflight_repo …P:idx_ovf#136
- ☠答在途案子现状/出新版前先读入口文档顶部🔒条+`ls -t`产物目录,看板常落后(11-19圣诞问了已定的负责人/漏猜酒杯挪阶段1)=F:check_live_status_before_reporting
- 删文件先出checklist=CLAUDE.md「操作前防线：删文件前先列保留/删除清单」 · 临时文件默认清=F:temp_file_auto_cleanup …P:idx_ovf#138
- CG叙事引擎禁同质化=F:cg_narrative_engine_diversity · 数值感受报告范式=F:numerical_feel_report_paradigm …P:idx_ovf#139
- 教学包必须自包含+去作者化=F:teaching_pack_self_contained · 给+2汇报只留四类核心数=W:data_analysis_must_check …P:idx_ovf#140
- 🔊凡带音轨会放声的视频(CG等)落库前必测响度对齐-20 LUFS,交付标原值→新值=F:video_audio_loudness_check
- 画面和定稿差得多：只报量到的差异，别替用户判断问题在构图还是动作、别给美术开改法（钓鱼3749 11-11 我提缩人物被否，用户要的是改动作）=F:art_gap_report_measure_not_prescribe
- ☠GUI 完成=「实机/离线预览 vs 定稿同位置」并排图+差异清单，不许报「好了/写完/编译0错/已推」=F:gui_done_means_side_by_side(钓鱼3749 11-10 被批)
- ☠做「更高一级」差异别拿现有元素堆料(聊天框/广播/镭射/徽记)，先给2~3个单一质变点子让用户选=F:tier_gap_one_core_not_stacking
- ☠X3折扣券选包口径(11-13):只折有空间的·要折整块折·单次限购不折·按弱周期放券不按天·折扣随额度变大·打包≠用券=F:x3_coupon_discount_selection_rules
## Feedback（配置 / 数据 / 真源）
- ☠临时屏蔽/占位/先留空必登记恢复截止日;禁止改PlayerTitle.Category屏蔽铭牌(0=穿不上)=F:temp_hide_needs_restore_deadline · 机检BG-01/SKIN-01/TITLE-*必带--client
- 活动开几天=iGame后台定,别改GroupSchedule等配置=F:igame_cancel_vs_recall
- ☠道具回收补偿：兑换道具(勋章/打捞币)=1加速/个，抽奖道具(代币/钥匙/铲)=1钻R2100=F:item_recycle_compensation_rule；结束回收不是独立表=ActvOnline.ItemRecycle(第44列;33列是TopResource)
- ☠DebtRecycle扣回一律按当前余额封顶,不许扣成欠账(仅限我方多发;玩家主动退款撤销交易=全额扣成负数)=F:debt_recycle_cap_by_balance
- ☠配置审查必须做数值审查,不能只查关联性(引用/和克隆源一致):现算单价→给出多少→总敞口=F:config_finding_check_referrers_first(万圣勋章多补1.41亿钻)
- ☠client MR前以最后一次改.cs为准再编译一次(AI review只看diff不编译;!4640重构后没编→df11编不过);合并会带回Text孤儿旧行=F:compile_after_last_edit_before_mr
- ☠X3客户端日志别全名调扩展方法(TFW.D.I?.InfoFormat编译不过)→用TFW.D.I?.Log=F:extension_method_needs_using
- ☠用户说「X点开始」=玩家可玩时刻;带预告期活动(远航赛60min)iGame开始要提前,dry-run分开报两个时间=F:igame_cancel_vs_recall
- iGame部署前先查该节日已提单(防旧错单误上)+按合服列表重筛服=F:igame_cancel_vs_recall
- 一轮改BUG每条分支只提一个合集MR,并行agent只交commit由一个agent汇总=F:bugfix_mrs_one_per_branch
- 改sheet提速少返工=F:gsheet_write_rules · 配置前追完整链路=CLAUDE.md「操作前防线：写配置表前先追完整引用链」 …P:idx_ovf#142
- X3诊断前必须重拉tip=F:check_live_status_before_reporting — df一天推3-4次;结论必带commit号
- ☠发布方式拆两项各自查证:服务端Hotfix/部署重启 × 客户端DLC/整包(+MESSAGE_VERSION挡不挡老包) …P:idx_ovf#143
- X3写配置前确认分支=F:x3_branch_check · X3分支策略=F:x3_branch_strategy · ActvOnline.MailID必填=F:x3_actv_mailid_check …P:idx_ovf#144
- 🔑核心指标=ARPC=W:data_analysis_must_check · 模块数据必带付费率=W:data_analysis_must_check …P:idx_ovf#145
- 数据回归先问设计方案=W:data_analysis_must_check · 数据回归方法论=W:data_analysis_must_check§七 …P:idx_ovf#146
- **GSheet**写入铁律全集(兼容性/append顺序/前置清单/安全/追加行别数行数/1011不备份/策划案格式)=F:gsheet_write_rules
- X3外显价位阶梯=KB\产出-数值设计\X3_外显价位阶梯\外显价位阶梯_皮肤方案v0.1_20260924.md — ☠开箱次数两极分布,下沉传说必须同时在5000放私密形态;私密形态开发被至尊判定门阻断 …P:idx_ovf#46
## Feedback（换皮 / 环境 / 脚本坑）
- 搬老玩法先做策划案×代码×需求三方对照=F:legacy_design_doc_drift — 数值认线上表/规则认代码/策划案只读意图 · 换皮巡检报异常前先拉克隆源横比=F:reskin_inspect_compare_source_first — 判据=和克隆源是否1:1
- 借用件换回自家主题先横比同族现役件尺寸=F:borrowed_asset_swap_check_existing_first — 多半零新美术;「配置对但界面错」先查DK注册 …P:idx_ovf#147
- gws角括号传参=F:atomic_write_and_escape_pitfalls · gws读中文后搜索挂=F:atomic_write_and_escape_pitfalls · X3手工启服cwd=R:x3_local_server_truth · 会话级禁令hook=R:session_scoped_ban_hook
- hook路径用正斜杠=F:atomic_write_and_escape_pitfalls · 中文.ps1带BOM=F:atomic_write_and_escape_pitfalls …P:idx_ovf#148
- html_inline不吃JS动态路径=F:atomic_write_and_escape_pitfalls · 写文件截断+Bash吃反斜杠=F:atomic_write_and_escape_pitfalls(☠路径含反斜杠一律raw串,写完必扫)
- 接手在途案子先查分支历史+最新验收交接;定稿当天进KB(D盘过程稿会被自动清)=F:check_live_status_before_reporting
- ☠11-12 Codex只做钓鱼网页+df,不碰dev/master;急事/BUG轮给Claude;钓鱼黑五不上;改口径要同时广播Claude+Codex=F:codex_scope_fishing_web_df_only
- ☠窗口交来的预览/候选/方案 leader 自己验收拍板，不转用户（夜里尤其）=F:leader_no_hands_on
- ☠leader验界面录屏不能只核流程点:每页原尺寸过可读性/居中/进度条状态/对现役标杆(远航赛!5672漏4处被问「你咋验收的」)=F:leader_no_hands_on
- ☠leader转派界面意见=转原话+原截图,别自己收窄/放大范围;歧义靠草图对齐不靠连发更正(远航赛第四轮改口5次被说「沟通这么困难」)=F:leader_no_hands_on
- 盘点节日新内容/算效率=只算纯新玩法系统(优化/换皮/外显不算,力总和后加项都算,带负责人按git作者)=W:data_analysis_must_check
- ☠估产能按并行条线算(11月≈6~7线并行/每周2.4项),别把每项日历天串起来当工时;结论偏多排=F:capacity_parallel_not_serial
- UA素材展示柜(各项目投放视频+CPI/IR/CTR;X3素材在「超哥测试」+X3XMZ)=R:ua_creative_showcase
- 对外发「好形式」展示页=只放好的+改动只列有效果一条+提升标红+基线拉到改动前一期(X3=马戏)=F:form_showcase_format
- 节日返场皮肤阶梯选款=先往期同节日皮(圣诞返圣诞),数据只在同主题内排序=F:x3_skin_theme_player_profile
- 竞品外显图库(demo gamelab-skin-library_c201)例外不内嵌:媒体拆文件+lazy load,封面GIF≤3MiB/≤6s(用户11-19批)=F:gallery_split_assets_exception
- X3 至尊皮=高概念身份+售卖 KV 包装，先出 2~3 方向让用户选=F:x3_skin_theme_player_profile
- 竞品调研wiki/社区规则直接按T1用,别标待验证=F:competitor_evidence_no_pending_label
- ☠出规则方案每个点列全部选项(竞品完整做法原样列一项)再标推荐,别只给筛过的=F:list_all_design_options(续册重复卡漏列Monopoly式)
- ☠接派单先API核MR实时状态+搜KB/CodexEvidence已有验收,前提常过期(!6292已合+Phase2已做)=F:leader_no_hands_on
- ☠别唱衰排期、别提延期/过渡/晚开，一律按时做完=F:leader_no_hands_on
- 用户要跑模拟数值=照钓鱼返还曲线范式(分阶段找超发断档+分档ROI对现役+调整表附代价)=F:numeric_sim_follow_fishing_method
- leader别控制agy,要agy配合写成任务交用户转=F:leader_no_hands_on

- ☠异族语境「原P2」=P2项目原版21127704(28格)，不是X3黑五P2期航海=F:yizu_original_p2_means_p2_project
- 搬运玩法：ROI不动、绕的/没反馈的机制直接删、踩点要有可感知收益=F:gameplay_cut_convoluted_no_feedback
- 节日外显要全新款+照上节日同类件链路做,不上3D=F:x3_skin_theme_player_profile
- ☠别每轮列长串待拍题，有推荐就直接执行只报结果；节日新卡面服装默认原创不复用皮肤=F:decide_and_execute_no_long_menus
