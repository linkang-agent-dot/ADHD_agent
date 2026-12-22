# AI-43992：真实方法验证结果

**合法“已完成未领奖”链路正常，玩家本案仍待只读状态。** 不能因AI43902正常就推断本案非BUG；也不能把人工注入的错配状态当成本玩家已中BUG。

独立目录运行 `dotnet run --project ActualMethodProbe.csproj --verbosity quiet`，最终exit0，5场景通过。Roslyn直接抽取固定master的接取、完成、买次数、领奖、任务板状态/按钮及错误Ack方法；仅配置/存储/RPC/UI控件等边界替身。未在主仓或旧worktree构建。

|前提|真实方法结果|判定|
|---|---|---|
|有效个人slot0已完成未领奖，买100/200/300共600钻|另一公会格0/15、接取，返回1017266；回个人格250/250、领奖，成功后清curTask、加60分；重复领奖被拒|正常互斥，合法链路未损坏|
|仅客户端个人槽questId错配|0/250、接取；服务端先校验板槽，返回1017274任务不存在|可复现错配表象，未证玩家状态|
|服务端curTask与板槽questId不一致|0/250、接取；返回1017266|人工注入孤儿状态，未证自然形成链|
|服务端任务合法、客户端快照缺curTask|0/250、接取；返回1017266，错误Ack只做本地刷新|人工注入过期快照；未运行4654/4710二进制，不能归因DLC|

另验证当前个人格刷新会被拒绝，未通过正常刷新制造错配。这里是实际方法执行，**不是Unity画面/触摸验收**，也不证明历史生产状态。

现成纯读取 `guildregattashow` 已提交为**6995**。最后回查11/2 10:36:46：流程status=2、returnInfo=null、executeTime=0，仍待后台审核，未取得状态；未审批或绕过，已停止轮询。详情和官方链接见 `status.md`。

下一步只需放行6995后读回cur/progress/completed、used/buy。如果是有效已完成个人slot0，再核点击原个人格是否有领奖；若没有，要取两端curTask与personalTasks[0]的questId。Show命令不输出questId，不能单靠它排除身份错配。**不再让玩家买次数，不清槽、不退款、不改生产。**

最终证据：`probe_results.json`、`probe_run_final.log`、`validation.json`、`source_manifest.json`、`error_code_values.json`。早期probe日志属于夹具补全/预期纠正，最终exit0结果为准；业务源码未改。
