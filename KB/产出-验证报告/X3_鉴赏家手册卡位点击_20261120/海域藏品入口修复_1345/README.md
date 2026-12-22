> **用户最新确认：海域藏品里主动选黑五，也必须走原主书架和原UICardBook详情。**
>
> [当前4文件修订与重验入口](C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/黑五走原界面_用户确认/README.md)。!5953 / !5954已收回Draft，最新master `c24fd61b3bb`、df `86482982f7d`，最终全量编译均0错、正常push并核远端SHA一致。新范围未实机，旧50秒录像只证明旧默认入口方案，不能作为完整预期通过。
>
> 上轮主仓文件/HEAD/index/status/偏好已还原、原MVID93900a16加载、共享owner已leader。新范围需临时叠4个C#，已向leader申请新增CardGroupItem/UICardBook两文件的专项授权与新时段，当前未重新占Unity、不合任何MR。下方默认入口试录/待实机旧状态均为历史，以本段为准。

# 海域藏品原界面恢复：代码已提交，未实机

受众关心：新入口MR是否可审、17行手册修复是否仍需要、还差什么验证。

**按leader13:45批准实施。双支全量离线编译0错，新入口两MR为Draft；节日入口仍可达手册，原17行修复两MR已去Draft审查。尚未取得共享Unity交接，本轮入口未实机。**

|改动|master|dev_festival|
|---|---|---|
|海域藏品入口|[!5953 · Draft](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5953)，交zhangli|[!5954 · Draft](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5954)，交leader|
|入口commit|`1629490afc1621c362de115ba27eee5c06dfd72d`|`ee59aedd4b0c7d733533634e1128cf589a4e1be9`|
|手册17行资源修复|[!5944 · 恢复审查](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5944)，`4245483e4d9d5500edec6cf119bcd7f9551603e2`|[!5941 · 恢复审查](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5941)，`440cb1102fcec3840a00fd91bd4de0ecce872cfb`|

## 改了什么、为什么这样改

两支均改：

- `client/Assets/Scripts/UI/Player/UIPlayerInfo.cs:421`：自动选择结果先经 `ResolveOrdinaryEntryBookId` 筛选，再把最终ID传入原 `UICardBookEntrance`。旧写法把自动选出的节日册当成显式选择，绕过既有过滤。
- `client/Assets/Scripts/UI/CardBook/UICardBookEntrance.cs:462`：保留原 `ResolveAutoBookId` 的事件抑制，抽出原有普通册优先规则供两个入口复用；新方法`:466`。排序、节日判据、只剩节日册时的兜底均不变。

leader13:58指出MR拆分回归风险后，master已用 `1629490afc1` 恢复 `UICardBookHandbook.cs` 原3行，手册文件相对master基线无差异。**两支入口MR净变更均为2文件11增4删，只改上述两个入口文件。**两个入口的最终curBookId同时供打开窗口和新册提示使用。旧3行删除只保留在带17行资源修复的!5944中。

行为目标：玩家信息“海域藏品”在有普通册时默认进入原普通主书架（当前1081001）→ 原 `CardGroupItem` → 原 `UICardBook` 章节详情 → 原 `UIFirstGetCard` 单卡详情。无硬编码册号；不改全局CardMgr、不改协议/配置/服务端；主动切节日册、仅剩节日册兜底、AO106113独立入口均保留。不回退51ee的本地化/大奖预览与分流修复。

完整逐行差异以GitLab当前MR为准；`mr-master-v2-diffs.json`为修正后平台回读，`diff-master.patch`保留原3文件历史，不作当前差异。df仍见 [df补丁](diff-df.patch)；基线与来源在 `versions.json`、`before/`，工作区在D盘两个 `cardbook-sea-entry-*` 稀疏WT。

## 17行为什么仍必须保留

**此前“原详情绑定正确，所以本次不并手册17行”的建议已被13:45新判据覆盖。**普通入口恢复不等于节日手册消失：

1. `UIActvCardBookFestivalEntry.cs:79–81`仍打开 `UICardBookFestival`（AO106113的独立活动入口）。
2. `UICardBookFestival.cs:345–350`仍把章节点击改为 `UICardBookHandbook`。
3. `FestivalAlbumNavigation.cs:136`与 `UICardBookDailyPack.cs:299`也仍打开手册，后者是缺黑金资格的一键全买分支。

这些文件在本次入口提交中未改，双支仍可达手册；原首格空引用缺陷没有由本次入口改动消除。因此!5944/!5941已恢复非Draft审查，未关MR、未新增推送到旧分支。精确源码与行号见 [手册仍可达证据](手册仍可达_静态证据.json)，平台回读见 `手册MR恢复审查.json`、`MR最终回读.json`。

原普通详情 `UICardBook.prefab` 自有监听非空的事实仍成立，但它不能代替手册修复。手册17行资源方案此前已有真实普通/黑金/切章/九格验证，见[此前运行记录](../README.md)及 `../runtime/coverage.json`；这只能证明手册资源版，不作为本次入口已实机的证据。

**MR原子边界：**!5953保留原手册3行，可独立合入；删3行与17行资源AB预绑定只在!5944同一个MR原子生效，不再靠合入顺序保证安全。!5944发布时仍需同时携带其代码与资源AB。服务器不动；本窗口未合并、未发布DLC。

## 验证与push证据

- 从各commit的Git tree冻结全量GameMainLogic输入，master7724源、df7729源，均exit0、0错误。master修正commit已重新全量编译，最新日志为 `compile-master-v2.log`，完整输入指纹 `D:/SeaEntry_20261120/master-v2/result.json`；原master目录仅历史。df未改，沿用 [df日志](compile-df.log) 与 `D:/SeaEntry_20261120/df/result.json`。
- 机械比对抽取前后的实际筛选方法体，仅归一化形参名后完全相同；原try/finally事件抑制保留。两支 `git diff --check`通过，冻结待交付源与WT内容一致。
- 正常commit/push，未使用 `--no-verify`。原df `[PUSH-VERIFY] ✅`；master修正后的远端与MR回读以 [新版交付回执](delivery-v2.json) 为准，原 `delivery.json`是227cef历史。推送到同一功能分支，主线通过MR进入。
- GUI inspect通过；finish明确只缺两类新鲜运行结果，未执行complete，未宣称GUI验收通过。记录 `gui-evidence.json`、`gui-finish-check.json`。

## 未验证点与下一步

**未实机。**共享Unity由B使用，本轮没有连接桥、改主仓源码、复制DLL、启动额外Editor或触发共享重编。leader13:47已专项批准B交回后临时叠两处入口C#+手册prefab17行，重编、实机验证、逐字节还原；先备份并登记共享Unity JSON。当前只等leader明确通知B交回，不能提前操作。授权记录见 [Unity临时叠加授权](Unity临时叠加授权_待B交回.md)。

交接后批量验证：本地上次选节日册→海域藏品应留旧普通主书架；点章→旧详情；首格/其他格、翻页/返回；无参任务GO、新册提示与主动切节日册；AO106113手点页签/日历直达与HUD组宿主维持旧行为。支付、领奖、发许愿均不在浏览验证范围。

master交zhangli、df由leader审查后合。本轮提交工作已交审，实机待共享环境；新入口MR描述均已明确“未实机”。后续收到交接继续同一任务，不需用户重新说明需求。

## 冷启动接管

- 最新决策以本README为准；此前暂停/不并17行的文档为历史，13:45判据已覆盖。
- 13:58修正后的MR回读/回复工具为 `update_atomic_mr.py`；旧 `mr_delivery.py new-create`与 `collect_delivery.py`绑定初版3文件/父commit，不要重跑覆盖当前证据。
- `source_inspection.py`仅为初版父commit基线导出历史，不要在追加提交后重跑。不要给脚本起Python标准库同名文件名。
- 最新机器凭据为 `delivery-v2.json`、`mr-master-v2.json`、`mr-master-v2-diffs.json`、`mr-master-v2-reply.json`；GUI runtime仍空，不能把提交阶段当作实机完成。
