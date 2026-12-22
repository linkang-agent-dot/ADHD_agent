# R5-b 服务端/客户端核心机制程序改造派单（紧接 R5 完工后执行）

> **工作目录**：`E:\X3Worktrees\xmas-cannon-nikke-df-20261212`（分支 `feature/xmas-cannon-nikke-df-20261212`，Draft MR `!7210`）。
> **严格边界**：以下 **仅包含程序逻辑与配套协议/UI 改造**；数值线负责的 5 项配置数值（Reward `5130107~5130113`、每日弹药礼包 5 档、累充克隆 `103795`、积分档 `7w~760w`、排行门槛 `120w/15w`）**不归本单修改，严禁越界改动数值表项**。

---

## 1. 自动炮击按特权分档 + 开关计时协议（U51）
- **分档规则（按买到的最高档算，不叠加；文案一律带「本期活动」防误解）**：
  - 未买：0 秒（不可开启）
  - 初级 `251301`：本期活动每日 **5 分钟**（300 秒）
  - 进阶 `251302`：本期活动每日 **30 分钟**（1800 秒）
  - 至尊 `251303` 及一键全购：本期活动**全期不限**
- **计时与重置规则**：
  - 开着才计时，关掉就暂停；
  - 每天 0 点清零已用时长，**跟每日免费发数（`freeRoundsDay`）一起重置**（跨天时若仍处于开启态，自动结算昨日并把新的一天已用置 0、开始时间重置到当日 0 点或当前时间）。
- **服务端改造（`ActivityMeta.XmasCannon.cs` + 对应 proto / DB 持久化数据结构）**：
  - 持久化字段新增「今日已用时长（秒，如 `autoFireUsedSec`）」和「本次开始时间（时间戳，如 `autoFireStartedAt`，0 表示当前已暂停/关闭）」；
  - 新增一个客户端请求：**自动炮击开 / 关请求**（如 `CannonAutoFireReq / Ack`，参数 `bool enabled`）：
    - 开启时：校验非全期且今日剩余 > 0（或全期不限），记录 `autoFireStartedAt = now`（若已在开启态幂等返回）；
    - 关闭时：若 `autoFireStartedAt > 0`，累加 `now - autoFireStartedAt` 到 `autoFireUsedSec` 并清零 `autoFireStartedAt = 0`；
    - 射击/定时/同步状态时：若正在开启且达到当日上限，自动结算关闭并下发剩余 0；玩家离线或离开界面/重新拉状态也能准确结算不偷时、不漏扣；
  - 状态同步结构（`CannonPlayerState` / Sync）新增下发：**「今日剩余秒数（`autoFireRemainingSec`）」**（以及当前 `autoFireActive` 与是否本期全期不限 `autoFireUnlimited` 或沿用 `autoFireExpires` 表示全期不限）。
- **客户端改造（`UIXmasCannon.cs` / `UIXmasCannon.Hud.cs` + 多语言文案）**：
  - 判断是否有自动炮击资格改为：**「全期不限 或 今日剩余秒数 > 0」**；
  - 点击自动炮击按钮时向服务端发送开 / 关请求；关闭后暂停计时，退出界面或额度耗尽时同步发关闭/停止自动开火；
  - 按钮下方显示当日剩余倒计时（如 `04:32` / `29:15`）或 `本期永久`；耗尽自动停火并弹出特权升档提示；
  - 特权弹窗三档说明文案同步明确写明「本期活动每日 5 分钟 / 本期活动每日 30 分钟 / 本期活动永久」（中/英/德全补）。

## 2. 幸运池改跨服并直接复用 X3 推币机 `LuckyDrop` 实现（U52 + 17:43 拍板跨服）
- **核心参考与复用**：直接参照并复用 X3 推币机现成跨服幸运池代码与配置表体系：
  - `server/CenterServer.Hotfix/CrossServerActivityMeta/LuckyDrop/HotUseCase.cs`
  - `server/GameServer.Hotfix/PlayerMeta/Activity/CoinPusher/LuckyDrop.cs`
  - `gdconfig/tsv/LuckyDrop__LuckyDrop.tsv`（为圣夜截击活动 cfgID `10072513` 增配一行，或通用适配 `TRIGGER_TYPE_XMAS_CANNON`）
- **机制细则**：
  1. **跨服共池（Center 权威态）**：挂在 `CrossServerActivityXmasCannonMeta` 持久化中（`double luckyDropCnt` + `luckyDropMustNum` + `luckyDropPool` 含最近 5 条跨服中奖记录），通过 P2C/C2P 同步池子快照与记录到同组各 GameServer；
  2. **免费弹不进池**：仅消耗真实冰晶炮弹道具的射击才触发幸运池累加与抽奖，免费弹跳过；
  3. **进池衰减阶梯（表驱动 `InProb`）**：沿用推币机 `0→3000(30%) / 201→2000(20%) / 301→1500(15%) / 401→1000(10%) / 501→700(7%) / 601→500(5%) / 1001→300(3%) / 1501→100(1%)`；
  4. **中奖概率、分池与上限**：
     - 单发绝对概率：未买过礼包 `0.012%`、买过礼包 `0.024%`（兼容十万分位精度 `12/100000` 与 `24/100000`，同时保留 `MaxPeriodPopCnt = 3` 每人每期最多中 3 次）；
     - 中奖瓜分比例 `ItemProb = 5000`（拿走当前池子 **50%**，池子不足 1 发不出）；
  5. **保底**：表配 `MinMust = 10000`、`MaxMust = 20000`，全服每 1 万~2 万发必开一次。

## 3. 飞艇改跨服共享血量 + 总榜改跨服榜（U56，替代作废的 U53）
- **核心参考**：`server/CenterServer.Hotfix/CrossServerActivityMeta/CoinPusher/`（`Timer.cs`、`Monster.cs`、`CrossServerActivityCoinPusherMeta`）以及 `gdconfig/tsv/CoinPusher__CoinPusher.tsv` 的 `6511` 跨服版。
- **架构迁移**：
  1. **飞艇上收 Center**：参照 `CrossServerActivityCoinPusherMeta` 新建跨服飞艇模块（如 `CrossServerActivityXmasCannonMeta`）：同组所有服共同攻打同一艘飞艇，血量、存活计时（3 分钟）、刷新计时（4.2 秒）、每 3 艘出一艘改造型（伤害 ×2）、谁打出最后一击（尾刀）全部由 Center 权威托管；
  2. **GameServer 职责收敛**：`ServerActivityXmasCannonMeta` 不再维护本服独立飞艇血量/刷船状态，改为向 Center 转发开炮伤害请求、接收 Center 广播/回包的飞艇快照与击沉/撤退/尾刀结算通知、执行本服个人掉落/参与奖/尾刀奖/本服日榜，并将最新跨服飞艇与跨服幸运池快照推送给客户端；
  3. **首艘血量（照 `GetOriginBlood`）**：活动开始后 30 秒收集同组各服上报的 DAU（合服按 `GetTotalDau` 去重求和），计算 `TotalDAU × 初始系数` 并卡在 `[下限, 上限]` 之间后出第一艘船；
  4. **下一艘血量（照 `OnTimerMonsterRefresh`）**：上一艘被击沉则 `× 提升系数(10500/10000)`，逃跑则 `× 降低系数(8000/10000)`，结果再卡 `[下限, 上限]`；**与推币机一致，没人打也照常 ×0.8，靠下限 `100,000` 兜底**（原「没人参与不衰减」作废）；
  5. **配置改造**：`ActvCannonTarget` 照推币机 `InitialHP` 新增一列，格式 `[初始系数, 下限, 上限, 提升系数万分位, 降低系数万分位]`，填入 `2500|100000|3000000|10500|8000`；原 `HP`、`SinkHPPct`、`RetreatHPPct` 三列弃用；
  6. **排行榜拆分**：总榜 `105131` 改为跨服榜（照推币机跨服榜机制，由 Center 汇总），日榜仍维持本服；
  7. **幸运池统一跨服**：按第 2 节直接挂 Center 复用推币机 `LuckyDrop` 体系，与跨服飞艇共享同一 `CrossServerActivityXmasCannonMeta`。

## 4. 每日免费发数：10 → 20 且改为配置读取（U54）
- 去掉 `ActivityMeta.XmasCannon.cs:12` 中写死的 `private const int DailyFreeRounds = 10;`（以及客户端所有写死 `10` 的显示）；
- 改为从 `ActvCannon` 配置字段读取每日免费发数（若配置表已有字段直接复用并改为 `20`，若暂无字段则在 `ActvCannon__ActvCannon.tsv` 增配字段并设默认值 `20`，代码兜底默认值同步为 `20`），状态中同时下发或客户端同读配置上限以正确渲染 `今日免费 x/20`。

## 5. 幸运奖池开奖动画弹窗 + 非中奖者横幅广播（U55）
- **严格分对象展示（直接复用推币机现成方案）**：
  - **中奖本人（`winner.playerId == selfPlayerId`）**：直接复用 `client/Assets/Scripts/UI/CoinPusher/CoinPusherAwardTips.cs`（`TipType == LuckyDrop` / `m_AnimationCoinLucky` + `ItemUnitView` + `UIResourceFlyMgr` 飞回资源栏），换皮圣诞冰晶宝匣与「瓜分幸运奖池 50%」文案；
  - **非中奖的其他玩家（`winner.playerId != selfPlayerId`）**：**不弹窗、不打断操作**，直接走推币机同款 `MarqueeMgr.SendMarqueeToServer` 顶部跑马灯横幅广播（如「恭喜 {玩家名} 触发幸运大奖，获得 {数量} 冰晶炮弹！」）。
- **复用排查优先**：先搜 `client/Assets/Res/UI/Prefab/CoinPusher/` 及通用奖励展示窗看是否有现成幸运大奖开奖动效 prefab/脚本；有则复用换皮圣诞冰晶宝匣，无则在 `UIXmasCannon` 下做成独立层级弹窗（挂 `CanvasGroup` 做平滑渐入渐出，复用原生 `UIItemTemplate`）。
- **本人开奖动画与交互流程**：
  1. 仅本人触发幸运奖池开奖（单发命中或全服保底命中）时自动弹出（若正处于自动炮击中，弹窗展示期间不丢状态、收下/关闭后平滑继续）；
  2. **三段式开奖动效**：
     - 阶段 1（`0.0~0.45s`）：暗罩平滑渐入 + 背景金红/冰蓝光芒射线旋转 + `XmasCannon_Icon_LuckyJackpot.png` 宝匣放大抖动蓄力；
     - 阶段 2（`0.45~1.2s`）：闪白爆开冲击环 + 粒子火花迸发 + 「幸运大奖！」金光大标题弹入 + 获得的冰晶炮弹数从 0 滚动递增到实际中奖数（附副标「瓜分幸运奖池 50%」，下方用原生 `UIItemTemplate` 展示冰晶炮弹与数量）；
     - 阶段 3：保持微光呼吸，底部显示「点击任意位置继续 / 收下奖励」，点击后平滑淡出并飞入/刷新右上冰晶炮弹余额；同步播放幸运大奖音效。
  3. **多语言同步**：中/英/德补齐开奖弹窗与非中奖者横幅提示文案（`TXT_XmasCannon_LuckyPopupTitle`、`TXT_XmasCannon_LuckyBroadcastBanner` 等，0 内部词）。

## 6. 验证要求
- 补齐服务端单元测试/本地实机回归验证：
  - 自动炮击初级 5min / 进阶 30min / 至尊不限 + 开关暂停计时 + 跨天清零；
  - 幸运池免费弹 0 进池 + 付费弹 30% 及 201~1501 档衰减 + 0.012%/0.024% 概率与 50% 分池 + 单人 3 次上限 + 1w~2w 保底必开；
  - Center 跨服飞艇全链路：30 秒 DAU 收集去重算首艘血量（`2500|100000|3000000|10500|8000`）、同组共享血量/存活 3 分钟/刷新 4.2 秒/每 3 艘改造型×2、击沉 ×1.05 与逃跑（含无人打）×0.8 且严卡 `[100_000, 3_000_000]`、尾刀归 Center 判定；总榜 `105131` 走跨服榜、日榜与 P2 幸运池留本服；
  - 每日免费发数配置读取 `20` 生效并在主屏正确显示 `20/20`；
  - **实拍「幸运奖池开奖动画弹窗」截图（`R5b_幸运开奖弹窗.png`）与开箱动画录屏片段**。
- 客户端与服务端全量编译 0 Error，提交到 `feature/xmas-cannon-nikke-df-20261212`（保持 Draft MR `!7210`）。
