> 当前状态补充（2026-11-04）：!5037已由外部合入df11，merge4a4524a5d09。白名单/文案!5042也已合入1d1fd3e9ed1，见[当前状态与冻结证据](../累充三项返工_20261104/README.md)。下面内容为14:24原离线WIP报告的历史冻结，不表示当前MR仍未合；[原始README快照](README_20261104_1424冻结.md)保留旧delivery_receipt内原README SHA。

# 黑五累充629拆组返工（WIP，未合入）

修复目标：黑五钥匙累充与罗盘P1窗口重叠时，各自只展示、生成和领取自己的任务奖励。此单纯配置拆组；没有进入Unity或运行服，不将静态/bytes检查写成实机通过。

- MR：[!5037](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5037)，feature/bf-recharge-629-split-df11-20261104 → dev_festival_11，WIP/opened，未合入。
- 基线：df11 `3bd27a15b84586fdd7741768965abe9399be9457`；提交：`9beb616e55e9ad8dacbce4d15e77ea2f86df9af6`。本人WT：`D:\X3Worktrees\bf-recharge-629-split-20261104`。
- [正式清单补审](配置补审/meta.json)：6活动、414项，含AO100652自动带入的103912。四片独立审查已齐，最新verify_ledger exit0：95通过/38不通过/281不适用，前三列封印不变。verify只证明台账完整，不代表业务全部放行；[新鲜R1](配置补审/R1_离线清单结论.md)与[去重问题](配置补审/问题与未核_去重.json)列明边界。

## 引入来源

| 提交 | 具体事实 |
|---|---|
| 8ab8bd71020bd5fc3b5d9b970efbf89590dfcd04（10-16，3755/3770） | 新建钥匙累充AO100652，ContentID629，任务62901～62910。该时629只有钥匙任务。 |
| 331337582f3a493784f0ae547f702a92be8b462a（10-19，3759罗盘P1） | 从万圣罗盘P1克隆AO100653时复用已占用的629；新增62911～62914也进629，首次形成14任务串组。 |
| 8914a697cac980b4e65ebb2b104e90cf43f6e044（!4985） | 对100652/100653只改RechargePointPackWhitelist；未改两行ContentID或629任务，不是引入来源。 |
| f771e1a92cd1729e6c2cb6d0dd8ec225fec9ddfa（!4996） | 同样只改这两行白名单，保留已有629串组。 |

万圣同族：AO100614→624（10档钥匙），100646/647/648/649→625/626/627/628（各4档罗盘），各有独立ContentID。`8208`本身是AO101045的Type84抢购内容号，不是累充任务组。历史证据见[origin_history.json](origin_history.json)及同目录源码patch；只读x3-project对象，没有读废弃配置仓。

## 影响范围与修法

| AO | 原配置 | 本提交 | 实际任务/奖励 |
|---|---|---|---|
| 100652 黑五钥匙 | 629，混入14任务 | 保留629 | 62901～62910；Reward67111～67120，仅钥匙10档 |
| 100653 罗盘P1 | 629，混入14任务 | 改633 | 原62911～62914迁为63311～63314；ContentID及902.Parameter1同步633；Reward60350～60353，仅罗盘4档 |
| 100654 罗盘P2 | 630 | 不改 | 63011～63014，4档 |
| 100655 罗盘P3 | 631 | 不改 | 63111～63114，4档 |
| 100656 罗盘P4 | 632 | 不改 | 63211～63214，4档 |

直接串组影响为100652与100653；其余三期没有同一串组。dev/df11/qa目前都继承了旧629问题，本单仅向df11提MR，不擅自同步其他分支。

改动恰为2张TSV、5行（+5/-5），只改AO100653.ContentID和四条任务的ID/ContentID/Parameter1。Reward表整个blob SHA256前后相同，门槛、排序、礼包白名单、宿主绑定、奖励引用和数量未变。见[config_edit_manifest.json](config_edit_manifest.json)、[preservation_proof.json](preservation_proof.json)。不采用仅改AO或仅挪任务而漏改902参数的方案，否则展示索引和积分键仍会错配。

旧配置下两AO均可加载10档钥匙+4档罗盘，各自实例保存领奖状态。若全部达标领取，重复范围是整套4000钥匙+149罗盘：两边共8000钥匙+298罗盘；拆组后两活动合计应为4000钥匙+149罗盘。这是原错误加载造成的重复敞口，未改任一Reward数值；不是已发生领取量。

## 离线验证证据

1. ActvTask命名空间内新组633、902参数键633及Task.ID63311～63314在dev/df11/qa三分支未占用；提MR前再跑新增ID交集为0。见[new_id_collision_before.json](new_id_collision_before.json)、[pre_mr_collision.log](pre_mr_collision.log)。分支快照完整SHA在证据内。 同数值的AO100633已用于Type6单阶段榜，路由到独立ActvScore表，白名单/ActvRechargePoints均空；不是累充Task命名空间冲突。详见[ContentID633命名空间证据](content633_namespace_evidence.json)。前序“633空号”仅指Task分组，不表示所有玩法表全局未用633。
2. 旧基线目标回归有6项失败，复现14任务混组；本提交与实际官方导出的bytes共54项检查通过，五组任务两两无交集、TaskType902参数匹配。见[regression_before.json](regression_before.json)、[regression_after_bytes.json](regression_after_bytes.json)。
3. 字节实读：ActvOnline.Configs[100652].ContentID=629、[100653]=633；ActvTask.ContentIndexIds[629]仅62901～62910，[633]仅63311～63314。P2/P3付费包800055/800059/800060/800064的RechargePointPackToContentIds同时包含629/630/631/632/633，各键仅出现一次；拆组后两种累充仍正常各加对应积分。
4. 在本人WT的`gdconfig/Tools/table_exporter/`跑`python -X utf8 ExportTable.py`，exit0、三完成签名齐、无Traceback/Exception；日志[ExportTable.log](ExportTable.log)和[export_receipt.json](export_receipt.json)。警告明细保留，主要未使用proto导入及稀疏WT客户端资源检查跳过；此单没有美术改动。未排Jenkins。
5. [客户端/服务端链路证据](client_server_pipeline_evidence.json)：共享ActivityTaskCondition.cs:43～68服务端按ContentIndexIds创建TaskManager；191～222客户端按同索引构建奖励展示；169～172按Task.Reward取奖励。ActivityMeta.Msg.cs:1002～1038逐项核finishSubItems后发奖，1306～1373拒绝不在本实例完成列表或已领的子项。表导出器ContentIndexIds为DOMAIN_ALL，共享bytes供两端使用。本轮未实际启动双端，未声称运行领取通过。
6. 功能分支远端SHA与本地提交一致，MR API回读WIP/opened/无冲突；见[MR_metadata.json](MR_metadata.json)。df11目标仍为原基线，无本提交。

## 生效边界与未决项

- 按用户要求只提WIP，不合、不部署；后续由用户决定。应在新活动开启前使客户端/服务端加载同版配置。
- 不处理活跃旧实例迁移：新902键633不会自动继承629历史累计；已建立的旧finishSubItems也不会因改配置自动重写。若已开活动，需另验重建/迁移和旧领奖状态，禁止把本单当热切换方案。
- 真实窗口重叠为leader本次已确认的业务事实；本轮未访问iGame核排期。客户端展示/真实购买/领奖背包到账尚未实机验。
- 白名单另漏12个付款SKU、每日充值“任意礼包”与金额条件等原补审问题不属于本次授权拆组，不借此修改。

## 可复跑

`KB/方法论/tools/verify_x3_activity_task_partition.py`：输入repo/ref/expected_partition.json，可加export-root解码官方bytes，输出外置JSON；旧基线应失败、本提交应通过。只读Git对象和bytes，不写配置或连接Unity。

`KB/方法论/tools/x3_config_review_worktree.py`：调用官方build_review/precheck原规则，仅适配worktree的`.git`文件和提示词仓路径；不裁剪原清单。命令参数记录于正式补审收据。

本目录FINAL指当前MR/冻结证据；原补审目录继续保留3bd旧版本的失败记录，不能把新分支修复反写成df11已修。

补充：[重复支线共享价值与人数情景](重复敞口_共享价值补件.md)，只读现算Reward给量及N人情景，实际人数/时窗与净用途价未核。

收口：不通过38行按原因去重，其中27行含“未核/未验”标记（与真实问题可重叠），2条历史修复/设备回归证据未核；3729另列配置补发时序风险，不声称历史从未修复。指定P2 QA工具不适配、净用途价/真实人数及运行范围保持未核；独立config守门未作全面放行。

[独立config守门报告](independent_config_guard.json)：修复/封印/台账完整性证据成立；通用清单的P2 QA工具条款不适配、真实总体敞口未核，严格守门未全面放行。
