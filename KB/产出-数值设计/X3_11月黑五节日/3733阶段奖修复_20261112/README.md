# 3733 黑五限时抢购 · 阶段奖表现修复（11-12，linkang-ad）

- **问题**：FlashSale.prefab 没有 StageProgress 节点，线上一直走代码「临时拼装版」（贴窗口底），进节日页签容器后被底部页签条盖住：领取钮看不见、无进度条。配置/服务端无问题。
- **修法**：照现役福箱 101047「额外奖励」条——UIActvCrafting.prefab `Root/Animation/OtherReward` 整块复制成 `StageProgress`（960×150，底中锚 y=195，贴页签条上沿），代码改契约 + 进度条 + 3 档均分 + BoxGroup 宽度代码设（无 ContentSizeFitter，不设 Slider 0 宽）。
  - 被否方案：加冕 106031 是竖排列表，塞不进页签条上的窄条；只改代码挪临时版（方案 B）仍无进度条。
- **MR**：!5451 → dev_festival，分支 `fix/flashsale-stage-progress-df-20261112`（39e587fecc3 代码 + 568a0d1868e prefab）。只动客户端。
- **实机**：本地服 3080 测试号 32448，金砖真实购买 10 份（跨 UTC 02/10 两场，leader 批跳时间），2/5/10 三档 FlashSaleStageClaimAck errCode 0。
  - `_FINAL_3733阶段奖_买到2-5-10领取前后.mp4`（191s 连续录屏）· `阶段条特写.jpg`（7 个状态）· `并排_福箱现役vs抢购修后.jpg` · `服务端回执.txt`
- **本地造数据法（复用）**：本地没有「模拟购买」GM（GMCashGiftDeliverySimulate 不带 giftID，不计活动侧）；用 `GMAddInnerCurrency` 加金砖后在客户端点 `BtnBuy/UIBtnCurrency` = 金砖直接支付、走真实发货。抢购每场每档限 1，9 档/场。
- 过程稿：`D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日\3733阶段奖修复_20261112\`（rec.py 录屏脚本、build_prefab.py 复制节点脚本）。

## 搬 dev（11-12）
- MR !5456 → dev，分支 `fix/flashsale-stage-progress-dev-20261112`（WT `D:\X3Worktreeslashsale-stage-dev-20261112`），commit 990cb1de388 + 6b9d7cb3055（cherry-pick 39e587fecc3/568a0d1868e）。
- dev tip 7ad22954e71 上 StageReward.cs / FlashSale.prefab / UIActvCrafting.prefab 与 df 改前 blob 一致 → 结果与 df 版逐字节相同；离线编译 0 错。dev 合并需有权限的人。
