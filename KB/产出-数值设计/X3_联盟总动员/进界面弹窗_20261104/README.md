# 远航赛进界面弹窗（领奖 / 推荐任务）· 11-04

**需求（用户 11-04）**：开赛满 2 天、个人积分未到 500（通行证 10 级）→ 进主界面弹推荐任务（直接接取 / 前往任务栏位）；有已完成未领的任务 → 进主界面弹领奖窗直接领。另：普通通行证送 5 次、船长送 10 次。

## 改了什么（客户端 WT `C:\x3p-wt-regatta-ui`，分支 `feature/regatta-prompt-popups-20261104`，基于 origin/master，未提交）
- `UIActvGuildRegatta.cs`：OnShown 已报名时 `ShowEnterPrompt()`。领奖优先；推荐每期每次登录一次。门槛 `RECOMMEND_SCORE=500`、`sRecommendAfter=2 天`（非 const：录屏时反射调 0）。
- 推荐规则 `PickRecommendTask`：可接槽里**优先活跃类**（ContentClass=1，11-04 实机曾推成「买 $9.99 礼包」后加），再时限最短、同时限积分高。
- `UIActvGuildRegattaBoard.cs`：`PendingSelect`（打开即选中槽）+ `IsAvailable`（与格子「可接取」同判定）。
- `GuildRegattaUtils.GetMaxTimes`：passLevel≥2（船长）×2 送次数（共享代码，服务端要一起部署才生效）。
- 弹窗复用现役 `UIConfirmPopup`（任务板「放弃」同款），不新增 prefab。
- 文案 5 key（配置 WT `C:\x3p-wt-regatta-tier` Text__Text.tsv，16 语）：`TXT_GuildRegatta_ClaimPromptTitle/ClaimPromptDesc/GoSlot/RecommendTitle/RecommendDesc`；按钮复用 `TXT_GuildRegatta_Accept/Claim`。中文数字两侧不留空格（Unity 在空格处折行）。

## 验收
- 录屏（FINAL 候选，待用户看）：`D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\进界面弹窗_20261104\远航赛_进界面弹窗_20261104.mp4`（59s，左游戏右说明）
- 截图 `shots\`、过程日志 `rec_log.txt`、证据台账 `gui-evidence.json`（finish 通过）、编译记录 `build_compile.log`
- 复跑：本地服喂测试配置（预告期 1 分钟）→ `drv.py`（info/join/after/open/top/click）→ `rec_popups.py`；临时喂配置/还原工具 `regatta_local_feed.py`（本目录；ST/BK 路径按需改）（录完已 restore，主仓 3 个 .cs 与 4 份 ProtoGen 逐字节还原，测试实例已 GMRemove）。

## 没做 / 待定
- 服务端：船长×2 次数需服务端同代码部署；「加成激活后补算之前任务」服务端未做。
- 提交 / MR 待用户确认。

## 11-04 下午：提 dev_festival（用户经 leader 转达「验证一轮没问题提 MR 到 df」）
- 配置 WT `C:\x3p-wt-regatta-df-cfg-20261104` 分支 `feature/regatta-tier-popups-df-20261104`（基 origin/dev_festival eb270c1f2f1），本地 commit 91439da94ec 未推；5 表 master/df 同 blob 直接整表搬，Text 只插 5 行。ExportTable exit0（`export_df_20261104.log`）。
- 配置审查台账 `KB\_自动流水\配置审查\20261104_1444\`（AO 109401，379 条）。
- 客户端 WT `C:\x3p-wt-regatta-df-ui-20261104` 分支 `feature/regatta-prompt-popups-df-20261104`（未提交）。离线编译：`D:\X3_regatta_popups_offline_20261104\result.json`（df e56ed466978，base/mine 均 0 错）。
  - 做法（主仓被占、不碰 Unity 时）：主仓 `Library\Bee\artifacts\1900b0aE.dag\GameMainLogic.rsp` 只取参数/引用；源码 = `git archive origin/<分支> client/Assets/Scripts` 全量（排除 SharedMapLibs/Triangle 两个 asmdef 目录和 `~` 结尾目录），别用 rsp 的源码列表（那是主仓当前叠加状态）；`/additionalfile`、`-out` 路径改绝对；PowerShell 跑（Git Bash 会把 `/nostdlib` 改成路径）。脚本 `offline_compile_mkrsp.py`（第一版，按 rsp 列表，后来改成全量见上）。
  - 坑：主仓 Library 的 Unity.AI.Navigation dll 比 df 旧（缺 UpdateNavMeshSync）→ 用 df `Packages/com.unity.ai.navigation@1.1.5` 按其 rsp 重编再引用。先编「不含改动的 base」对照，环境错两边同时出现就不是自己的。
- 待：共享 Unity 排队第 2 → 实机录屏 → 两个 MR 目标 dev_festival → 报 leader。审查发现的既有问题：远航赛 MailID 空 + 无结束补发（非本次改动，交用户定）。
- 审查结果（15:20）：verify ✅ 通过115/不通过11/不适用253；复核改判 3 条误报（船长×2 在客户端WT、两分支同 df、导表提交后重跑 exit0 `export_df_20261104_after_commit.log`）。11 条属实但都是既有问题，去重 5 个交用户定：①结束不补发未领通行证/节点奖（MailID 空+无补发代码）②联盟榜邮件模板 1000053 是宝山龟的，参数错位 ③ActvDesc_109401 只 3 语 ④同分联盟按战力排非先到先得 ⑤通行证退款不回收付费轨。另：Node.PersonalMin 未随缩放（青铜末两档要 1200=满通行证），待用户定；坑已写 must-check.md。

## 11-04 晚：用户定修 1/2/3 + 查合服（经 leader）
- 决策：①结束补发未领通行证/节点奖 ②联盟榜邮件换专用模板 ③活动描述补 16 语——修；④同分排序 ⑤退款回收——不动；PersonalMin 未表态不动（→ 11-04 18:00 用户经 leader linkang-c3 定：跟档位按比例缩，已做，见末节）。
- 配置提交 9dc4266a374：新模板 MailTemplate 1000062（「您的公会在{0}中获得了{1}积分，位于组内第{2}名」，对齐 UnionActivityMeta.GuildRegatta.cs 传参 [活动名,积分,名次]；名次是组内名次）+ Title/Content 16 语；9301.UnionRankMail 1000053→1000062；ActvDesc_109401 补 13 语；ActvOnline 109401 MailID=101109。导表 exit0（export_df_20261104_v2.log）。
- 代码（df 代码 WT，未提交）：ActivityGuildRegattaCondition.ProcessActivityUnclaimedRewards 接管 → ActivityMeta.GuildRegatta.cs GetUnclaimedGuildRegattaRewardIds（与两个领奖 Req 同源判定，就地写 claimedNodes/claimedPass 防重发）→ SendActivityRewardMail(MailID 101109)。为什么要接管：通用兜底只认 GetReward/finishSubItems，远航赛两者都空。时机：MailID>0 时活动 endTime 就结算补发（ActivityMeta.cs:2002 settleIDs），展示期手动领被邮件替代。
- 离线编译：客户端 GameMainLogic 0 错（compile_mine2.log）；服务端 `dotnet build GameServer.Hotfix` 0 错（WT 根 build_server_gamehotfix.log）。WT 编服务端要先建 junction（MakeLink.py 要管理员建 symlink 会失败，改 PowerShell `New-Item -ItemType Junction` 按 MakeLink 映射建）并把映射目标目录加进 sparse。
- 合服排查（子代理只读 + 我验了关键 commit）：df 缺 master 的 !4726(8c5b585251a)/!4738(3d1da179e97)；跨部署单合服两类风险；shield 对跨服活动不生效。清单已报 leader，要不要合进 df 待用户定。
- 二轮配置审查台账 `KB\_自动流水\配置审查\20261104_1556\`（380 条）在跑。MR 拆法：配置一个 + 代码（客户端+服务端）一个，都提 dev_festival，必须一起发布。
- 教训：配置里有依赖代码的改动（如 MailID 配合补发代码）时，审查前先把代码分支本地提交，子代理才能 git show 到；否则会判「代码未提交」。代码提交 2733646376d（feature/regatta-prompt-popups-df-20261104）。
- 二轮审查(20261104_1556)附带发现：黑五至尊皮 104703 AdvanceCost 仍引 82037(已被远航赛头衔「远航之星」占用；月神·璀璨冠已改号 82043)，df/dev/master 三分支同；已报 leader 交用户定，未改。另：远航通行证 939101-3 不在任何累充白名单(既有)。
- 11-04 18:02 决策（用户经 leader linkang-c3）：PersonalMin 按各段通行证满级缩放比例缩（青铜 1200/4400 … 传说 2200/5900，取整 50），提交 b62ac34a375；青铜末两档 1200→350，各段最高档占满级 25%~29%（原 25%~28%）。104703→dev 不用单独提：dev 已合 dev_festival（533ae263342）带上 82043。

## 11-04 晚 收口：MR（目标 dev_festival，须同合）
- 配置 **!5077**（feature/regatta-tier-popups-df-v2-20261104，a815397e31e，基于最新 df 按行重放；替代已关的 !5074）；代码 **!5075**（feature/regatta-prompt-popups-df-20261104，2733646376d）。另：!5052 黑五 104703 已合；!5054 合服修复已合；dev 已随 df 合并带上 82043。
- 实机复验录屏 `D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\进界面弹窗_20261104\df复验_20261104\`（v1 被礼包推送遮挡已废弃）；还原证据 `D:\X3_regatta_popups_live_20261104\`（live_feed.py backup/code/bytes/hotfix/restore/check）；审查台账 20261104_1807 verify ✅。
- 坑（下次照做）：
  1. 本地 GM `GMDeployAsArkByCfgId <cfg> <时长> <sid>` 时长单位是**分钟**（720=12 小时）。
  2. 录屏时游戏会排队推礼包弹窗（UIPackCommonPop/UIBlackGoldSkinPack/UIMemoryCardTierPack/UIPackFirst…）挡画面 ⇒ 每步前循环清到空（rec_df.py `clear_push`，UILayer 不是 enum，要列 Scene/Window/Overlying/Warning/Guide）。
  3. 邮件详情别模拟点列表项（EventTriggerListener 点不开），直接 `WndMgr.ShowAsSub(typeof(UIMail),typeof(UIMailDetail),new UIMailDetailData{MailBrief=TgsHelper.Instance.GetMailBriefs(box)[id]})`。
  4. 结束补发判活动结束别看客户端 actvFinish（不刷新），看服务端日志 `GuildRegatta unclaimed reissue`。
  5. 功能分支落后 df 上千提交时 GitLab 可能判冲突而本地 merge-tree 干净；**别在 sparse WT 里 merge df**（tsv 驱动把无关行回退成旧值、gdconfig 外文件也被带歪），改为从最新 df 新开分支按行重放 + 新 MR。
  6. sparse WT（只 gdconfig）导表遇纪念卡 DK 校验失败 = 校验回落读主仓旧 client；sparse 加 `/client/Assets/Editor/Config/DisplayKey/` 即可。
- 11-04 晚：!5077/!5075 已由 leader 合入 df（83eebbf3195 / 69a21d9b832）。个人榜邮件：代码=**公会内排名**（Center 每盟一张个人榜，10-16 用户定），1000018 是 91 榜共用不能改 ⇒ 新模板 1000063「公会内第{2}名」+ RankCfg 2093 改名/2094 补 3 key，MR **!5083**（8d786c91e2c）。待用户定：游戏内 RankRewardHintPersonal / RankRewardMyPersonal 两条文案仍写「组内」。坑：gitlab_mr create 回 500 时 MR 可能已建（再建报 409 带号），先 show 再 update 描述。
- 11-04 22:30 !5083 组榜补录：录屏 `D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\进界面弹窗_20261104\组榜_20261104\远航赛个人榜组榜_同组同榜与结算邮件_20261104.mp4`（同组 3 公会成员同榜 + GM 立即结算）；Center 日志按组只发一次、3 封 1000063（`server_evidence_group_rank_20261104.log`）。未拍到：1000063 进本地客户端邮箱（Center 时间比 Game 超前约 2.6h，疑被邮件服务过滤，未验证）。Draft 待 leader 定。
- 坑：离线机器人加组榜分——主仓旧版无 GMGuildRegattaRankPersonal，玩家侧 AddPersonalScore 对离线成员拿不到组号 ⇒ `rank_write.py` 走服务端 REPL 反射调 RankMeta（只对已加载进内存的玩家有效，先 `!gm @uid <任意GM>` 让其加载）；REPL 多语句别加 `!dump`；读公会成员 `ServerUnion.MembersMeta` 要反射取 Members。

- 11-05：leader 验收通过组榜补录，!5083 已去 Draft（sha ae6a6e08888 不变），MR 描述写明「实机只验 Center 侧；客户端邮件正文未核，交 QA 在 dev/beta 复核」。
- 11-05：!5083 合并接口 500 卡死 → !5113（同提交）与 df 冲突（仅 Text__Text.tsv，GitLab 无 tsv 合并驱动）→ 在 df b85739b275a 上用 `D:\X3_regatta_rankgroup_live_20261104\replay_text_v3.py` 按 key 重放建 **!5122**（a8be443801d），已合 df（9841f7b54b5）。钉钉 AI 审查「OnDeleted 删组榜」证为误报（!5113 note 883189）。FINAL。
