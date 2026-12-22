# AI-44016 原生运行阶段交接

受众关心：遮挡是否真实、证据边界是什么、下一步可以安全改哪里。

## 结论与证据入口

原生Unity PreviewScene两尺寸均复现普通跑马灯压住远航次数和加号。FINAL为 native_before_v13 的两张PNG和native_results.json；机器核验与边界见conclusion.json。本目录为复制归档，E工程/原工作目录均保留。

目标d4c6627，直接调用fresh原源PositionRunTip整方法与原常量，未调用旧GameMainLogic布局。包装源码最初清单SHA采用LF、当前文件CRLF，已做逐字方法+常量比较及LF/原始字节双指纹，逻辑一致。

276原资产/源码复核：只有EventTriggerListener.cs的测试enum去重适配（类实现未变）；全部Prefab/meta/资源指纹与固定版本相同。162条贴图/字体/原字号/颜色绑定按原YAML恢复，GUID+fileID逐项解析；LegacyRuntime.ttf对应原内置font GUID/fileID10102。不是代替图或伪叠框。源码/DLL/互操作调整/应用记录均归档。historical中的白块v6/旧字号v11仅排查历史，不作最终视觉证据。

1920高：背景y1690..1820，次数/加号y1715.5..1770.5；2400高+108安全区：背景y2062..2192，次数/加号y2087.5..2142.5。两者均真实重叠。

这是受控PreviewScene：固定viewport/safe area/TopResource可见状态/示例字符串，未跑真实WndMgr注册/IsActive链，不是线上玩家会话或完整页面验收。36条采集错误均为缺失本地化包/配置加载，完整原始错误保留；任务业务数据/本地化未初始化，不能报整游戏零错误或实机验收通过。

## 决策与待办

向下挪过次数区的方案已否决：会遮个人任务标题/刷新与首行，见上级independent_plan_review_20261102.json。未改产品。

“Board打开暂缓普通横幅，关闭按原队列恢复、保留Priority/过期规则、Wonder不变”待用户回答。确认后做最小fix与红绿回归：活动打开时已有横幅、新到条目、Wonder、到期、关闭恢复、已有资源栏保护、不同尺寸/安全区、次数和加号可点击及连续画面。弹珠MR4845世界/海域/默认3页完整原生交互仍待验；已有方法回归不等于通过。

## 可复用原生入口

跑马灯工程 E:\x3-gui-runtime-20261102，Unity2022.3.61f1c1，入口ProbeNative.MarqueeProbe.Run。参数：-batchmode -quit -noUpm --burst-disable-compilation -projectPath E:\x3-gui-runtime-20261102 -executeMethod ProbeNative.MarqueeProbe.Run -logFile <新日志> -screen-width 1080 -screen-height 2400。Run覆写E工程native输出，重跑前先复制留证。此工程含旧大框架（版本指纹见relocated_framework_manifest），只运行PreviewScene，**禁止进入Play**，避免GameBoot RuntimeInitializeOnLoad。fixture源码在fixtures。

生命周期另用纯空壳工程 E:\x3-marble-lifecycle-20261102，入口NativeLifecycleHost.Run，源码fixtures/NativeLifecycleHost.cs。插件仅真实UniTask.dll + UnityEngine.UI.dll，无GameBoot/GameMainLogic；进入空场景Play后Assembly.LoadFile加载standalone真实Manager/Launcher/Marble探针。参数：-batchmode -noUpm -projectPath E:\x3-marble-lifecycle-20261102 -executeMethod NativeLifecycleHost.Run -logFile <新日志>，起始不加quit。Host拒绝覆盖已有输出；重跑先把Output常量改为新绝对路径，保留旧结果。

生命周期9项passed及五源/DLL指纹见lifecycle_verification.json，完整原始结果/编译清单在pinball_stuck_review/fix。仅受控kinematic生命周期、真实帧末Destroy与晚回调隔离，不是卡点物理复现或玩家奖励核账。结果完成后Editor进入Shutdown/License断链但进程滞留，已精确校验project命令行后关闭自有PID20940；不宣称自然exit0。共享Editor/主仓WIP未操作。
