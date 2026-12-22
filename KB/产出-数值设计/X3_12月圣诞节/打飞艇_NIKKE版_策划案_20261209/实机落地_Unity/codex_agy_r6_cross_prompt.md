先读错题本：`C:\ADHD_agent\KB\方法论\活动程序开发\X3活动UI复刻换皮错题本.md`、完整用户原话台账 `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\实机落地_Unity\用户原话台账_1215验收.md`（重点落实 `U52`、`U55`、`U56`）和最新终审通过的 UI 基线（`4292a050258`，严禁破坏已 9/9 清零的 UI 布局！）。

# 派单 R6-cross（agy · 圣夜截击跨服飞艇 + 跨服幸运池复用推币机 + 本人开奖动画弹窗/他人跑马灯 + 日榜/总榜双入口）

> **工作目录**：`E:\X3Worktrees\xmas-cannon-nikke-df-20261212`（分支 `feature/xmas-cannon-nikke-df-20261212`，基线 `4292a050258`，Draft MR `!7210`）。
> **严禁操作**：
> 1. 严禁合并 MR、严禁去掉 Draft、严禁碰 `!6206` / beta / iGame / Jenkins / hotfix；
> 2. **严守数值线边界**：严禁越界修改数值线负责的 Reward `5130107~5130113`、每日弹药礼包 5 档、累充克隆 `103795`、积分档 `7w~760w`、排行门槛 `120w/15w`、以及 `U58` 日榜行军皮肤/特效/万能信物道具配置；
> 3. **严禁破坏已通过第 4 轮独立盲测 9/9 「无」的 UI 布局**（双列 `112px/972px` 中轴、X3 原生顶部 `UITopResource`、红血条、纯白连击条、等待时钟 70px 净空等）；
> 4. C/D/E 任意磁盘剩余空间全程 ≥ 3 GB；所有新交付产物写到 `E:\KB_录屏过程稿_fromD\圣诞打飞艇_Stage4_20261214\R6_cross_验收交付\`。

---

## 一、飞艇改跨服共享血量 + 总榜 `105131` 改跨服榜（U56 · 照搬 X3 推币机跨服 BOSS `6511`）

**必读参考代码**：
- `server/CenterServer.Hotfix/CrossServerActivityMeta/CoinPusher/`（`Meta.cs`、`Timer.cs`、`Monster.cs`、`HotUseCase.cs`）
- `server/GameServer.Hotfix/ServerActivityMeta/CoinPusher/`（`Meta.cs`、`Monster.cs`）
- `gdconfig/tsv/CoinPusher__CoinPusher.tsv`（第 22 行 `6511` 跨服版）

**改造要求**：
1. **飞艇上收 Center**：参照 `CrossServerActivityCoinPusherMeta` 新建跨服飞艇模块（`CrossServerActivityXmasCannonMeta` + 对应 Center 实体持久数据结构）：
   - 同组所有服共同攻打同一艘飞艇；
   - 血量、存活计时（**3 分钟**）、刷新计时（**4.2 秒**）、每 3 艘出一艘改造型（**伤害 ×2**）、谁打出最后一击（**尾刀**）全部由 Center 权威托管；
   - 原 `ServerActivityXmasCannonMeta` 中本服独立飞艇状态全部改走 Center：`GameServer` 只负责转发开炮伤害请求到 Center、接收 Center 广播/回包的飞艇快照与击沉/撤退/尾刀结算通知、结算本服个人掉落/参与奖/尾刀奖与本服日榜，再把最新快照推送给客户端。
2. **首艘血量（照 `GetOriginBlood`）**：
   - 活动开始后 **30 秒**收集同组各服上报的 DAU（合服按 `GetTotalDau` 方式去重求和），首艘血量 = `TotalDAU × 初始系数`，再卡在 `[下限, 上限]` 之间后出第一艘船（本地单服开服立即启动时注意兼容 `OnStart` 与 `OnActivityTimeStart` 两条路径，避免 pre-start 穿帮或重启丢 timer）。
3. **下一艘血量（照 `OnTimerMonsterRefresh`）**：
   - 上一艘被击沉就 `× 提升系数(10500/10000)`，逃跑就 `× 降低系数(8000/10000)`，结果再卡 `[下限, 上限]`；
   - **与推币机一致，没人打也照常 ×0.8，靠下限 `100,000` 兜底**（原「没人参与不衰减」已作废）。
4. **配置改造（`ActvCannonTarget`）**：
   - 照推币机 `InitialHP` 新增一列，写法 `[初始系数, 下限, 上限, 提升系数万分位, 降低系数万分位]`，填入 **`2500|100000|3000000|10500|8000`**；
   - 原 `HP`、`SinkHPPct`、`RetreatHPPct` 三列弃用（保持导表与代码全线兼容，无报错）。
5. **排行榜拆分与双榜入口**：
   - 总榜 **`105131`** 改为**跨服榜**（照推币机跨服榜机制，由 Center 汇总）；
   - 日榜 **`105130`** 维持**本服日榜**；
   - **客户端补齐双榜入口（22:13 非工作时间自决选 A）**：玩家既能进入「圣夜加冕」查看 `105131` 跨服总榜与阶段奖励，也能在主界面或原生 `UIRank` 中方便切换/查看 **`105130` 本服日榜**（不破坏主界面已 9/9 通过的双列对齐布局，优先利用原生 `UIRank` 多榜 Tab 或在圣夜加冕/排名窗内切出「跨服总榜 / 本服日榜」）。

---

## 二、幸运池改跨服共池并直接复用 X3 推币机 `LuckyDrop`（U52 · 17:46 用户选 A 锁死）

**必读参考代码与配置**：
- `server/CenterServer.Hotfix/CrossServerActivityMeta/LuckyDrop/HotUseCase.cs`
- `server/GameServer.Hotfix/PlayerMeta/Activity/CoinPusher/LuckyDrop.cs`
- `gdconfig/tsv/LuckyDrop__LuckyDrop.tsv`（`106502` 行）

**改造要求**：
1. **挂 Center 跨服共池**：复用推币机 `LuckyDrop` 跨服奖池权威态架构（`double luckyDropCnt` + `luckyDropMustNum` + `luckyDropPool` 含最近 5 条跨服中奖记录），通过 P2C/C2P 同步池子快照与中奖记录到同组各 GameServer，再推给客户端展示当前奖池数；
2. **免费弹不进池**：仅消耗真实冰晶炮弹道具（`9820091`）的射击才参与进池、抽奖与推进保底；每日免费发数（`U54` 20 发）绝不进池、不推进保底；
3. **进池衰减阶梯（读 `CLuckyDrop` 表 `InProb`）**：为圣夜截击活动 `10072513` 在 `LuckyDrop__LuckyDrop.tsv` 增配一行，沿用推币机阶梯 `0→3000(30%) / 201→2000(20%) / 301→1500(15%) / 401→1000(10%) / 501→700(7%) / 601→500(5%) / 1001→300(3%) / 1501→100(1%)`；
4. **单发绝对概率、分池与上限**：
   - 未买过活动礼包单发概率 **`0.012%`**，买过活动礼包（特权或弹药补给任意一档）单发概率 **`0.024%`**（注意推币机默认基数为万分位 `10000`，需为圣夜截击兼容十万分位精度 `12 / 100000` 与 `24 / 100000`，同时不影响推币机原有 `106502/106521~106523` 万分位行！）；
   - 中奖瓜分比例 **`ItemProb = 5000`（拿走池子 50%）**，池子不足 1 发不派奖；
   - **每人每期最多中奖 3 次**（`MaxPeriodPopCnt = 3`）；
5. **全服保底**：`MinMust = 10000`、`MaxMust = 20000`，全服每 1 万~2 万有效发必开一次（开奖后重新在 `[10000, 20000]` 随机生成下一轮保底阈值）。

---

## 三、幸运奖池开奖分人展示：中奖本人动画弹窗 + 非中奖人跑马灯横幅（U55）

**必读参考代码**：
- `client/Assets/Scripts/UI/CoinPusher/CoinPusherAwardTips.cs`（`TipType == CoinPusherTipType.LuckyDrop` / `m_AnimationCoinLucky` + `ItemUnitView` + `UIResourceFlyMgr`）
- `server/GameServer.Hotfix/PlayerMeta/Activity/CoinPusher/LuckyDrop.cs:186-192`（`MarqueeMgr.SendMarqueeToServer`）

**改造要求**：
1. **严格分人展示**：
   - **仅中奖本人（`winner.playerId == selfPlayerId`）**：自动弹出圣诞换皮的 **「幸运大奖开奖动画弹窗」**——直接优先复用 `CoinPusherAwardTips`（`LuckyDrop` 动画窗 + `ItemUnitView` 展示冰晶炮弹与实际获得数 + `UIResourceFlyMgr` 播完飞回右上冰晶炮弹栏），替换圣诞冰晶宝匣与「瓜分幸运奖池 50%」中/英/德文案，同步播放幸运大奖音效；若正处于自动炮击中，弹窗展示期间不丢状态、关闭后平滑恢复；
   - **非中奖的其他玩家（`winner.playerId != selfPlayerId`）**：**绝不弹窗、绝不打断射击**，仅由服务端走推币机同款 `MarqueeMgr` 发全服/同组跑马灯横幅喜报（中/英/德文案补齐，如「恭喜 {0} 触发幸运大奖，瓜分奖池 50% 获得 {1} 枚冰晶炮弹！」）。
2. **历史奖励闭环**：本人触发幸运大奖后同步记入「历史奖励」的「幸运奖」条目（不再仅依赖本地 mock 测试数据）。

---

## 四、编译、单测、本地跨服联调与实机交付清单（写到 `E:\KB_录屏过程稿_fromD\圣诞打飞艇_Stage4_20261214\R6_cross_验收交付\`）

1. **全线编译 0 Error**：
   - `CenterServer` + `CenterServer.Hotfix` 0 Error；
   - `GameServer` + `GameServer.Hotfix` 0 Error；
   - `Unity` 客户端 0 Error；
   - `ExportTable.py`（常态 + 本地开启态）退出码 0；
   - 新增中/英/德多语言 Key 0 缺失、0 内部词。
2. **服务端自动化验证（单元测试 / 隔离测试日志必交）**：
   - 跨服飞艇 DAU 去重求和 × 2500 卡 `[100000, 3000000]`；
   - 击沉 ×1.05、逃跑（含 0 伤害无人参与）×0.8 均严卡 `[100000, 3000000]`；每 3 艘出改造型伤害 ×2；存活 3 分钟、刷新 4.2 秒；
   - 跨服 `LuckyDrop`：免费弹 0 进池不推保底；有效弹 30%→20/15/10/7/5/3/1% 阶梯进池；未买 `0.012%` / 买过 `0.024%` 概率口径；50% 分池；每人每期 3 次上限；10,000~20,000 保底必开。
3. **本地 CenterServer (198) + GameServer (6870) + Unity 实机实拍证据（全部取自最终同一 SHA，隐藏 GM 按钮）**：
   - `R6_01_跨服飞艇共享血量与主界面回归.png`（验证 Center 驱动血量/船号/3 分钟撤离/4.2s 刷新正常工作，且已 9/9 通过的 UI 布局 0 回归！）
   - `R6_02_本人幸运开奖动画弹窗.png`（通过测试/GM 触发本人中奖，实拍 `CoinPusherAwardTips` 圣诞换皮幸运开奖动画弹窗 + 瓜分 50% 炮弹数量！）
   - `R6_03_非中奖玩家横幅广播.png`（实拍非中奖视角仅顶部跑马灯横幅提示、不弹打断性弹窗！）
   - `R6_04_跨服总榜105131与本服日榜105130双榜.png`（实拍两个排行榜均可正常打开、多号排名与奖励页标题正常）
   - `R6_矩形与文本碰撞检查.json`（确认主界面 UI 0 碰撞、0 出屏、左右中轴 0.0px 偏差无回归！）
   - `R6_跨服与幸运开奖实机演示.mp4`（15~25s 带音轨：跨服打船同步 + 触发本人幸运大奖开奖动画弹窗与飞道具 + 双榜查看）
4. **提交并推送**至 `feature/xmas-cannon-nikke-df-20261212`（保持 Draft MR `!7210`），释放共享锁并回报结构化回执。
