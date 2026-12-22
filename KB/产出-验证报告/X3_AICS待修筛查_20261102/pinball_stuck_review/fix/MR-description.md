watchdog 强制结算后，旧版 MarbleManager 只清空球列表，旧球仍能保留回调。新局进入 Gaming、第一颗新球尚未发射时，旧球的落槽/幸运环/销毁回调可写入新局，甚至使新局提前结算。

本 MR 仅修改 `MarbleManager.cs`：复位先递增局代次，再停用并 Destroy 已跟踪球的根节点；OnInit/DeInit 统一走 ResetState；各球回调只接受当前局代次且状态为 Gaming。正常最后一球的落点、环次数和结算顺序保持原路径。

验证：

- fresh master 的整个真实 MarbleManager 源编入回归 harness；原红例复现旧球使未发射新局结算为 slots[6]/collide[0,1]。
- 同一套 13 项源码生命周期回归：master 8 项失败，修复后 13/13 通过；独立审查额外扩展 4 项后 17/17 通过、无阻断项。包含单/多球正常结束、奖励计数、缺槽补 0、watchdog、旧回调、重复 Reset、OnInit/DeInit、取消剩余发射、fake-null 和帧末延迟 Destroy。
- 修复单源针对当前真实客户端依赖 DLL 的 C#9 编译通过；`git diff --check` 通过。未构建或修改共享主工作区。
- 独立空工程 Unity Play 原生生命周期探针 9 项通过：watchdog 同步停用及帧末销毁、旧委托在新 Gaming 的隔离、正常最终球结算、OnInit/DeInit 重复复位、模板保留。探针直接编入真实完整 Manager/Launcher/Marble 源，实际 Unity/UniTask，薄 TFW plumbing；Kinematic 且 simulated=false，不模拟碰撞或原卡点物理过程；未加载 GameMainLogic/GameBoot 或玩家对象。

范围：仅清理 manager 已跟踪球，不进行场景扫描；旧版已丢失引用的残球不做一次性追扫，不声明热载原地恢复。客户端更新冷启后的新流程不再经这些 Clear 丢掉受控引用。

本 MR 修复的是已复现的跨局回调污染。另案数据核查显示原玩家四局有发奖记录，但是否足额、是否降档与具体损失尚未证明；原玩家截图对应的卡球物理原因也未证明；不涉及补数、活动奖励配置或服务端逻辑。没有合并或部署。ActivityMarbleCondition（!4845）及 Text（!4846）独立处理。
