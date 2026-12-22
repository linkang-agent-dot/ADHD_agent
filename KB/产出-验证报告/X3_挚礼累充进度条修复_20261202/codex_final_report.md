圣诞挚礼中央重复进度条已修复，顶部进度保留。修复已提交并通过共享 Unity 实机验收，**共享环境的文件已还原，但 Editor 原版程序集重载未通过**。

### 1. 已提交

- 分支 `fix/cumrecharge-festival-progress-df-20261202`
- Commit `b62e88d81982ef3c2f1b134294785fab620a331c`，已核验远端 SHA 一致
- [MR !6509](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6509) → `dev_festival`，非 Draft，未合并
- 目标分支 Framework、GameMainLogic 离线 CSC 均为 **0 错误**

### 2. 实机验收

原先只隐藏了 `Progress` 的透明度，进场动画会把它写回可见，Idle 路径也会重新激活父遮罩。修复后节日模式停用整个 `MaskPop`，同时移除它对点击的拦截。

| 检查点 | 结果 |
|---|---|
| 圣诞挚礼 `10072147` 首开 | 顶部显示 `0/8,000`，人物中央无遮挡，遮罩不拦点击 |
| 模拟充值与重开 | 顶部更新至 `1,200/8,000`，重开后保持，中央进度条未再出现 |
| 普通累充 `101108` | 用本地通知快照在同一池化窗口验证，10 个档位、进度条及弹窗均恢复，弹窗可关闭 |

[32.63 秒连续录屏](sandbox:/C:/ADHD_agent/KB/产出-验证报告/X3_挚礼累充进度条修复_20261202/CumRecharge_3080_Review.mp4) · [修复前后对比](sandbox:/C:/ADHD_agent/KB/产出-验证报告/X3_挚礼累充进度条修复_20261202/Before_After.png) · [验收 README](sandbox:/C:/ADHD_agent/KB/产出-验证报告/X3_挚礼累充进度条修复_20261202/README.md)

### 3. 风险与未做项

[还原回执](sandbox:/C:/ADHD_agent/KB/产出-验证报告/X3_挚礼累充进度条修复_20261202/restoration-receipt.json) 为 **`passed=false`**。主仓 58 条状态逐字节一致，GameBoot SHA256 一致，3080 配置已还原并 reload，临时活动已清理。Unity 已退出 Play，锁已带阻塞说明归还 `leader`。原版程序集重编卡在 IL 后处理，**再次使用共享 Unity 前需先确认原版编译恢复**。

黑五挚礼 `100657`、套装橱窗及榜单仅做代码路径核对，未单独实机。MR 留待 Leader 复检和 GPT 代码审查，不自合。