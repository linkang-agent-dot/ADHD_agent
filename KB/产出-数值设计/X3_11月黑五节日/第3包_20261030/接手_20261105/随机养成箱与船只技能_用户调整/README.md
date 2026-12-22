# 同舟共济＋随机养成箱：初版构造与历史回执

**当前箱内概率已更新**：技能书34.5%、信物0.5%、金属17.5%、木板13.5%、海妖14%、加速20%。本目录保留最初29%/1%版本及构造证据，不能作最新概率真源；当前入口为[技能书增权差量](../随机养成箱_技能书增权_20261106/README.md)与[按当前TSV生成的详细表](../宝箱展开与福箱对比_当前版/宝箱展开与福箱完整对比.html)。旧render_growthbox_update.py依赖初版冻结证据，不要重跑覆盖当前主说明；当前表由refresh_slot_box_comparison.py更新。

用户关心：六图案是什么、投多少、新箱长什么样、何时能在游戏里测。

## 当前交付

- [单文件说明与新图](配置调整说明.html)／[MD](配置调整说明.md)：当前六图案、全部箱内内容、概率、同舟共济$1/片、投放与期望差额。
- [256透明图标](美术/icon_item_bf_celeste_growthbox.png)／[1024透明母版](美术/icon_item_bf_celeste_growthbox_MASTER_1024.png)：已目视审阅，待用户看图；DK为`DK_icon_item_bf_celeste_growthbox`，由ed注册接入。
- [实际导表exit0回执](官方导表_实际退出码.json)／[bytes反查](官方导表与bytes核对.json)／[关键数值](关键数值复核.json)。两处替换总期望差额为0，保持既有皮肤采购输入，不声称完整活动ROI已放行。
- [四表本地增量补丁](本地配置增量.patch)：基于父提交7b9ae802ab0f，仅作review/交接；不同基线仍须按业务键脚本重放TSV，不能盲套或cherry-pick。

## 配置与接入契约

WT：`D:/X3Worktrees/bf-slot-df-b776-20261105`，分支`feature/bf-slot-v1-df-20261105`，父提交`7b9ae802ab0faf25ede8147715f56a0000836746`。本轮仅四TSV本地改动，未提交/未推送；冻结tree`4ece269bad4fea47de4bbd6d3619484af8568c68`用于独审，**不是commit**。

六图案依次为3791003兑换币宝箱、55015同舟共济碎片、3791005随机养成箱、3791002勋章、52003万能传奇信物、3791001老虎机币。第2位两同2片/三同6片；第3位两同1箱/三同2箱。新箱Item.UseEffect=2、UseParameter=379702，随机六种内容之一。阶段和商店技能书、加速保留。

SymbolDKs保持六个原下标，第2/3/5位空串回落各Item.DKIcon；新箱直接消费上述新图标。ed还需与既有八DK依赖一并处理，不能单独发布配置MR。[WIP !5230](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5230)继续不合。

## 当前验证与未决

官方ExportTable在本人WT输出到`gdconfig/temp_dev`，2026-11-06 10:41实际exit0；新六图案、新Item、十个目标Reward行与16语导出已核。未修改schema/C#/协议，不重编无差异代码。标准独审见`配置审查/`，尚待第四片与汇总；已有缺资源及未核运行证据不得写成全部通过。

未决：ed注册新图与资源集成、原基座协议/活动类型冲突、共享测试窗口、完整GUI/录屏。未动共享Unity或测试服。本轮新箱永久保留属推荐值，期望相同但奖励类型与方差变化已在说明列出。

## 复用方法

`../tools/apply_slot_growthbox_v1.py`保留业务键重放逻辑及改前备份；已执行，勿在脏WT重复应用。`../tools/export_slot_growthbox.py`保留官方导表与bytes反查方式；本轮已通过，无需重复跑。`../tools/render_growthbox_update.py`生成本轮说明与数值证据。旧宝箱候选资格研究已结束，不能继续当成待用户选。
