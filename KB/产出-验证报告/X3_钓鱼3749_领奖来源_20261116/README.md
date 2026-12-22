# 钓鱼3749｜图鉴领奖只展示道具

已提交 `ba54a8865930d073c4ce4b04cd2a28cc7537f2c7`，分支 `local/df-20261114`。未推送、未合MR。本次只提交三文件修复，主仓原有未提交修改保留。

## 原因与实现

图鉴 UiFishingAtlas.OnReward 原来把奖励转成 FishingGameReward 后复用 UiFishingResult，但窗口无来源区分，导致无条件出现“获得鱼币0 / 额外奖励0”。

- FishingGameUIData：新增 FishingGameResultSource / ResultSource，默认 ActivityReward；以后复用该窗的非钓鱼领奖默认不显示钓鱼专属摘要。
- UIActivityFishGame.ShowResult：真实钓鱼与后续升级提示两个入口显式传 FishingCatch。
- UiFishingResult.OnShown：每次按来源设置普通/升级摘要组显隐。普通组 PointInfo 包含 B2Divider，整组隐藏同时去掉分隔线；缓存切换会正确恢复。FitNormalResult 将非钓鱼面板额外留白从480收至280，正常钓鱼480保留。奖励数据和到账逻辑未变。

## 新鲜验证

客户端离线全量7627源/343引用：exit0、0错误（305条警告，详日志）。共享Unity真实重编hasErrors=false，MVID记录见editor-after-reload.json；未使用离线DLL替换。

改前图鉴真实领取217700053、改后真实领取217700054，都是9201070鱼饵×3。截图分别为before-proof.png / after.png；后者来源ActivityReward，两行及B2Divider不可见，面板840→640。首轮真实领奖过程录屏在工作目录before-raw.mp4，同一未关闭弹窗补取改前截图，无重复请求。

展示层边界（非真实领奖、不改服务端数据）：FishingCatch鱼币0保留两行，升级提示版保留；同缓存切回ActivityReward两行及分隔线隐藏。真实正常钓鱼再跑一轮，来源FishingCatch、CatchCount=1：鱼饵1983→1982，鱼币100192→100194，pending0，正常收获卡、返回待机通过。截图catch-card-65.png取首次结果事件后0.65秒的真实连续录屏帧，避免资源异步加载初帧误当收获完成画面。

拼图UIActvPuzzle、每日补给UIActvDailySupply、成就UIMonopolyAchievementPkg和存钱罐UIMonopolyPigBanck静态调用扫描没有复用UiFishingResult；不改它们各自领奖流程。本轮没有另行购买它们的礼包。

## 接管入口

工作目录E:/X3FishingRewardSource_20261116；source-receipt关联本轮实际测试源码SHA，baseline保存改前源码，own-change.patch只含本次改动。正常钓鱼入口必须显式设置FishingCatch；非钓鱼保留默认ActivityReward，不能改成按奖励是否为零推断。共享Unity当前留在同一QA32693/3080的钓鱼主界面。配置、服务端和媒体未改。
