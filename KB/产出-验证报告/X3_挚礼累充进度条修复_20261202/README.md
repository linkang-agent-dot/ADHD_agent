# 圣诞挚礼累充进度条修复

圣诞挚礼顶部进度保留，人物中央的重复进度条和其遮罩点击区已关闭。普通多档累充仍保留原有档位及进度弹窗。

## 改动与编译

- 分支 `fix/cumrecharge-festival-progress-df-20261202`，基线 `0c43ae8abd937bc551268499ebb7afe8c45aab52`，提交 `b62e88d81982ef3c2f1b134294785fab620a331c`。MR [!6509](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6509) 指向 `dev_festival`，非 Draft，未合并。
- `ApplyFestivalSkin` 原先只隐藏 `Root/Animation/MaskPop/Progress` 的 CanvasGroup。进场 clip `UiCumRechargePopProgress` 会在 0.167 秒内把 Progress.alpha 从 0 写到 1。普通的 Idle 播放路径也会激活 MaskPop，其 clip 本身不写 progress alpha。只改 alpha 也不能禁用 MaskPop 的兄弟遮罩子节点。
- 节日模式并入已有模式拦截。刷新、进场、回焦与充值共享该拦截，退窗杀掉待播 tween 并关父节点。普通累充回到活动时恢复 CanvasGroup 和页签状态。未改 prefab、动画、协议或正式活动配置。
- 离线 CSC 对齐了目标分支 Framework 源码与 TGS SDK 6.11.24。Framework 和 GameMainLogic 都是 exit 0、0 errors。警告分别 15、307。实际运行使用 2680 共享 Unity 原生重编，不替换 DLL。

## 本地 3080 试验

新测试号 33090，已跳过引导。[连续录屏](CumRecharge_3080_Review.mp4) 32.63 秒，左游戏右步骤，287 个真实源帧、平均 8.9 fps，成片 30 fps、H.264、2000×1740，完整解码无错误。[修复前后同位置对比](Before_After.png)。

| 检查点 | 实机结果 |
| --- | --- |
| 10072147 首开 | 顶部仍为 0/8,000，中央进度条不显示。MaskPop inactive，Progress.blocksRaycasts=false，子树无活跃射线目标。 |
| 10072147 充值刷新与重开 | 3080 GM 推真实任务进度至 1,200，再由客户端桥模拟充值展示事件。顶部 1,200/8,000，重开仍在，MaskPop 不出现。没有购买或领奖。 |
| 101108 普通回归 | 3080 开出的普通实例没自动推给测试号。通过本地通知快照和真实 101108 配置打开同一池化窗口实例。10 档、0/50 进度和遮罩均恢复，调用原点击处理可关闭遮罩，档位保留。 |

历史前图用 12 月 1 日第 1 包验收的左侧游戏画面。运行时对照只判定中央遮罩和顶部进度。两轮 3080 环境的活动页签图标、顶栏入口和倒计时可能不同，产品提交未改任何美术。

## 还原与边界

- [还原回执](restoration-receipt.json) `passed=false`。主仓 HEAD `58a3eb22553517d32a323650d37de37eedd8c83d`，58 条状态逐字节相同，原 58 个文件与 GameBoot SHA256 一致。临时覆盖文件及本机 3080 配置还原，临时活动实体已删除，服务已 reload。Unity 退出 Play，锁已还给 leader。Editor 的原版程序集重编卡在 IL 后处理。Leader 已接管锁，需先恢复原版编译再使用共享 Unity。运行时程序集 MVID 同入场基线 `false`。
- 黑五挚礼 100657 核对为同一 FestivalSkin 分支，未单独录屏。套装橱窗与两种榜单仍走原有抑制条件，未逐页实机。
- 待 Leader 复检 + GPT 代码审查后合并，禁止自合。未操作 Jenkins 或 iGame。

原始帧、ActivityMeta 核验和审计日志在 `D:/CodexEvidence/X3CumRechargeFix_20261202`。
