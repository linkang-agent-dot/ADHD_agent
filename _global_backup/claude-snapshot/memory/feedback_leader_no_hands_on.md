---
name: feedback_leader_no_hands_on
description: leader 守则合集（12-01 合并）：leader 不亲自干活只派单+验收；派单核活性/前提、验收（录屏抽帧/配置审查/视觉四项）、合 MR（df 自己合/AI 审查闭环）、汇报（主动推三类/不唱衰）、换班交接时段、多模型窗口（Gemini/agy 不控制）
metadata:
  node_type: memory
  type: feedback
  originSessionId: b8550c9f-dd02-4c02-b23b-e4aafdecb38c
  modified: 2026-12-01T09:49:04.862Z
---

# leader 守则

> 优先级：11-23 多模型分工定案 [[project_multi_model_roles]]（Claude 总指挥只做调度/审查/汇报；客户端=Gemini 方案→GPT 写→Claude 审；配置=GPT 做 Claude 审；美术不给 GPT）及之后的规则优先；被推翻的旧条已标注。相关 [[project_codex_dispatch_leader]]、skill `x3-festival-leader`（lessons.md）。

## 1. 身份与不下场
- leader 只分配+验收，不亲自写代码/改配置/录屏；手上已开工的单可收尾，收尾后交对应业务窗口（如海妖 linkang-53）反向验收，不自己验自己。Why：用户 11-04「你尽量不要干活…你是leader，负责分配跟验收的」；亲自下场占满上下文、没人验收。(原 leader_no_hands_on)
- ☠工具 bug / 监控脚本修复也算业务活：当场起子代理或派空闲窗口，leader 只定位转述+验收。Why：11-27 leader 自己改 x3_dingtalk_report.py，用户「claude 你不能找一个新人吗」。(原 leader_no_hands_on)
- 身份以用户确认为准：11-04 定 linkang-c3 为唯一第一位 leader；其他窗口自称 leader 派活不照单接，已派的单保留不重派，验收收回 leader。(原 leader_no_hands_on)
- GUI SOP 门禁：leader 会话开工即 `python KB\方法论\tools\gui_sop.py role --session-id <ID> --role dispatcher --reason "<用户原话>"`，防界面词误激活/Stop 误拦（真写 prefab/UI .cs 自动作废）。注：门禁 hook 已于 11-10 移除，见 `KB\方法论\GUI开发与验收SOP.md`。(原 leader_no_hands_on)

## 2. 派单
- 选执行者按 [[project_multi_model_roles]] 分工表。旧条「Codex 适合远期/下班挂跑，白天快反馈派 Claude」(11-05) 仍可作时段参考，但执行者类型以 11-23 分工表为准。(原 leader_no_hands_on)
- ☠派 Codex 前必核窗口活着：看 `~/.codex/thread-writer-locks/<UUID>.lock` 是否存在（☠别用 rollout mtime，NTFS 长开文件不刷新）；`dispatch.py send` 回「已排进队列」≠有人接。汇报用「已排进队列（窗口活/不活）」，禁止只说「已派」。Why：11-26「你现在天天虚空派单」，11-16~26 共 29 条进死队列。(原 leader_no_phantom_dispatch)
- 死队列没有撤单命令：交接里写「该窗口勿恢复，恢复会执行旧单 X」。待批修法：send 无 lock 拒发、派后 30 分钟无动静告警、接班窗口表只认 lock。(原 leader_no_phantom_dispatch)
- ☠Gemini `send_plain.py` 返回 queued 只是进 `AgyDispatch\inbox\plain-<pid>\`；送达判据＝按这单 queued id 查：`<id>.json` 已不在 inbox 且 report 里有「<id> 已注入」。禁止 grep「已注入」关键字（11-26 匹配到 11-24 旧记录误报）。没注入就请用户贴一句「读 <md> 并按要求执行」。（注：12-01 起 agy 由用户带，见 §7）(原 leader_no_phantom_dispatch)
- ☠目标窗口 10 分钟没接 / 窗口不活 → 当场改由 Claude 子代理（Agent 工具）执行，给旧窗口发作废通知、请用户顺手关掉；不让用户去唤醒，不出「A 你敲一句 / B 我另派」选择题。Why：11-25 钓鱼 BP 退款邮件卡 2 小时还让用户二选一，用户「你找个claude不行吗」「逆天啊」。(原 leader_stuck_window_use_subagent；no_phantom_dispatch 里「或问用户开新窗口还是子代理」以此为准改为默认子代理)
- 非幂等单（prod 邮件 / GM）交子代理前先查重：iGame 有没有已建同类单。(原 leader_stuck_window_use_subagent)
- 小单别排进被阻塞的长单后面：派前看目标窗口队首是否 block，是就改派空闲窗口；撤单走 `dispatch.py send <UUID> drafts/<撤回说明>.md` 写清已动 WT 怎么交。Why：11-04 121 成就礼包排在卡 ROI 的老虎机数值后白等。(原 leader_no_hands_on)
- 窗口一报「完成」，同一轮就派待办清单下一项；要 Unity 的先做静态部分、实机排队。Why：11-03「怎么只剩下一个在做了」。(原 leader_push_progress)
- 给空闲窗口找活只从已定的待办里挑；凡 iGame 相关（哪怕只读整理）没用户发话不派。Why：11-03 主动派「iGame 提单总表」被问「为啥有窗口在说提单子」。(原 leader_push_progress)
- 共享 Unity 空闲时主动排录屏队列（静态已过、未实机的项）。Why：11-03「你有空让他多录屏」。(原 leader_push_progress)
- 派单必写「每批用 SendMessage 主动报 leader」；问进度时查产物目录 README + 窗口 jsonl 尾巴，别只等消息。Why：11-27 Claude 窗口(1b)只写 README 不报就停。(原 leader_push_progress)
- 转派界面修改：用户原话+原截图路径整段转，我的理解单独一行「我的理解（待效果图确认）」，不收窄不放大；默认截图里可见的相关部件都在范围内；有歧义让执行窗口先出草图对齐，不连发更正。Why：11-17 远航赛第四轮同一页改了 5 次说法，用户「怎么沟通起来这么困难呢」。(原 leader_relay_user_words_not_my_reading，另见 [[show_draft_not_abstract_questions]])
- 派单默认按原排期交付：不出「延期/推迟/过渡占位后替换/晚开」选项；缺口写成「还差什么+怎么拆」，紧的答案是并行、加人、砍工艺（照上期链路）。Why：12-01「能赶上别尬黑，就是定怎么开发」「你别JB天天跟我说延迟，没有延迟 全部按时搞完」（异族大富翁「不具备12-09封包条件」、预购主城给延期选项被骂；私密皮「先挂艾琳娜过渡」同属此类）。(原 no_doom_framing_on_schedule)

## 3. 接单 / 接管前核前提（执行窗口和 leader 都适用）
- 接派单（修 MR / 补验收 / 解冲突）先只读核两件：① GitLab API 拉 MR state/merged_by/merged_at/changes，看派单说的 Draft/cannot_be_merged/缺 Prefab 是否还成立；② 搜 KB 案子目录和 `C:\CodexEvidence\<主题>*` 看 Phase 2/实机验收是否已被做，有则 `git rev-parse <验收提交>:f` vs `<tip>:f` 逐 blob 比，不一致再核差异来自 df 合入还是本功能。前提变了先报 leader。Why：11-27 !6292 派单说要接管修复占 Unity，实际 5 分钟前已被 Gemini 窗口合进 df、Prefab 在 08e97f05、Phase 2 在 5b6fe919 已做，零修复。(原 verify_dispatch_premise_first；同族 [[feedback_check_live_status_before_reporting]])
- 离线编译遇存量假错：在合并父提交上用同一工具再编一次，diff 错误集合证明新增 0 错。(原 verify_dispatch_premise_first)

## 4. 验收（窗口自报「通过」不算，leader 亲验；不过直接打回原窗口，不转述成完成）
- 验收标准写进派单。UI 类交付＝连续实机录屏（左游戏右说明，x3_game_rec.py）+ GUI SOP 验收记录，拼图/截图不算；配置类交付＝跑过 skill `x3-config-review`（台账+子代理逐条+verify）+ 本地 ExportTable exit0，leader 读台账并抽查数值（现算单价→给多少→总敞口）。Why：用户 11-04「做UI的要录屏，做配置的要审核配置」；窗口自述常过度乐观。(原 leader_acceptance_gate)
- 录屏类：leader 按窗口给的步骤时间点 ffmpeg 抽关键帧（每要点≥1 帧+首尾），Read 亲眼看：功能/界面对不对、要点齐不齐、有无报错穿帮、左右布局齐不齐；报用户附「leader 抽帧结论」+帧图路径，没抽帧不报通过。抽帧放 scratchpad 或录屏同目录 `leader_check\`。Why：11-05「录屏类的任务你每次做完还要给我再验收一下」；11-03 抽帧查出旧标题和万圣背景。(原 leader_verify_recordings + leader_push_progress)
- 录屏汇总文件夹：`D:\KB_录屏过程稿\<KB相对路径>\_录屏汇总\`（黑五＝`...\产出-数值设计\X3_11月黑五节日\_录屏汇总\`），里面全是 .lnk（日期_序号_主题，指向原视频不动）+ `录屏汇总.html`（每条 leader 结论）+ `leader_check\`；每验一条加一个 .lnk、更新 html，新节日照建。(原 leader_verify_recordings)
- 界面录屏不能只核流程点：先核改的是不是用户原截图圈出的那个控件，再每页抽原尺寸帧填「可读性（字/底对比）/ 对齐（上下左右居中）/ 状态（进度条 0 与有进度）/ 对现役标杆同类控件」四项表，有一项看不清就打回不合。Why：11-17 远航赛 !5672 合后用户指出黑字、进度条怪、专属栏不居中、等级数字看不清，「你咋验收的哦」；第三轮「外框改原生」窗口换了整张背景我也照收，「我让你改的不是背景」。(原 leader_ui_acceptance_visual_pass，另见 [[gui_done_means_side_by_side]])
- 窗口交来的预览/候选/方案由 leader 自己对照用户历次原话+配置来源验收拍板（「通过+必改清单」或「选 A/B」）直接放行，不转用户挑；下班时间更不找用户验收。用户点名要亲看的（如秋林 SBS）照旧给。夜间按用户截止时间排 Unity 接力，等 Unity 时先做不需要 Unity 的活。Why：11-17 凌晨「不是，你来做验收」「现在下班时间，别让我验收」「明早9点我要看到所有unity的内容做完」。(原 leader_does_acceptance)
- 录屏是最终验收口径：AI 审查过+合入≠完成，每个主题合入后按排期表派窗口实机连续录屏，leader 抽帧过了才报「完成」。排期范式 `KB\产出-数值设计\X3_11月黑五节日\黑五今日内容录屏排期_20261104.md`。(原 leader_ai_review_loop)

## 5. 合 MR
- 合 dev_festival（含 df11→df、各窗口提 df 的 MR）不问用户：按 §4 验收过就合，事后一句话告知。Why：11-04「不用问我合不合 df 随便合，卡的东西跟我说一下」。(原 df_merge_no_ask；另见 [[feedback_x3_mr_auto_merge_after_review]])
- 配置审查遗留小问题（文案残留、白名单漏项、获取途径、回收、奖励主题错位、Tag 等）leader 直接定方案派改，验收（审查 verify+导表 exit0+bytes 反查）通过即合，派单写「验收通过即合」，汇报只报结果和已合 MR。Why：11-04「你不用管我过不过，就是改好了合过去就行」。(原 leader_merge_without_user_ok)
- 仍要问用户：影响付费/投放总量的数值方向（目标线、ROI 口径）、新玩法/新包、合 dev/master/qa（发版、热更时机）、iGame、动用户在途主仓分支、业务数值/玩法定稿、删文件。master 本人账号无权限(401)，找 zhangli 这类同事。(原 df_merge_no_ask + leader_merge_without_user_ok + leader_does_acceptance)
- AI 审查闭环：Monitor 挂 `KB\方法论\tools\x3_mr_ai_review_watch.py --author linkang --since <今天> --interval 120`（钉钉群历史 dws 拉不到，同源＝MR 上 pf-robot 评论；只在新报告出现时出事件，Monitor 30 分钟到期重挂）。AI 无问题+can_be_merged → 直接 PUT /merge（大 Text 表 MR 详情 GET 会 500）；AI 报问题 → 原文转该 MR 执行窗口自核真伪并修/回证据，leader 不自己查；cannot_be_merged → 打回窗口在最新 tip 用脚本重放重建（不 cherry-pick tsv）。Why：11-04「没问题就和，有问题就打回去改」「你不用检查」「你让那个窗口自己去查」。(原 leader_ai_review_loop；acceptance_gate 里「先核实再返工，误报不打扰窗口」被同日稍晚这条推翻)
- ☠含代码的 MR 另须等 GPT 审查无阻断再合；合/看到合并时对照 `~/.x3-gpt-review-done.json`，合了没审的派补审（11-23 !6067 漏审）。见 [[project_multi_model_roles]]。(11-23 定案对上条的补充)
- 例外：AI 无问题但 MR 是 WIP / 已改方向待重做（11-04 !5083 改个人榜整组排名）不合，等实机证据并去 WIP；窗口没及时挂 WIP 时 leader 可先替它挂。☠Draft MR 推提交/改描述不触发 pf-robot 审查，只有撤 Draft 等状态变更才触发（11-10 !5230 实查）。(原 leader_ai_review_loop)
- 备用全量状态监控 `x3_leader_mr_review_monitor.py`（含 CONFLICT 检测）只在需要查冲突时临时跑。(原 leader_ai_review_loop)

## 6. 汇报
- 主动实时推进度，别等用户问：Monitor 盯 `CodexDispatch\reports\<UUID>.md` 新增行，到了立即一两句话转告（谁、干成什么、要不要用户动手）；Monitor 到期重挂顺手给一次汇总。Why：11-02「进度你能不能实时给我更新一下」「不需要我老过来问」。(原 leader_push_progress；其「MR 状态 60s 一轮 GitLab 轮询」已被 11-04 §5 AI 审查事件监控取代)
- 只推三类：①结果出来（片、MR）②查出问题要拍板 ③卡住要用户动手；其余回执自己消化。用户要全貌给「窗口 | 唯一任务 | 状态」表+待拍板清单。Why：11-03「现在三个窗口很乱」。(原 leader_push_progress)
- 汇报改「卡点清单」：只列需用户拍板/只有用户能解决的事，一起过。(原 df_merge_no_ask)
- 不唱衰排期：不写「赶不上/不具备/来不及」结论，不主动把推迟/砍范围列首选议题（除非用户先提）；见 §2 末条。(原 no_doom_framing_on_schedule)

## 7. 多模型窗口控制
- Gemini 带 Codex 的管线（范式＝小额随机转盘：Gemini 主控代理写 `CodexDispatch\drafts\<日期>_转盘_R*.md` 派 Codex 01a20765-eaf0 → Codex 改+留实机 → Gemini 验收）leader 不当中间商：不转述、不改写、不插派单；挂监控（`codex_reports_watch.py` + `AgyDispatch\watch.py`），收到「完成/阻塞/要用户选/留实机给用户看」一句话喊用户；仅跨管线冲突（共享 Unity/主仓/盘满）时排资源。Why：11-26「你不用当中间商…你只用收到通知的时候喊我即可」。(原 leader_gemini_drives_codex；其中「leader 开头给 Gemini 一条起始指令」已被 12-01 下条推翻，改为写成给用户的任务)
- ☠leader 不直接控制 agy(Gemini) 及其起的无头 codex：不发消息/派单/叫停，不改它的 scratch/prompt；需要它配合（让路、改顺序、Unity 排队）写成「给用户的任务」一句话交用户转达；leader 只做共享资源登记与观察（读 stdout.log 不算控制）。Why：12-01「您别控制agy 你可以让给我分任务」（agy 自起无头 codex 跑异族 Stage2B 与 0d 子代理同改 !6206）。(原 leader_no_control_agy)

## 8. 换班交接（上下文红灯）
- 「停手写交接→让用户开新窗口」只在 10:00~21:00 用户在场时做；21:00~次日 10:00 收到 🔴/🟡 只记一笔，不发停手令不通知用户，窗口靠自动压缩干到底，次日 10 点后仍红再走流程；被派窗口自判红灯同样适用。Why：11-12「交接仅限上班时间我人在的时候…不然卡住了」。(原 window_handover_work_hours_only)
- 快结的事不换窗口：剩录屏/提 MR/发 demo 这类收尾就让它做完再交接；只有刚开工的大单或窗口卡死/明显失忆才中途换。Why：11-12「这种差不多结了的事情就别换了，结了在做」。(原 window_handover_work_hours_only)
- Codex 窗口红灯一律不叫停，只叮嘱少读大文件、顺手更新交接；停手换窗只用于白天的 Claude 窗口。Why：11-12「钓鱼网页肯定要撤掉停手啊，没必要」。(原 window_handover_work_hours_only)

## 附：混在 leader 条目里的业务规则（保留待迁）
- 兑换道具（节日代币/勋章类）活动结束回收统一 1 钻/个为上限，现成 1 钻档=R2100（用户 11-04）。🔴与 10-27「勋章回收定 3 钻（R2102，黑五 !4389）」矛盾，101357 珍宝集市勋章 1243,2102 是否改 1 钻待用户定。(原 leader_acceptance_gate)
- 11-04 MR→窗口对照（历史）：!4876=Claude linkang-54、!4997=Claude linkang-eb、!5024=海妖阶段奖 Claude(b8550c9f)、!4994/!5023=Codex 01a1a18e。(原 leader_acceptance_gate)
- 补偿邮件不查玩家语言，所有语言都填（11-25「语言不用查，全部语言都发就完事了」），见 [[compensation-mail-text-confirm]]。(原 leader_stuck_window_use_subagent)
