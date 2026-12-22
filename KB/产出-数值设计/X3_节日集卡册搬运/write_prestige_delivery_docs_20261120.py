from pathlib import Path
import subprocess
root=Path(__file__).parent;case=root/'续册开发_20261120'
df=Path(r'D:\X3Worktrees\cardbook-prestige-20261120');master=Path(r'D:\X3Worktrees\cardbook-prestige-master-20261120')
def head(p):return subprocess.check_output(['git','-C',str(p),'rev-parse','HEAD']).decode().strip()
dfsha=head(df);msha=head(master)
text=fr'''# 集卡册续册：当前开发交付入口

受众关心：三轮功能能否接手与验收、哪些已验证、上线还差什么。

**代码与本地联调已做；所有正式续册开关关闭，奖励留空。df 已有 Draft [!5948](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5948)，没有合入、部署或启用。master 准备在同名源分支送审，push 尚待 leader 确认。**

- [用户方案 MD](../续册开发方案_20261120.md)／[单文件 HTML](../续册开发方案_20261120.html)。
- [两档数值建议](../黑五续册2_3轮数值建议_20261120.md)：A 为资源预算 2R/3R，B 为 3R/5R；自选券独立限量，外显与BP不按资源倍率计。独立复核11/13、0 blocker，真实库存/毕业人数/ROI未核，仍待用户选。
- df：`{dfsha}`，`D:/X3Worktrees/cardbook-prestige-20261120`。
- master：当前 `{msha}`，`D:/X3Worktrees/cardbook-prestige-master-20261120`；最新重做基线 `277e60170f78f37bee7d3eb047afdad890ed7ebb`。旧稿b1fe0c40f05保存在本地backup分支；不重放TSV提交。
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
- 源码入口：`CSShared/Game/CardBookPrestige{{Protocol,State}}.cs`、`CfgExtension/CCardGallaryBookPrestigeCfgEx.cs`、服务端`ShopCardGalleryMeta.Prestige*.cs`、客户端`ShopCardGalleryMeta*.cs`、`CardMgr.cs`、三张UICardBook页。
- 当前产物=本README及实机验收目录；`首版留底/`、`offline-evidence.json`均是阶段A历史（max0/14测试），不能作最终证据；`CURRENT_TASK.md`仅作过程接管记录。

## 唯一审批待办

leader 10:38仅确认push到`origin/feature/cardbook-prestige-20261120`；09:52要求push前确认目标。已具体报审 `origin/feature/cardbook-prestige-master-20261120 → master`，目前未收到确认。master不自推、不自合；确认后核最新目标和冲突，创建默认关闭Draft。奖励选择/是否启用再由用户定。
'''
(case/'README.md').write_text(text,encoding='utf-8')
review='''# 续册本地验收与视频

结论：三轮业务流程与资源展示修正已验证；正式开关关闭、未部署。新QA32819，本地3080；原号32693仅观察/只读。

|验证点|证据与结果|
|---|---|
|未集齐无入口|主片0秒：0/54，轮1，上限3，入口隐藏。|
|领奖后确认续册|主片约146秒领首轮整本奖、169秒确认；之后R2=0/54、页奖0，首次领奖记录54保留。|
|三轮上限|约298秒进R3，353秒毕业；无第4轮入口；真实网络请求第4轮遭拒。|
|重放／重连防重|两次陈旧R1请求、已领整本与越上限请求、真实断线重连；资源2→9→23，重放及重连仍23，首次记录54。|
|旧档默认首轮|老号32693加载新服观察R1且不自动清；缺字段旧BSON/旧登录DTO有24项测试。未跑旧DLC实包。|
|开关关闭|约542秒真实重载Book配置，服务端limit=0，收藏54与库存23不变。该项是已续册档关开关验证；首轮旧流程靠原实现及兼容测试，不冒称旧DLC实包已验。|

- [业务主流程连续录屏（展示修正前留底）](三轮业务流程_展示修正前_留底.mp4)：592秒，12824帧，实际采集21.66fps。逻辑用于核三轮/防重/重连；其中资源大图缺时长数量的问题已在后续代码修正，勿当当前最终界面。
- [当前资源展示与三页补验](资源奖励展示_修正后_20261120.mp4)：约99.6秒，2185帧、实际采集约22fps；新MVIDcddaa127。0～18秒检查资源格，18秒确认1h/x2、居中且无加号/家具模型；约42秒手册、66秒原章节页、97秒原返回。初始橙色“待优化”是检查进行时标记，后续有通过回执。
- 两条均左连续真实游戏、右说明，H264/yuv420p/2000×1740、成片30fps；全流解码exit0，不把成片补帧率当源采集帧率。_steps.json与媒体回执同目录。
- 当前界面图：[节日册资源奖](festival-resources.png)、[手册](handbook-round3.png)、[原章节](normal-round3.png)。受影响区域无截字/空图/数量遗漏；原HUD顶栏叠字是基线原有表现，本次没有修改。

测试奖励是合成GID98222108/98222109、1h加速1/2个，仅验通路。GM只准备卡片；单卡/页奖用60/6/6次真实客户端请求，整本奖与续册确认走原按钮。现役一键领取按钮隐藏，不声称点过一键UI。手册9格TriggerListener均绑同实例，首次/BP记录不重置；本次没有实购BP。

没有执行旧DLC实包、快进到期、赠送/回收完整交易或正式多资源奖励最终排版，不把静态/单测写成实测。请求回包节选和去私密状态JSON可复核；原始认证/偏好/备份留D盘，未拷入KB。
'''
(case/'实机验收/README.md').write_text(review,encoding='utf-8')
source=root/'续册开发方案_20261120.md';plan=source.read_text(encoding='utf-8')
old='当前只有本地提交与离线证据；MR、实机、部署、DLC、开关分别记账。服务器部署和 DLC 的具体执行人/时间仍由 leader 安排，本窗口不自动上线。'
new='当前已交 df Draft [!5948](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5948)，已做三轮、防重/重连与开关关闭的本地实机及资源展示补验，共享环境已还原交回。具体范围与未测项见[开发交付入口](续册开发_20261120/README.md)。master 源分支准备中，push 仍待 leader 确认；奖励、合入、部署、DLC 和开关启用均未执行。'
if old in plan:plan=plan.replace(old,new)
source.write_text(plan,encoding='utf-8')
print('Updated current development entry, runtime scope and user plan.')
