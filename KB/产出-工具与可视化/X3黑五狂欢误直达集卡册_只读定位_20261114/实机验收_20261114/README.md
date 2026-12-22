# 黑五狂欢 HUD 入口误直达集卡册：修复与实机验收（FINAL）
- 根因：HUD 组168 代表活动取遍历到的首个活动（字典顺序），恰为集卡册入口 AO106113 → `UIGiftPack.cs:536` → `OpenActivityPanel` → `TryOpenStandaloneActivityWnd` 直开集卡册；!5505 面板内防护走不到。详见上级目录 `报告.md`。
- 修法：组入口直接 `WndMgr.Show<UIActvMainPanel>(GetUIActvMainPanelData(id,true))`；单活动/日历/红点直达不变。副作用：独立窗口活动（远航赛/陨潮/与她同游）若配进 HUD 组，组入口改开活动中心。
- df：!5580 commit 950cb62f43e，已合 e52bac92fe8（11-14）。dev/master：master !5584（65d17f9b0c4）已合（zouhanling 11-14 13:29，6aa3c545af7）；dev !5585（b9ccde3a7f3）待合。线上需 DLC。
- 验收（FINAL）：`HUD黑五狂欢_首次连续验收.mp4`（47s，步骤时间点见 steps.json）a 首次进活动中心 / b 页签进册 / c 再点仍进活动中心 / d 福箱、积分页签正常，全过；leader 抽帧见 `leader抽帧/`。共享主仓已逐字节还原（restoration-receipt.json）。
- 验收项 e（11-14）：当前 HUD 4 个组入口代表 150→107002 / 168→106113 / 173→100653 / 153→106532，没有独立窗口活动，副作用现在不触发。
- 未核：真机包。共享 Unity 验的是 df+修复；master !5584 合入并出 DLC 后，交 QA 在手机点一次「黑五狂欢」确认。
