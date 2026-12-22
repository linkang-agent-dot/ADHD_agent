# 集卡册续册：现役开发交付入口（11-20定案）

受众关心：已配什么、代码在哪里、哪些验证能信、上线还差什么。

**数值与余卡实现已提交双Draft；全部正式开关仍0，本轮未执行合入、部署或启用。新口径已用新QA32832实机验证，共享Unity已逐字节还原交回leader；最终连续视频已自看、整片解码exit0，四视图GUI门禁check/complete通过；关闭开关后的册页被重连FTE遮挡，画面未核（仅数据已核），影片末段已明确橙色标注。**

本轮现役[连续录屏（含未核标注）](D:/X3PrestigeCarryoverRuntime_20261120/集卡册续册_连续补验_含未核标注.mp4)；验收入口：[D盘验收说明](D:/X3PrestigeCarryoverRuntime_20261120/README.md) / [逐项回执](D:/X3PrestigeCarryoverRuntime_20261120/实机逐项回执.json) / [最终还原回执](D:/X3PrestigeCarryoverRuntime_20261120/最终还原回执.json)。R2=R3七项实际增量完全相同，余卡/券/币/包保留，真实重连与旧请求防重、三轮上限及关闭开关均已核。9746文件无差异、原MVID恢复、HEAD/index/status及8016偏好精确，九项还原检查全true。旧DLC二进制、已购BP付费链路、自然到期清册未在本轮实机跑，沿用已有离线验证，不标已实机。以下MR状态引用14:53回读，本轮未变更MR。

- df [!5948](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5948)：`eeda3e7b5b99e36d107da6220be99854068daa3d`，WT `D:/X3Worktrees/cardbook-prestige-20261120`；GitLab现查conflicts=False。
- master [!5957](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5957)：`8c4bd2ed7a15cbd68e1559fbb35068fde9b3ad1e`，WT `D:/X3Worktrees/cardbook-prestige-master-20261120`；GitLab现查conflicts=False。
- 两支手工ls-remote与本地/平台source SHA精确一致。自动PUSH-VERIFY未定位仓库，已用此机器验证补证。[当前MR回读与远端回执](合流_df_tip_20261120/MR回读与远端核实.json)。
- [玩家方案MD](../续册开发方案_20261120.md) / [单文件HTML](../续册开发方案_20261120.html)；[数值定案](../黑五续册2_3轮数值建议_20261120.md)。

## 已定规则与配置

总3轮含首轮，首发黑五1081002 / 入口AO106113。第2、3轮完全相同：酒4/信物2/蓝64/紫26/橙18/1小时加速4，自选券独立4。**用户本会话确认：本轮不做新家具，整本只资源；续轮没有铭牌82050或首轮家具151110。** 旧家具候选任务已被替代，审计草稿仅历史。

页奖合计酒4/信物2/券4，六页R2 RewardsFollow=826182～826187，R3 RewardsFollowExtra[0]逐页相同；册奖资源826188（蓝64/紫26/橙18/加速4），Book.PrestigeBookRewards=[826188,826188]。总量只发一遍，三轮免费资源5R+新发自选券12，BP与首轮外显各原次数。全部册PrestigeOpen=0/max3。

玩家确认续册每种卡扣1张，余卡直接计入下一轮，自选券、未开包、已有回收币保留（每种扣1已按推荐执行，可调）。页奖/当前册奖状态重开；已领荣誉、单卡首次和BP已领集合不重置，不影响他册，不因清册再给币。拥有3套的玩家可连续完成3轮，原限时物品期限不延长。

## 代码骨架与兼容

配置Book尾列Open/MaxRounds/BookRewards，Group尾列RewardsFollowExtra；配置协议仅尾追加，网络proto/MESSAGE_VERSION不变。轮次/历史/期限仅DB，旧档=R1；复用原消息互斥负值语义，续册带expectedRound，旧DLC不会主动发新请求、旧正值首轮领奖保持。登录不自动扣卡。

服务端活动开放/领完当前页册及首得和已购BP/上限/非跨册共享等全部检查后再每种扣1，缺卡或重复ID不会部分扣。CardBookPrestigeState、ShopCardGalleryMeta.Prestige/PrestigePeriod为主入口。沿Book.OpenReq AO106911现役截止清新增轮次、保首轮领奖防重，不扩大删除旧藏品。抽卡API保持现役同星独立抽。

客户端由服务端许可显示轮次/入口，16语种确认写明每种扣1、余卡保留。UICardBook/UICardBookFestival/UICardBookHandbook/CardMgr按当轮奖显示；资源走原ItemUnitView，家具才走3D。手册带最终17行prefab TriggerListener引用，撤旧3行OnLoad，不整文件覆盖同事。

## 本轮新证据

双支官方本人WT ExportTable exit0，客户端和服务端均0错，各30/30测试。新增测试覆盖1→0、5→4、余卡连开两次续轮、陈旧重放不多扣、缺卡/0张/重复ID原子拒绝；旧档/DTO/到期防重也在测试内。独立数值12/12、双WT底层46/46、0 blocker/0 warn。[离线回执与日志](定案_1345/离线验证回执.json) / [独立验收](定案_1345/数值独立验收.json) / [配置映射](定案_1345/资源配置映射.json) / [原值保真与阶段差异](定案_1345/配置增量核查.json)。

master无关导表输出570项已还原；均非C#源，导表原文件保留本人D盘输出，无删除。两WT本轮已提交内容无未提交修改；df仅原有prestige-export.log未跟踪保留。push全量i18n软告警2类（Text已有29处格式、AchievePack缺10个key，0硬阻塞），本次只改既有确认key及新续册key，相关告警源行未改；[告警回读](定案_1345/push_i18n告警.json)。

**GUI新规则未验**：共享归属14:13已改为海域入口窗口01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498（D:/SeaEntryRuntime_20261120_1412），当前已占用，等归还后交接；本窗口未接管。新版确认、余卡进度、正式四资源奖排版还需连续实机补录；[本轮GUI台账](定案_1345/gui-evidence.json)只登记已做排查/编译，未finish，不冒称GUI完成。本轮没有写主仓、没有改本地服/Unity，亦不拿旧还原回执充作新还原证据。

旧592秒三轮录屏与99秒资源展示属于“全部副本清零”旧版本，保留[历史实机目录](实机验收/README.md)，不能证明本轮余卡规则。旧DLC实包、实购BP、快进到期、真实ROI/库存毕业人数仍未核。

## 外部待办与下一步

1. 海域入口窗口归还Unity并由leader交接给本窗口，登记新基线后最小叠加，补录每种1/多份卡、券库存、R2/R3/上限/重放重连和正式资源显示，最后逐字节还原归还。
2. df冲突已按leader14:19指令解决：原9453421d687合入固定目标a176f65形成双父eeda3e7b5b9，不force、不cherry-pick TSV。手册修复已含最终17行绑定；目标后续合入!5941/!5944时核相同引用去重，不保留旧OnLoad3行。
3. 两Draft继续审，不自行合入。服务端共享模型/配置类需要部署重启，Hotfix单独不足；客户端DLC。先关闭部署+DLC覆盖，再批准服务端开关。

## 换皮／冷启动接管

骨：DBOnly轮次、负值请求与expectedRound、局部扣1/余卡结转、到期防重、客户端许可/确认/当轮奖。
皮：Book/AO/原截止时间、六页及整本GID、轮数、奖励数量与投放包装。每次换册先核卡/组不跨册共享；不猜外显价格、不连乘倍率、不重置首次/BP。
本README与定案_1345为现役；旧版_*.md、offline-evidence.json、最终交付回执_20261120.json和旧实机目录是历史阶段，不作当前新规则证据。主仓旧还原9721项证明仅归旧实机阶段。

## 过期重领审查澄清（11-20）

AI把服务端存档canReward和客户端显示含义混淆：存档true=已领（ShopCardGalleryMeta.IsBookRewarded:290），领奖校验:259返回CardBookRewardGot；GetDataForClient:81才取反为客户端可领。TryExpireRound:44恢复true是保住首轮已领防重，不能改成false。当前head9453421d687过期定向测试2/2 exit0；未改源码。[!5948证据回复](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5948#note_903536) / [回执](定案_1345/AI过期重复领奖_回复回执.json)。这不是实际快进到期的实机结论。

## 当前df合流证据（14:19派单）

最新df head=eeda3e7b5b99e36d107da6220be99854068daa3d，两父9453421d687+a176f65；master仍8c4bd2ed7a1。!5948与!5957回读均Draft/opened/无冲突，未合入、未部署、全开关0。[新离线回执](合流_df_tip_20261120/离线验证回执.json) / [当前远端核实](合流_df_tip_20261120/MR回读与远端核实.json)。

Text75处与Reward11处由官方driver融合；17项缓存冲突由官方完整导表重新生成，exit0。客户端/服务端0错，30/30测试；15表双向零丢行、目标未改行真变0、零串列、Reward/Pack无撞号、资源无损、目标差量静态检查0问题。值级原报12项仅col0 key打包，逐key107578×16语种及本功能4key全保真：[12项判定](合流_df_tip_20261120/i18n值级12项判定.json)。初次纯日期L4扫描0merge未采信，明确午夜重扫2次merge且包含本轮，0撞号。

下一步只等leader通知01a1f6bb归还Unity再实机。**新runtime叠加基线固定a176f65，不再用旧c9f全分支差异提取**，避免把已并入的星辉礼堡代码/美术一起叠进共享主仓。先fresh备份与三方plan，只叠合流回执net_feature_files中的最小必要文件；旧D:/X3PrestigeRuntime_20261120备份只读保留，禁止复写。共享基线若有旧OnLoad3行，只按最终手册方案去除那3行，不整文件覆盖。当前新GUI台账仍pending，未finish。

## E盘停写（leader14:25派单）

本窗无E上的运行中渲染/导出目录（0字节），无本窗E中间件清理候选；不删不挪共享E:/x3-lfs-store。两本人WT已仅用config.worktree将lfs.storage隔离至D:/x3-lfs-cardbook-20261120，主仓共享config字节不变、仍指E。后续新产物/录屏/导表/缓存均D。
后续操作共享主仓时，所有Git命令必须加命令级 `-c lfs.storage=D:/x3-lfs-cardbook-20261120`（含status/diff），防clean/smudge filter隐式写E；不改主仓持久配置，不直接复用缺覆盖参数的旧runtime helper。运行证据及完整回执：[E盘停写与缓存隔离](E盘停写_20261120/停写与缓存隔离回执.json)。
