---
name: reference-x3-subactivity-tier-claim
description: X3「阶段奖/累计档位」(finishSubItems) 的补标机制与两个会把玩家卡死的坑——加档后"显示得出、领不了"先读这篇
metadata:
  node_type: memory
  type: reference
---

# X3 阶段奖（累计档位）为什么"显示对了却领不了"

2026-09-02 周年福箱(ActvCrafting 组1017/1018)加 6 档英雄阶段奖 + 5000 档皮肤，实证。
适用于所有走 `finishSubItems` 的子活动档位：开箱 Crafting / 转盘 LuckyWheel / 航海 Voyage / 推币机 CoinPusher / 钓鱼 Fishing 等。

## 一、链路（谁负责把一档标成"可领"）

```
玩家做出进度动作(开箱/抽奖/掷骰)
  → 业务 Handler 里 Event.FireEvent(TEventType.OnUpdateActivityXxxCount, activityId, totalCount)
  → ActivityXxxCondition.OnUpdateActivityXxxCount   ← 唯一补标入口
      foreach (subId in ContentIndexIds[group].Vals)   // 导表已按 NeedTime 升序排好
          if (count < cfg.NeedTime) break;             // 遇到没达标的就整体 break
          if (finishSubItems.ContainsKey(subId)) continue;
          FireEvent(OnUpdateSubActivityFinished, ...)   // 写进 finishSubItems 并 Ntf 客户端
  → 领取 CheckCanReceiveActivityReward:
      finishSubItems.ContainsKey(subId) == false → ErrCodeActivityNotFinished
```

**客户端只按配置画档位**（`GetPreviewRewardIds` 走配置表），所以配置一到位界面就"显示对了"；
**能不能领只看服务端 `finishSubItems` 里有没有这个 subId**。两边脱节 = 本篇所有症状的来源。

## 二、☠ 坑1：加档不会自动补标，必须让玩家"再做一次进度动作"

`OnUpdateActivityXxxCount` 是**唯一**补标入口，只在进度动作（开箱请求）里 FireEvent。
**登录 / 服务端重启 / 热更 / 重新导表都不会回溯补标。**
⇒ 活动中期加档，已经跨过门槛的老玩家看得见新档、点了没用；**再开一次箱（1 次即可）就会把所有已达标的新档一次补上**。
⇒ 测试时"配置对了还是领不了"，先别怀疑配置：**再开一次箱试试**。

## 三、☠ 坑2：`allSubActivityFinished` 是粘性标志，会把人永久卡死（比坑1严重得多）

`CheckAllSubActivityFinishedBase` 第一件事就是 `if (activityData.allSubActivityFinished) return true;` —— **只要曾经为 true 就永远短路，不再按新档数重算**。
后果是双杀：
- `OnUpdateActivityXxxCount` 开头 `if (Master.CheckAllSubActivityFinished(activityId)) return;` → 新档永远标不上；
- `CheckCanReceiveActivityReward` → `if (allSubActivityFinished) return ErrCodeActivityAlreadyGetReward` → 直接报"已领取"。

**触发条件 = 玩家在旧配置下把旧档全部领满**（领完最后一档时会重算并置 true）。之后再加档 ⇒ 这批玩家**开箱也救不回来，只能显式清标志**。
代码里已有同款事故留痕：钓鱼活动 X3NEW-2926，注释原文「该标志在 CheckAllSubActivityFinishedBase 入口即短路返回，修正传参无法让存量数据自愈，必须显式清除」。

⇒ **给"正在跑的活动"加档前必须先问：有没有玩家已经把旧档领满？** 有就要一并出清标志的在线修正（参考 `ActivityMeta.cs` 里 LuckyWheel/Fishing 的 OnlineFix 写法）。周年庆是开服前加的档，无存量玩家，安全。

## 四、排查姿势（15 分钟定位法）

1. **看服务端日志的 `UpdateSubActivityInfoNtf`**：它逐条打印被标 finished 的 subId。
   ☠ 判据不是"有没有报错"，而是**该出现的 subId 有没有出现**。
   实例：21:10 只标了 10300/10301/10302，**唯独跳过夹在 150 次与 300 次之间的 10318(200次)** ⇒ 服务端那会儿的档位表里根本没这行 ⇒ 服务端配置是旧的。
2. **用 telnet 脚本控制台直接看服务端内存里的配置**（终极判据，见 [[reference_x3_local_server_truth]] 第三层）：
   `python ~/x3_gm.py '!dump GameCommon.Cfg.CActvCraftingOtherReward.Instance.ContentIndexIds[1017].Vals'`
3. 领取失败的 errCode 分诊：`ErrCodeActivityNotFinished` = 坑1（没补标）；`ErrCodeActivityAlreadyGetReward` = 坑2（粘性标志）。

## 五、附带确认的两条表机制

- `ContentIndexIds` 的顺序由**导表器按 NeedTime 排序**生成（`actvcraftingotherreward_def.py`: `sorted(key=ActivityOrderIds[x])`），
  **不是文件行序、也不是 ID 序** ⇒ 新档 ID 插在哪、写在文件哪一行都不影响 `break` 逻辑，放心追加到表尾。
- `Reward` 组里 `DropType=2` 的行进的是 `RandomIDs`+`Weights`（随机池），不是 `IDs`（必得列表）。
  **权重 0 的随机池行 = 预览照画、永不掉落**，就是"界面显示 x0"的成因（见 [[reference_x3_reward_table_rules]]）。

关联 [[reference_x3_local_server_truth]] [[reference_x3_reward_table_rules]] [[project_x3_anniversary_blockA]]

---

## 五、☠ 坑3：走 `CActvTask` 的档位，**PreTrace 被硬编码成 AFRESH**，任务晚于活动建立就丢历史进度
（2026-09-16 挖孔「海底图鉴」收集里程碑实证）

### 症状
图鉴显示「收集进度 17/40」，底部档位 5/15/25/35/40，**已跨过的 5 和 15 两档点了领不了**。

### 与坑1/坑2 的区别
坑1/坑2 讲的是 `finishSubItems` + `OnUpdateActivityXxxCount`（福箱/转盘/钓鱼那套）。
**本坑走的是通用任务框架 `CActvTask` + `TaskManager`**，链路不同，但病根同源
（客户端按配置画、服务端按自己的数据判）。

### 根因链
1. **`CActvTaskEx.cs` 把 PreTrace 写死**：`public int PreTrace => TaskPreTraceType.AFRESH;`
   ⇒ **配置表 `ActvTask.PreTrace` 那一列是摆设，填 0 也没用**（proto 里字段号 7，注释写着
   「0=账号注册后即计数 / 1=任务开启后才计数」，容易误以为可配）。
2. `CommonTaskUpdater.InitProgress` 的 AFRESH 分支：
   `var initProgress = mStartInitProgressOffset;`（默认 **0**）→ `ModifyTaskProgress(..., 0, true, true)`
   对照 `USE_CURRENT` 分支才是 `GetTriggerData(taskCfg)`（读玩家历史累计）。
   ⇒ **AFRESH = 任务初始化时进度清零，只认之后的新事件。**
3. 触发条件：**活动先开、CActvTask 配置后加**。
   `RefreshActivities` 里没配置就 `continue`（TaskManager 不建、`isNew` 也不清）；
   等配置补上再热更，才建 TaskManager → InitProgress → **进度归零**，
   玩家此前累计的 `AddTriggerData` 全部作废。
4. 客户端进度条读的是**另一套数据**（挖孔是 `collectedTreasureIds` 按 DK 聚合），
   所以「17/40」照常显示 ⇒ 显示得出、领不了。

### 判据（怎么确认是这个坑而不是别的）
- 界面进度数 **≠** 服务端任务进度（前者常来自业务自有集合，后者来自 `AddTriggerData` 累计）
- 活动开启时间 **早于** CActvTask 配置加入时间（查配置 git log / 问程序）
- 档位配置本身没问题（ContentID/TaskType/Count 都对得上）

### 修法
- **框架预留的正解＝`ITaskUpdater.SetInitProgressOffset(int offset)`**（喂给 `mStartInitProgressOffset`）。
  在该活动的 Condition 里把「业务侧已有的历史量」作为 offset 传进去，任务建立时就把历史算上。
  改动局限在自己的 Condition，不动通用框架（改 `CActvTaskEx.PreTrace` 会波及所有用 CActvTask 的活动）。
- **测试环境救急**：跑一次该活动的「进度动作」GM（挖孔是 `[挖孔]一键收集全部宝石(测图鉴)`），
  让计数重新累加上去。⚠️ 会改变测试现场，先问用户。

### 影响面判断（决定要不要急着修）
- **正常上线不踩**：活动开启时配置已在，任务与玩家进度同时从 0 起
- **中途加档会踩**：和坑1 的福箱加档事故同构
- **本地测试必现**：配置几乎总是后加的

### 🔴🔴 上面「坑3」的根因描述有错，以本段为准（2026-09-16 当天订正）

**错在哪**：上文说「`CActvTaskEx.PreTrace` 硬编码 AFRESH、配置表那列是摆设」——**看串了类名**。
那个 `public int PreTrace => TaskPreTraceType.AFRESH;` 在 **`CActvScoreTaskCfg`（积分任务）** 里；
**`CActvTaskCfg` 的扩展没有覆盖 PreTrace**，它用的是 proto 生成的属性（`ActvTask.cs:194 public int PreTrace { get; }`），
**老老实实读配置表**。

**真正的根因＝配置填错**：挖孔那 5 行里程碑的 `PreTrace` 填了 `1`。
```
PreTrace = 0 → USE_CURRENT：任务建立时 GetTriggerData(taskCfg) 读玩家历史累计   ← 该填这个
PreTrace = 1 → AFRESH：进度归零，只认之后的新事件                              ← 挖孔填成了这个
```
全表 772 行里 **396 行填 0、373 行填 1**，两种都在正常使用，是个普通可配字段，不是摆设。

**⇒ 修法是纯配置：把该活动里程碑行的 PreTrace 改成 0，零代码改动。**
（原以为要走 `ITaskUpdater.SetInitProgressOffset` 那条路**实际走不通**：
`TaskManager.GetStartInitProgressOffset` 是 **private 且硬编码 switch**，只认登录类任务，没有对外注入点。）

**判据不变**（上文「怎么确认是这个坑」那节仍然有效），只是**第一落点从「读代码看硬编码」改成「先查配置表 PreTrace 这一列填的几」**——
一秒钟就能判，不用翻代码。

☠ **给自己的教训**：读到 `XxxEx.cs` 这种扩展类里的属性覆盖，**必须确认它挂在哪个 partial class 上**。
一个文件里并排放着 `CActvTaskCfg` / `CActvScoreTaskCfg` / `CActvKvkTaskCfg` 多个扩展，
grep 命中一行就断言"这个表被硬编码了"会看串。同族教训：[[feedback_config_finding_check_referrers_first]]。

### ⚠️ 改完 PreTrace 怎么验：光 reload 配置不一定生效
`PreTrace` 只在 **任务 `InitProgress` 那一刻**被读一次（`CommonTaskUpdater.InitProgress`）。
任务已经建好之后，**reload 配置不会重新跑 InitProgress** —— 和本篇坑1「热更/重新导表不会回溯补标」是同一个机制。
⇒ 改完配置后：
1. 先 reload + 重开界面看一眼（若 `OnStart → RefreshActivities` 恰好重建了 TaskManager 就直接好了）
2. **没变化不代表改错了**，八成是任务没重建 ⇒ 重启服 / GM 重开活动，让活动条件重走一遍初始化
3. 判据：看服务端日志 `ReloadTableNames` 里有没有 `ActvTask.bytes`，以及重开界面后档位红点是否出现
☠ 同步 bytes 到本地服时**别漏 `ActvTask.bytes`** —— 挖孔这类「业务表 + 通用任务表」的功能，
只同步业务表（ActvDigKeys*）会漏掉里程碑那张，表现就是"改了没反应"。

### 🔴 再订正：PreTrace 改对了，但**不是**挖孔那次症状的根因（2026-09-16 实战收尾）

上面「坑3」把挖孔「显示得出领不了」归因到 PreTrace=1。**改完实测仍领不了**，继续取证后确认：
- PreTrace 修复**确实生效了**（telnet 读内存 `CActvTask.I(850210).PreTrace` → `Result: 0`）
- 配置侧全对：`ContentIndexIds.ContainsKey(8501)`=True / TaskType=1430 / Count=5 / ActvOnline.ContentID=8501
- Trigger 实现与推币机**完全同构**，GM 一键收集真调了 40 次
- **但该活动的 `UpdateSubActivityProgressNtf` 一条都没有**；同期其它活动的进度通知正常
- 日志无 `Unsupported Task Type` 告警 ⇒ **压根没走到 `CreateTaskUpdater`**

⇒ **真因在服务端没为该活动建立 TaskManager**（`RefreshActivities` 在某个 `continue` 提前退出），
属服务端代码问题，不是配置能修的。具体卡哪一步需要在三个 continue 点加日志才能定死。

**PreTrace=1→0 的改动仍然保留**：AFRESH 会丢历史进度，配置本身就该填 0，只是它不解释这次的症状。

#### 方法论教训（比结论本身更值钱）
1. **「配置改了没反应」要先分两类**：配置没进内存 / 配置进了但逻辑没跑。
   用 telnet 直读内存一秒区分（见 [[reference_x3_local_server_truth]]），别上来就翻代码。
2. **判「任务框架有没有接管某活动」的硬指标＝该活动有没有 `UpdateSubActivityProgressNtf`**。
   有进度通知 = 框架接管了；一条没有 = 根本没建 updater。比读代码猜快得多。
3. **对照组很重要**：同一份日志里其它活动的任务进度是正常的 ⇒ 框架没坏，是这个活动的接入有问题。
   没有对照组就会误判成"框架 bug"。
4. ☠ **GM「一键收集/一键完成」类指令通常带幂等判断**（`if (!collected.Contains(id))`），
   第二次跑时集合已满 ⇒ **一次 Trigger 都不会投递，测试静默失效**。
   重测前必须先把状态清空（重开活动等），否则会得到"改了还是没用"的假结论。


## ☠ 坑3：同 cfgId 开出两个活动实例 ⇒ 进度分裂（2026-09-22 挖孔图鉴里程碑实证）

前两个坑是「没补标」和「粘性标志」，这是第三种形态：**配置对、进度也对，但你看的那个实例进度不够**。

### 现场
挖孔图鉴收集里程碑（`ActvTask` `ContentID=8501` / `TaskType=1430`，5 档 `Count=5/15/25/35/40`）。
界面显示 **7/40**、第一档门槛 5 已亮绿，但**点了没反应、也没红点**。

### 根因：两个实例并存
| activityId | 来源 | 第一档 `850210` |
|---|---|---|
| `7687519095058857984` | `CreateGlobalServerActivity`（Center 下发，因 `108501` 是 `CrossServerRank=1` 跨服活动）| progress **1** |
| `7688238163568885760` | `CreateNewServerActivity` ← 有人用 `GMAddServerActivityByCfgId 108501` 手动开的**单服**实例 | finished **true** |

玩家界面在 Global 实例上，两个实例各自累各自的进度 ⇒ 分裂。
（`GMAddServerActivityByCfgId` / `GMDeployServerActivity` **都不查重**，见 [[reference_x3_server_activity_duplicate]]。）

### ☠ 判据：界面那个进度数和「能不能领」不是同一个数据源
- 界面 `7/40` ＝ **客户端自己数图鉴格子**（`collectedCount`，玩家维度、跨实例累计）
- 能不能领 ＝ `CheckSubActivityFinished(activityId, subId)` ＝ **该实例**的 `finishSubItems`
- 客户端 `canClaim = finished && !received`，**false 时点击直接不发请求** ⇒ **服务端日志里连领取请求都不会有**
  （别因为"日志没报错"就以为没点到，要反过来想：请求压根没发出去 = 客户端判定不可领）

红点同理：`red.SetActive(finished && !received)` —— **红点和可领共用一个判断**，所以「没红点 + 领不了」必定同源，不是两个 bug。

### 排查四件套（本次实跑）
    # 1 玩家维度的任务计数（不是子活动进度）
    !gm @<uid> GMGetNoParamTaskScore <taskType>
    # 2 服务端内存里的档位配置（确认导表/重启真生效）
    !dump GameCommon.Cfg.CActvTask.Instance.ContentIndexIds[<contentId>].Vals
    # 3 日志：该出现的 subId 出没出现（progress 与 finished 两种 Ntf 要分清）
    grep 'UpdateSubActivityProgressNtf|UpdateSubActivityInfoNtf' <log>
    # 4 直接设子活动进度（比绕 TaskType 精准）
    !gm @<uid> GMAddSubActivityProgress <activityId> <subId> <num> true

### ☠☠ 我这次自己踩的分析错误（比 bug 本身更值得记）
先看到 15:11 的 `progress:1, finished:false` 就断定「双实例导致领不了」，**后来拉全时间线才发现
15:19:19 玩家挖到第 5 个时它自己就 `finished:true` 了** —— 双实例是真的、也确实让数对不上，
但「点了没反应」的直接原因只是**当时进度确实没到 5**。
⇒ **日志要拉完整时间线再下因果，别拿某个时刻的快照当结论**；
   同一个 subId 要把 `progress` 的历次变化按时间列出来看，而不是 grep 到一条就收。

## 六、2026-11-04 海妖阶段奖（ActvType6 单阶段积分榜 6031）实测补充
- 积分档补判**只在真实耗道具的任务路径**里触发（SetTaskProgress→OnUpdateActivityScore）；`GMAddActivityScore` 走 UpdateActivityScore 直接赋值，**不补判**。测试法=GM 造到门槛前 1 分 + 真实挖 1 格。
- 本类型 `mClaimAll=true`：点任一档「领取」都走 `ReceiveAllBattlePassActivityRewardReq` 一键领完所有可领档，日志搜 `ReceiveAllBattlePass` 而非 `ReceiveActivityReward`。
- 粘性标志坑2实锤：30978 旧两档领满→加 5 档后永远补判不了；只清服务端 flag 不够，客户端缓存也是 true 会本地拦截，需重登同步。
- 纪念卡道具 180092 领到即自动进纪念卡系统（MemorialCardMeta.number），背包恒 0；回收没 GM，只能 telnet 改 number（反射 Play.MemorialCardMeta，见 KB 阶段奖改版_20261104/README）。
- bridge 点击 `EventTriggerListener` 按钮要 PointerDown→Up→Click 三连，只发 Click 不触发。
- 11-04 用户规则：给「消耗道具计分」的阶段/榜活动（如 106031 按打捞铲计分）**新增该道具的产出源（如专属累充返铲）时，阶段门槛与上榜线必须按原美元口径重跑路线回放上调**；关卡本体可不动。新玩法配套累充要先查本节日组里有没有（11-04 黑五挖孔漏配累充，101040 是周年组167的）。
- ☠ 11-04 坑：阶段门槛的路线回放模型（tools/siren_path_replay.py:76-116,573）**假设了「累充8503+BP2263+每日3906 本期都开」**，但这三项实际仍绑旧期 108501/组167，黑五一个没开 ⇒ 门槛是按不存在的供给定的。定门槛前先核模型里每个产出源在本期是否真的配了（AO 组号/绑定/时间窗），别只信回放脚本的默认假设。用户 11-04 定：黑五挖孔 BP 也开（克隆102270绑108502）。
