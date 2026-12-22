# 黑五集卡册续册：待审交接入口

> **🔒11-23 15:49 现状（最新，覆盖下文所有 MR/SHA 状态）**：用户三轮亲测通过（全清+返星+R1/R2/R3按钮+新文案）→ !5957 推到 `50f707bdb89`（功能 commit `1cfba2e7e9f` + 合最新 origin/master；冲突仅导表生成物取WT导表产物；丢行0/值级0/i18n空覆盖0；服务端0错、Tests 30/30、客户端0错），MR 描述已重写为全清口径，close+reopen 触发 AI 审查中，can_be_merged。df !5948 未跟进。**上线链**：zhangli 审合 → 开关0部署服务端重启 → 客户端 DLC 覆盖核验 → 另批 PrestigeOpen=1（配置MR+导表）。共享 Unity 现场叠了 2 服务端源+bin Hotfix+i18n+界面，待用户说「可以还原」。
> **上线清单（11-23 给用户）**：前置①🔒11-23 用户改定**走 dev、先不进 master**：新 MR [!6067](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6067)（feature/cardbook-prestige-dev-20261123 → dev，`8d0fabc0c8c`，从 !5957 `986b847ea6d` 功能 diff `git apply --3way` 搬入，29 源文件干净应用；WT 导表 exit0；对 origin/dev 零丢行；服务端0错/Tests 30/30/客户端0错；日志 `D:\X3PrestigeMerge_Handbook_20261120\dev-port-1123\`）。master !5957 已关（留言指向 !6067）；df !5948 仍开着待定。!6067 AI 905569 重报返还/页奖/整本奖失败面 → `ed36d3850f6` 改为**发放失败当帧回滚**（返还失败恢复卡数/页计数/轮次/领奖标记并返回错误码；页奖撤回计数；整本奖撤回已领与 completedBookRounds），回复 note 905606（原文 `D:\X3PrestigeMerge_Handbook_20261120\dev-port-1123\ai-reply-905569.md`），重审中；推翻此前「不改、与原生一致」的立场＝新MR审查无上下文会反复报，回滚成本低。17:07 AI 905607 ⚠️「新端进R2后回退旧DLC按续轮发奖」→ 列已知风险、靠「DLC覆盖后开开关」管控、不加版本隔离（旧端发不出续册请求、发的是正规续轮奖不多发），回复 note 905689；dev 前进10提交已重合（生成物冲突WT导表覆盖，丢行0/值级0），推 `18e9d3b546d`，can_be_merged；17:13 AI 对 `18e9d3b` 「✅ 无问题」（note 905691）→ 待 zhangli 合（leader 会等 GPT 审查无阻断后交用户/zhangli）。17:3x 用户「可以还原」→ 共享 Unity/本地服已全部还原交 leader 排 Codex（回执 `D:\X3PrestigeMerge_Handbook_20261120\selftest-1123\还原回执_20261123.json`）②全清后续轮价值账重算、奖励调否③节日时间窗（W3 11-30~12-06，DLC 截止 11-26；鉴赏星随节日清空）。步骤：1 zhangli 合 → 2 开关0服务端部署重启（CSShared 进主程序集）→ 3 DLC 覆盖（x3_dlc_has_fix.py 核）→ 4 beta 临时开开关冒烟三轮 → 5 配置MR PrestigeOpen=1 按服开 → 6 盯日志 refund/precheck 告警与投诉。铁律：DLC 覆盖前不开开关（旧确认框文案「消耗1张」与全清不符）。
> 15:59 AI 审查 905477 两条：①返还失败只记日志→已修 `986b847ea6d`（清卡前用同批道具 CheckStorageContainEnoughForList 预检，不过则拒绝续册不清卡；否决持久化待发队列=预检已覆盖唯一失败面且与 DoRecycleCard 同口径）②续轮页/册奖忽略 EndowReward 返回值→不改（与原生首轮 DoGetCardCategoryReward/DoGetCardBookReward 同模式、奖励ID续册前已校验；要改应卡册整体另立单）。回复 note 905490。16:0x 重审对 `986b847` 只报1条：`TryStartRound` 的 `!book.canReward` 与 `IsBookRewarded` 矛盾=**误报**（服务端 Data.canReward=已领，仅下发客户端时取反 ShopCardGalleryMeta.cs:81/290/297；三轮实机通过），回复 note 905506（原文 `ai-reply-canReward_20261123.md`），不改代码，can_be_merged。回复原文=`续册开发_20261120\ai-reply-905477_20261123.md`。

> **🔒11-23 15:00 规则改定（超哥口径，用户拍板，覆盖下文「每种扣1、余卡结转」）**：开启续册=本册卡**全部清零**，重复卡（每种多于1张的部分）按手动「藏品回收」同口径自动返还回收道具（CardRecycleCoin.GetItemId，黑五册=230015金秋鉴赏星；单价=CardGallary.Recycle，3★1/4★5/5★20/6★50），走 HandleEndowItemDatas 弹通用获得窗，reason=card_gallary_recycle。先例=Monopoly GO Prestige（集齐清空+重复卡价值换星）。
> 决策记录（重复卡处理）：选 C「全清+自动返回收道具」；否决 A 扣1留余卡（续轮补齐成本过低，18:23价值账放大风险）、B 全清不返（重复卡白丢）、D 全清+提示手动回收（忘回收吃亏）、E 打折返（无业务诉求）。复盘：首版只给了 B/A，漏列竞品完整做法 C → 用户「这些选项应该都给我列出来」。
> 实现（master WT 未提交）：CSShared `CardBookPrestigeState.TryStartRound(..., surplus)` 清零并回报重复数；服务端 `ShopCardGalleryMeta.Prestige.cs:RefundPrestigeSurplus` 返还；确认框 `TXT_CardBook_Prestige_Confirm` 16语种改为「全部收回、重复卡返回收币」。服务端0错、Tests 30/30、客户端离线0错、WT导表 exit0（日志 `D:\X3PrestigeMerge_Handbook_20261120\fullclear-1123\`）。**实机与价值账重算未做**。按钮：修了缩放基准BUG（须乘原生0.8），agy评审建议 (0,-152)/0.72/44号，与用户「字大点」冲突，推荐 (0,-152)/0.72/50号 待用户定；证据=`实机验收\自测_20261123\agy-review\`、`scale-fixed-three-states.png`。15:2x 用户报 R1「开启续册」原生位(-150,-109)压头像框 → 续册册（PrestigeLimit>1）所有状态统一 (0,-128)+原生×0.8+62号，推翻上文「R1有家具不动原生」；图=`实机验收\自测_20261123\r1-button-centered.png`。换皮注意：确认框文案改动走 `tools\edit_prestige_confirm_text.py` 同法（按列名断言再替换）。

> **🔒11-23 用户定：只交一个 master MR（!5957），用户自测改由 Claude 代做。** 自测记录与证据=`D:\X3PrestigeMerge_Handbook_20261120\selftest-1123\README.md`。结论：三轮数据正确、11-20 补丁实机通过；另修两处界面（领奖按钮被缩成 18 号小字→按按钮宽缩回原生 40 号；续轮资源格时按钮压住 ×64/×26→挪到进度条位 (0,-128)），master commit `f977d7d2a4c`。master 冲突已由合 origin/master 解决（`8165d2d02d1`）。df !5948 未跟进（用户只要 master）。共享 Unity 现场未还原，等用户点头。12:34 AI 对 `f977d7d` 「✅ 无问题」，!5957 can_be_merged，待 zhangli/用户合；合后仍是服务端部署重启 × 客户端 DLC，正式开关另批。
> 决策（11-23 界面）：续轮纯资源行时按钮放 (0,-128) 进度条位=方案B；否决「只水平居中(0,-109)」（会压住全部4个数量）与「保持原生 x=-150」（压 ×64/×26）；否决「原位只缩小按钮」（用户11-23问：数量在格子底边、与按钮是上下重叠，缩宽无效，等比缩要≈0.5 才露出，可选=B位再缩0.8）；13:55 用户定「挪了再缩小、字大点」→资源行按钮 scale0.8+字号56（视觉≈45），QA32862 实机四数量全露，已交用户亲测，**通过前未提交 master**（图=`实机验收\自测_20261123\scale08-*.png`）；用户报「领取奖励没弹窗」=测试搭建造成的假象：脚本连发60+领奖请求后弹窗队列积压，R2弹窗排在第69位，奖励已到账，非代码问题；真根因=新号未过开场检疫(CompletedPlayerCreated=false)扣住全部弹窗，造号须先 gmquarantineskipall，QA32867 已按此重造；现有录屏均为11-20、显示的是修前按钮，修后未录屏；R1 有家具不动原生。证据与工具归档=`实机验收\自测_20261123\`（D 盘 selftest-1123 为过程稿）。

> **11-23 11:4x 复验（覆盖下文「两MR Ready/mergeable」）**：!5948/!5957 现均 `cannot_be_merged`。冲突只在 ProtoGen 导出产物（i18n `*.bytes`、`AllTableDataMd5.txt`，df 另有 `Reward.bytes`）；tsv 由 tsv3way 自动合并，GID 826182~826188 / 行号 98600100~110 无撞号，代码文件与目标零重叠，df 的 `TXT_ActvOnline_ActvDesc_106902` 合并后取 df 新文案（MR 侧=base）。最新 SHA `ddfd0b9`/`e698ab1` 无 AI 审查；字体/标题补丁仍未实机。11-21 14:56 自测现场只登录、日志无 1081002/续册请求＝自测实际未做。**修法**：本 WT 合目标→生成物取目标侧→本地 `ExportTable.py` exit0→push（触发 AI 重审），待用户点头。**不碰现场的冲突复查命令**：`git -C C:\x3-project merge-tree --write-tree --name-only origin/<目标> origin/<源分支>`（exit1+文件列表=有冲突，只写对象不动工作区）。

> **当前现场（17:32最新用户指令）**：已重新叠回17:04的23文件快照供用户亲测，私有开关1、正式0；Unity Edit编译完成，本地Game/Map已起，未Play/未登录。归属=“用户(linkang) 自测·续册”，**用户说“可以还原”前不还原、不操作现场**。[10行测试说明](D:/X3PrestigeMerge_Handbook_20261120/user-selftest/用户测试说明.md) / [当前接管回执](D:/X3PrestigeMerge_Handbook_20261120/user-selftest/用户接管回执.json)。下文“还原交回”均为上一轮历史；本轮后续还原只用user-selftest新基线。

19:06用户定：**自选宝箱自动弹窗保持原样**，仅保留已领取居中/原生字体及标题修复。撤回后重新编译0错，已推!5948 `ddfd0b93900`、!5957 `e698ab1660d`；弹窗经理与反馈前整文件字节一致。用户自测环境已就绪且旧现场保留，尚未叠字体补丁；改后实机仍待交还。[现行口径与证据](领取态与宝箱弹窗_离线修复_20261120.md)。

18:33前版反馈补丁（弹窗修改已由19:06定案撤回）：[领取态居中/标题保留与自选宝箱一次提示](领取态与宝箱弹窗_离线修复_20261120.md)。已推原!5948 `ddc90a8a08c`、!5957 `f4838ed5c6a`，两WT离线编译0错/12项逻辑检查通过；**本补丁GUI实机及改后同位置截图待用户交还现场，不沿用旧片判通过**。用户现场仍旧23文件，未叠新补丁。

18:26奖励显示排查：[时间戳、截图与配置对照](奖励显示不全_定位报告_20261120.md)。旧片08:45整本4/4，酒/信物/券为章节页奖；旧片未逐章展示全部页奖，当前只读定位，等待确认是要全轮汇总还是具体格子漏项，未改现场或源码。

18:23用户确认BP续轮不重置。[重新集齐价值账](重新集齐价值账_20261120.md)：R2/R3每轮已估值$594.38，另4自选券和期望0.9秘币未估值；首轮免费$297.19加外显等未估值、首轮BP额外$452.83加少量秘币未估值。保留余卡使续轮新增成本下降，条件模型名义增量ROI明显放大；这是风险评估，不代表已允许改奖或开线上开关。所有读取在本人WT/GSheet完成，不操作用户现场。

受众关心：功能是否已验、两个MR当前状态、上线还缺什么。

**现行字体/标题两文件补丁已推，弹窗变更已按19:06定案撤回；两个MR均Ready且回读无冲突；新补丁GUI待用户交还现场后实机。原AI/旧片只适用于原SHA：master旧AI“无问题”，df旧AI回调问题已回复误报证据。当前共享Unity归用户亲测、保持旧快照，不还原。正式开关0，未合入、未部署、未启用。**

| 目标 | MR | 远端与本地已核一致的源commit | 接管 |
|---|---|---|---|
| dev_festival | [!5948](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5948) | `ddfd0b9390049d9af04030f851089dee27f772f9` | leader复核；新增补丁GUI待补验，需审新diff |
| master | [!5957](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5957) | `e698ab1660d31fb4cacd17ee91f87baa2d4f60d6` | reviewer=zhangli(ID1518)；新增补丁GUI待补验，需审新diff |

旧SHA的AI记录：[df报告904305](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5948#note_904305) / [master无问题904306](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5957#note_904306)。df报告误把CreateEntityCallback当裸Hotfix委托；[源码与实机日志回复904318](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5948#note_904318)已回读确认，待leader复核。它们不是18:33新补丁的审查或GUI验收结论。

框架事实：CreateEntityCallback返回常驻EntityCallbackAction包装，EntityModule.OnReloading统一RedirectEntityCallback，将包装内委托改绑新组件/同签名方法，ExpireQueue<int>本身也是常驻类型。本轮实际热更日志828托管回调重定向、reload[1] success；未单独反射该一条委托。拒绝盲加PreReload销毁：现OnReload按重载表条件重建，单加销毁会在纯代码热更时丢定时器。准确源码行号和日志SHA在[误报证据](D:/X3PrestigeMerge_Handbook_20261120/ready-runtime-2010/ai-callback-evidence.json)。无代码变更，原编译/录屏源SHA仍成立。

## 已定玩法与实现

黑五册1081002，总3轮含首轮；R2=R3同2R养成，无任何外显。六页合计酒4/信物2/自选券4；整本蓝64/紫26/橙18/1h加速4。六页GID826182～826187，整本826188。所有正式PrestigeOpen=0、最大轮数3。

主动确认后每种卡扣1，余卡结转；券/回收币/未开包保留，原限时券不延长。首次卡奖、BP、荣誉不重置。无轮次旧档=R1，已集齐玩家不自动清档。DB轮次/历史/截止新增，旧网络proto、旧字段号、MESSAGE_VERSION不变，复用现有互斥负值编码加expectedRound；旧客户端不发续册语义就不会扣卡。同星独立抽原API保持。

过期沿原AO106911/OpenReq截止清新增轮次，恢复首轮已领防重；AO106113为页签入口。服务端持久化canReward=true是已领，客户端DTO临时取反，不能按客户端含义把过期true改false。旧AI误报证据[903536](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5948#note_903536)。

## 新鲜验证与视频

[本轮连续实机MP4](D:/X3PrestigeMerge_Handbook_20261120/ready-runtime-2010/集卡册续册_三轮与关闭开关_连续实机_边界标注版.mp4)；[逐项数据与视频台账](D:/X3PrestigeMerge_Handbook_20261120/ready-runtime-2010/README.md)；[最终还原回执](D:/X3PrestigeMerge_Handbook_20261120/ready-runtime-2010/最终还原回执.json)。新QA32842，本地3080；MVID c3bf312a-7ed9-4e29-a778-86016212f163，25文件最小叠加，六个UI/prefab与交付源码一致。

实际R1→R2→R3：首卡5→4→3、其他每卡扣1；R2/R3七项真实净增完全一致；首次54/BP0、原券/币/未开包保留；确认原文与四资源/1h×4完整可读；第3轮不出现第4轮入口，重放请求无多发/多扣。本地开关1→0后服务端/客户端回读0，已续R3档和已领奖保留，册页无遮挡、无续册入口，重放仍无副作用。

358.167秒、7938连续原帧/22.2fps，左游戏右步骤，最终边界标注版自看及全片解码0；GUI finish/complete通过。22.9秒确认、46.3秒R2四资源、64.2秒R2到账、103.8秒续R3、105.5秒R3四资源、125秒R3到账、130秒上限、188秒关闭后存档、323.1秒无遮挡关闭页。233.7～323.1秒附加换号尝试复用同号且出现独立检疫开场，橙色标“不计验收”；不拿它当首轮关闭态新号通过。

首轮关闭态数据/实际断线重连引用前轮同核心源码完整证据（`D:/X3PrestigeCarryoverRuntime_20261120`，旧「扣1余卡结转」规则证据，已废弃；11-23 集卡册侧确认可删，待用户批准后由清理窗口删除，删前仍在），本片没有新跑；旧DLC二进制、已购BP、自然到期仍未新鲜实机。另保留[原书架/手册626秒合流回归](D:/X3PrestigeMerge_Handbook_20261120/runtime/集卡册续册_合流交叉点补验_阶段标注版.mp4)，普通背景与RewardsFollow共存、首卡详情和章奖绑定通过。

## 合流、离线检查与还原

两分支真3-way吸收df249ce08c与master1cf97a72；最终17行手册prefab绑定保留，旧OnLoad3行未恢复，海域KeepOriginalUI保留。两WT官方ExportTable exit0、客户端/服务端0错、各30/30测试、双向零丢行/值错0/未改行真变0/16语种无丢key。master四条目标新文案仅补9空尾列的软告警已逐格核实；全局452组键存量与目标blob相同，新增0。日志在D总目录df及master-refresh-1933/master。

20:46复查master已推进d479c051（英雄俱乐部预览按需下载+主城造型，94文件），与本功能变更路径交集0；两MR仍mergeable。未声称这94文件已并入源分支，也未为无交叉内容重跑全部导表；[目标增量证明](D:/X3PrestigeMerge_Handbook_20261120/ready-runtime-2010/latest-master-target-delta.json)。

共享主仓9748项字节、HEAD/index/status、8016偏好、Boot和原MVID93900a16全部恢复；133个现有文件还原，8个临时新增叠加文件保留D。Game/Map恢复原DLL并按原cmd/cwd重启、Center未动；最终九项true，owner=leader。Unity 已还原交回。

## 发布和换册接管

当前精确SHA生效检查=**服务端部署重启 × 客户端DLC**。新增配置列及CSShared模型进入服务端主程序集，不能只热更Hotfix；网络消息版本未变。开关0状态部署→DLC覆盖并核验→用户另批服务端开关/服范围。df由leader合、master由zhangli审/合，本窗不自行合入部署。

换册骨架：DB轮次+expectedRound防重、局部扣1、首次/BP保留、到期防重；换皮字段：Book/AO/截止、六页与整本GID、轮数/数值/包装。先核卡/组不跨册共享；表现KeepOriginalUI与奖励轮次分开，手册使用prefab最终引用。详见[开发方案](../续册开发方案_20261120.md)、[数值定案](../黑五续册2_3轮数值建议_20261120.md)、[资源映射](定案_1345/资源配置映射.json)。

本README为唯一入口；旧录屏/旧“扣全副本”阶段只留历史，不能顶替当前余卡规则证据。旧入口已保留到本轮entry-before-ready。
