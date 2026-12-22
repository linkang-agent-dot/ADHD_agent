# 弹珠旧局回调污染修复验证

目标：watchdog结算后旧球不会污染下一局的落点、幸运环次数及销毁计数；保持正常最终球结算行为。

- 基线：fresh origin/master `888ec34f0f6d8d0eb9a42e67705430c504319b25`。原红例快照与fresh源码SHA相同。
- 产品改动：仅 `client/Assets/Scripts/UI/ActvMarble/MarbleManager.cs`，SHA256 `dd96c732c2a4556ce3e66f99ec8d18301fb90524d97ed83f4cabd481e9057e4b`。
- 原因：旧Reset只Clear列表，克隆球仍存活；RecordSlot/DestroyMarble只判Gaming，AddCollide无局身份，下一局Gaming后旧球可污染新局。
- 实现：所有初始化/退出先统一ResetState；Reset先增加局代次，停用并Destroy跟踪球根再Clear；每球三个委托只接受Gaming且代次相等。
- 清理范围：仅manager已跟踪球，不扫描场景/Launcher同父对象；不追扫旧版本已丢引用残球，不声明任意热载原地恢复。使用更新代码冷启后的流程不会再经这些Clear丢掉受控引用。

## 可复跑验证

`dotnet run --project callback_harness/Harness.csproj` 默认直接编入隔离worktree真实完整MarbleManager源，C#9。

基线切换：同命令附 `-p:ManagerSource=C:/ADHD_agent/KB/产出-验证报告/X3_AICS待修筛查_20261102/pinball_stuck_review/source/client/Assets/Scripts/UI/ActvMarble/MarbleManager.cs`。

- baseline_suite_result.json：13项/8失败（exit1，预期红）。
- fixed_suite_result.json：13项/0失败（exit0）。
- 核心序列：旧单球10秒watchdog→UI式Reset→新Gaming尚未发射→调用保存旧球recordSlot/addReward/destroyMarble；修复后新局保持Gaming、无旧数据、只新球随后结算。
- 其他覆盖：正常单/多球乱序、环奖励计数、无槽直接销毁补0；重复Reset/未开始；Gaming中OnInit/DeInit；OnHidden式Reset+DeInit；外部取消及剩余发射；Unity fake-null；旧委托在新球已发射后仍不可写。
- Stubs仅代替Launcher/Unity对象/时间，Destroy在EndFrame才销毁并传播fake-null；整个manager业务源未改写。不构成Unity物理复现或原玩家奖励核算。
- realrefs-compile.json/log：只读使用本机现有真实客户端依赖DLL，对修复单源C#9编译exit0。未构建主仓、未打断共享Editor。
- git-diff-check.txt：exit0。

## 原生生命周期探针

NativeProbe.cs + 产品真实源编入MarbleManagerNativeProbe.dll；NativeProbe.rsp记录真实编译输入。此DLL隔离装载，不替换GameMainLogic。CS0436仅表明编译优先使用本次源码manager类型。

经交接确认、独立空场景已Play且无玩家对象时（禁止共享Editor或玩家场景）：Assembly.LoadFile本DLL；取类型MarbleLifecycleEvidence.NativeProbe；在独立空GameObject上AddComponent(type)，调用Begin传本目录native-result.json绝对路径。约12秒。探针使用真实Launcher/Marble及GameObject，但Kinematic+simulated=false，不发玩家请求；检查原生根同步停用/延迟销毁、旧委托、新局正常结算、OnInit/DeInit和模板保留。运行证据另记，未运行不报通过。

## 范围与未决

不涉及服务器ActivityMarbleCondition（另MR4845）或Text（另MR4846）。没有合并、部署、生产补数、Jira/客服写操作。本案只证明可复现的跨局回调污染；原图卡球物理原因、原玩家足额丢奖/具体损失均未证明。独立review PASS（原13项回归+额外4项=17/17），见上级 independent_review/review.json。Unity原生探针执行结果另更新。

## 提交与 MR

仅产品单文件提交 `ec5330231ef67c9b5c4607c5f7e312e6062f7151`。

[MR !4848](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4848) 的 source=`fix/marble-stale-callbacks-20261102`，target=`master`，API回读opened、sha与提交一致、can_be_merged、无冲突，见MR-readback.json。PUSH-VERIFY验证远端分支=本地，另ls-remote同SHA，origin/分支..HEAD为空；尚未合并/部署。

## 原生探针现役产物

`MarbleManagerStandaloneNative.dll` 是现役：完整真实 Manager/Launcher/Marble源，真实Unity/UniTask，无GameMainLogic/TFW产品程序集引用，避免任何GameBoot/玩家对象启动。薄plumbing仅日志、Clone/TrySetActive/GetComponent与不触发的碰撞目标字段。StandaloneNativeProbe.rsp与standalone-native-compile.json记录源hash/refs，编译exit0。`MarbleManagerNativeProbe.dll`保留作早期编译证据，含GameMainLogic依赖，独立空工程不使用它。只在经root交接的独立空场景运行现役probe，仍为Kinematic非物理卡点复现。

## 原生生命周期结果

`native-standalone-result.json`：passed=true、error空，9项通过。真实Unity对象+真实Manager/Launcher/Marble整源+UniTask；standalone在独立空工程Play，不加载游戏启动/玩家场景。通过仅限生命周期：watchdog同步停用/帧末Destroy、旧回调不污染新Gaming、当前回调与正常final球结算、OnInit/DeInit、模板保留。没有碰撞物理复现、原玩家奖励核算或完整游戏界面视觉验收声明。独立Editor日志/工程边界及加载指纹由GUIworker另归档。
