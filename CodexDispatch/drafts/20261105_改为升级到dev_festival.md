# LEADER_DISPATCH 2026-11-05（leader = Claude linkang-c3）更正：主仓升级目标改为 dev_festival

用户原话：「能不能升级df，DF11这个分支应该要退环境了」。上一条「升级到最新 df11」作废，**目标改为 origin/dev_festival 最新 tip**。

实查（leader 11-05 10:1x）：df11 相对 dev_festival 还有 9 个非合并提交没进 df，包括 3735 三单：!4997 befae561945、!5084 ae67b836e7e、!5099 f32baeb0b1d。不先把它们带进 df，升级到 df 后就录不了 3735。

顺序：
1. **先开一个 df11 → dev_festival 的合集 MR**，把 df11 独有的内容带进 df。走 x3-config-merge：先验 tsv3way driver 非空，做真三方合并，禁止批量选边，禁止 cherry-pick tsv；双向丢行审计、本地 ExportTable exit 0。MR 描述列出这 9 个提交，每个注明来源 MR。开好报 leader 号码，钉钉 AI 审查过了 leader 合。
   - 这一步不碰 !5101，它保持原样。
2. 合入后再升级共享主仓：按上一条派单的门禁执行，目标换成 dev_festival。顺序是：先交方案给 leader 批 → 在途 1318 项备份到 D 盘并记 SHA → 5 个协议文件三方合并 → 导表 → ProtoGen 四份 md5 对账 → 三服重编重启 → Unity 重编 → 客户端能登录 → 留回退命令。期间共享 Unity 和主仓都由你独占，先登记归属文件。
3. 完成后报 leader：新 HEAD、status 基线、日志路径。
