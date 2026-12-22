# 集卡册续册：当前开发交付入口

受众关心：三轮功能能否接手与验收、哪些已验证、上线还差什么。

**代码与本地联调已做；所有正式续册开关关闭，奖励留空。df 已有 Draft [!5948](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5948)，没有合入、部署或启用。master 准备在同名源分支送审，push 尚待 leader 确认。**

- [用户方案 MD](../续册开发方案_20261120.md)／[单文件 HTML](../续册开发方案_20261120.html)。
- [两档数值建议](../黑五续册2_3轮数值建议_20261120.md)：A 为资源预算 2R/3R，B 为 3R/5R；自选券独立限量，外显与BP不按资源倍率计。独立复核11/13、0 blocker，真实库存/毕业人数/ROI未核，仍待用户选。
- df：`9ec65d3a98a8ad9ab08f218467d00db8f853a400`，`D:/X3Worktrees/cardbook-prestige-20261120`。
- master：当前 `ac96282472e476cd2ffb61dc92e19b58ed766285`，`D:/X3Worktrees/cardbook-prestige-master-20261120`；最新重做基线 `277e60170f78f37bee7d3eb047afdad890ed7ebb`。旧稿b1fe0c40f05保存在本地backup分支；不重放TSV提交。
- [实机范围、两条连续视频与状态](实机验收/README.md)；[共享环境最终还原回执](共享环境最终还原回执_20261120.json)。
- [最终交付机器回执](最终交付回执_20261120.json)：当前双支SHA、导表/编译/测试日志、字段保真和待审批目标；[master完整差异](master_待确认推送_完整差异.patch)及[待建MR描述](master-mr-description.md)可直接审。
- [GUI证据](gui-evidence.json) finish/complete已过；[被测源码映射](runtime-source-provenance.json)同时记录功能分支SHA与实际三方叠加源码SHA，不冒称二者整文件字节相同。

## 骨架与决策（按模块）

|模块|现役做法与原因|边界|
|---|---|---|
|配置|Book尾加PrestigeOpen / PrestigeMaxRounds / PrestigeBookRewards；默认0/3/[]。R2页奖用原RewardsFollow，R3起用RewardsFollowExtra[round-3]。|总3轮含首轮；缺奖GID或跨册共享卡/组则拒绝清册。奖励未定不启用。|
|存档|bookRounds、completedBookRounds、bookRoundDeadlines仅DB；prestigeRoundLimits不序列化。旧档默认R1。|不向旧登录BSON增加字段；首次、BP、他册、既有回收币与未开包不清。|
|主动续册|必须整本已领、当前页/首得/已购BP待领奖领完、活动仍开、未到上限。确认后只清当前册卡数/页奖/本轮册奖。|不在登录或普通整本领奖后自动清册；清册不发回收币，当前规则会消耗全部本册副本，已在弹窗明说，口径仍可调。|
|传输|复用既有消息的互斥负值语义；查询=-bookId，续册=-((expectedRound<<21)\|bookId)。状态计数=-((serverLimit<<11)\|(round*2+claimed))。|旧正值领奖保持；旧客户端counter handler留空忽略新状态。无网络proto/字段号/MESSAGE_VERSION变动。编码容量1023不是业务轮数。|
|客户端|服务端许可控制入口；显示第N轮、确认弹窗与当轮页/册奖。仅服务端确认后清显示。资源奖用现役ItemUnitView，保留时长/数量/提示；家具仍用3D。|不硬编码奖励倍率；手册最终修复取!5941/!5944的17行prefab绑定，已撤旧3行OnLoad。|
|到期|沿CardBookUnlockService现役截止时间，在线队列/离线初始化清新增轮次，恢复首轮已领防重事实。|Book1081002实际OpenReq为AO106911，入口AO106113不改变期限；不额外删除旧藏品。本轮没快进时钟实测到期。|

## 验证与发布

官方导表在本人WT输出，exit0；两分支离线客户端0错、服务端0错，24项测试通过。最新master基线刷新后的导表/编译另见交付回执，不能拿旧基线日志顶替。共用Unity实测与资源展示补验见视频；主仓9721基线文件零不一致，HEAD/暂存/完整status一致；原MVID93900a16回归、17偏好/5个Boot字段匹配、8016注册表值恢复；原Game/Map起服成功，Center未动，归属已交leader待分配。

发布是 **服务端部署重启 × 客户端DLC**，只发Hotfix不够。先关闭状态部署并覆盖DLC，再批准真实奖励并开服务端开关。合入前跟进手册修复去重；保持现役同星独立抽API代码，不宣称本次GM造卡验证过抽卡分布。

未核：旧DLC实包、实购BP、实际到期结算、正式多资源奖配置后的最终排版与真实投放规模。旧档缺字段/登录DTO及到期防重有自动化测试，不能替代这些完整场景。

## 换皮／接管清单

- 骨：配置字段、DB轮次、协议编解码、服务端校验、局部清空、到期防重、客户端确认与资源展示。
- 皮：目标册/AO与现役期限、R2/R3各页/整本GID、上限、投放节日与包装。每次换册先核卡/组不跨册共享；两端配置及DLC齐备后再开关。
- 源码入口：`CSShared/Game/CardBookPrestige{Protocol,State}.cs`、`CfgExtension/CCardGallaryBookPrestigeCfgEx.cs`、服务端`ShopCardGalleryMeta.Prestige*.cs`、客户端`ShopCardGalleryMeta*.cs`、`CardMgr.cs`、三张UICardBook页。
- 当前产物=本README及实机验收目录；`首版留底/`、`offline-evidence.json`均是阶段A历史（max0/14测试），不能作最终证据；`CURRENT_TASK.md`仅作过程接管记录。

## 唯一审批待办

leader 10:38仅确认push到`origin/feature/cardbook-prestige-20261120`；09:52要求push前确认目标。已具体报审 `origin/feature/cardbook-prestige-master-20261120 → master`，目前未收到确认。master不自推、不自合；确认后核最新目标和冲突，创建默认关闭Draft。奖励选择/是否启用再由用户定。
