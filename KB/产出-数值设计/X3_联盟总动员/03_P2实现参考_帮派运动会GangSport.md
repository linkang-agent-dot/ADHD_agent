# P2 实现参考｜帮派运动会 GangSport（union_competition）

> 建立：2026-09-14 · 仓库：`E:\P2\client\client\Assets\P2\`
> 用户口径：**界面不用 P2 的，代码逻辑可以参考**
> ⚠️ P2 仓库里**没有叫「联盟总动员」的东西**。`总动员` 只命中推币机（夺宝总动员），与联盟无关。
> P2 中文把 `union` 一律译作**「帮派」**，所以要按「帮派」找。

---

## 零、最重要的结论

**竞品录屏里那套玩法，P2 已经有一份完整实现了 —— 帮派运动会。**

两者结构几乎逐项对得上：任务池抽取 + 个人/集体双轨积分 + 双榜 + 分级联赛升降段 + 积分进度宝箱 + 付费买次数。
P2 版甚至比竞品还多一条战令付费轨。

⇒ **X3 侧不需要从零设计玩法，只需要按 P2 的表结构与服务端逻辑重做一份，界面另画。**
这直接改写了 5d 的风险评估（见 `02_X3版策划案` §六）。

---

## 一、定位坐标（照这个找文件）

| 层 | 位置 |
|---|---|
| 活动主配置 | `Assets\P2\Config\cn\config\activity_config.tsv` **第 118 行**，id `21121120`，constant=`event_sport`，components=`[{"typ":"union_competition"}]` |
| UI 模块 | `activity_ui_template.tsv` → `21191042 → [21201053]`；`activity_ui_module.tsv` 第 54 行 → `21201053  GangSport  ["task"]` |
| 段位主表 | `Config\cn\config\activity_alliance_competition_package.tsv` —— **5 行 = 5 段位** |
| 任务池表 | `Config\cn\config\activity_alliance_competition_task.tsv` —— **1058 行** |
| 排名规则 | `activity_rank_rule.tsv`：`21221045` 帮派榜（`rank_unit=2`，上榜门槛 10000 分）· `21221046` 个人榜（`rank_unit=1`，门槛 450 分） |
| 主逻辑类 | `GameScript\GameLogic\Activity\Module\ActivityGangSportModule.cs`（540 行，`[ActModule(21201053)]`） |
| UI 目录 | `GameScript\Activity\UIActivityGangSport\`（10 个文件） |
| 主 prefab | `Assets\P2\Res\UI\Prefab\Activity\Module\21201053.prefab` |
| 协议 | `GameScript\GameData\Protos\struct_11.cs`：`UnionCompetitionModule`(:1261) / `UnionCompetitionQuest`(:1583) |
| 枚举 | `GameScript\GameData\Protos\def.cs`：`ActvcUnionCompetitionOp`(:836) / `ActvUnionCompetitionQuestType`(:844) |

> 本文所有结论均已抽样核实（表头字段、成员数门槛、宝箱二级锁三处都直接读过源文件）。

---

## 二、段位表字段全解（这张表就是玩法的配置骨架）

`activity_alliance_competition_package.tsv`，5 行对应青铜 / 白银 / 黄金 / 史诗 / 传说（id 21321001~21321005）。

| 字段 | 含义 | 实测值 |
|---|---|---|
| `league_level` / `league_title` / `league_display_key` | 段位等级 / 段位名 LC key / 段位图标 | 1~5 · `LC_EVENT_gang_league_rank_title_copper`… |
| `drop_personal` / `drop_alliance` / `drop_personal_first` / `drop_daily` | **四个任务池 group 号**，指向任务表的 `group` | 青铜 8/9/**3**/0 · 白银·黄金 1/2/**-1**/0 · 史诗 4/5 · 传说 6/7 |
| `use` | 初始参赛（接任务）次数 | 青铜/白银/黄金 **12** · 史诗 **15** · 传说 **18** |
| `personal_rank_rule` / `union_rank_rule` | 双榜规则 id | 21221046 / 21221045 |
| `progress` | **积分进度宝箱节点数组** | 32~39 个 `CActivitySpecial` id |
| `buy_chance` | 买次数配置（`Arg1` = 本期可买上限） | 21211164 |
| `personal_task` / `alliance_task` / `daily_task` | 同时挂出的**任务槽位数** | 个人 **2** · 帮派 **17/21/25/29**（随段位增长）· 每日 **1** |
| `daily_task_limit` | 每日任务每天次数 | **3** |
| `personal_refresh_limit` / `alliance_refresh_limit` | 每日刷新次数 | **10** / **60** |
| `personal_refresh_time` / `alliance_refresh_time` | 刷新冷却 | **300000ms = 5 分钟** / **3600000ms = 1 小时** |
| `league_up_point` / `league_up_rank` / `league_down_point` / `league_down_rank` | 升降段阈值 | 见下表 |
| `league_group_max` / `league_group_min` | **同段位分组匹配的帮派数** | 6~12（青铜不分组：999999/0） |

**升降段阈值实测**

| 段位 | 升段条件 | 降段条件 |
|---|---|---|
| 青铜 | 10000 分直升（不看名次） | 不降 |
| 白银 | 前 4 名 **且** 27000 分 | 后 2 名 **且** 不足 10000 分 |
| 黄金 | 前 2 名 **且** 40000 分 | 后 4 名 |
| 史诗 | 前 2 名 **且** 90000 分 | 后 2 名 |
| 传说 | 已顶 | 后 2 名 **且** 不足 120000 分 |

> **升段要「名次 + 积分」双条件，降段大多只看名次**。青铜是纯积分直升（新手池不设竞争），
> 这个梯度设计值得照抄：底层保护、上层竞争。

**任务池表字段** `activity_alliance_competition_task.tsv`：
`group`(池号 0~9) / `id` / `task_quality`(1/2/3 品质) / `task_id`(→ `activity_task.tsv` 真任务) /
`task_time`(限时 ms，如 28800000=8h) / `probability`(池内权重) / `reward_points`(基础积分) /
`reward_bonus`(**积分加成 %**，100=无加成)

---

## 三、核心逻辑（可直接照抄的规则）

### 3.1 入场三道门槛（已核实源码 `ActivityGangSportModule.cs:132-145`）

```
主城等级 ≥ 10  且  必须有帮派  且  帮派成员数 ≥ 15
```

通过后自动 `StartCompetitionReq()` **检票**。未检票 = `ErrCodeActvUnionCompetitionNotStart`；
**中途换盟会被锁**（其他错误码 = 非原帮派，UI 走 State3 Invalid 态）。

> **「成员数 ≥ 15」这条是 X3 侧「联盟人数不均」问题的第一道答案**——先把人太少的联盟挡在门外，
> 再用同段位分组匹配（6~12 盟）收窄剩下的差距。P2 没有用「按人数分段阈值」的做法。

### 3.2 三类任务（按**归属**分，不是按内容分）

| 类型 | 枚举 | 消耗参赛次数 | 谁能接 | 刷新权限 | 槽位数 |
|---|---|---|---|---|---|
| 个人项目 | `Player=1` | ✅ 消耗 | 自己 | 本人，5 分钟 CD，每日 10 次 | 2 |
| 帮派项目 | `Union=2` | ✅ 消耗 | **全盟共享任务板，谁都能接**，接了**显示接取人头像** | **只有 R4/R5 能刷新**，1 小时 CD，每日 60 次 | 17~29 |
| 每日 | `Daily=3` | ❌ **不消耗** | 自己 | — | 1（每天 3 次） |

任务操作统一走 `ActvUnionCompetitionQuestReq` + op 枚举：**Get(接取) / Refresh(刷新) / GiveUp(放弃)**。

任务两个时间戳：`activeTS`（刷新冷却中，UI 显「刷新中」）· `endTS`（限时，超时显红字失败）。

**列表排序器**（`QuestSorter`，`ActivityGangSportModule.cs:314`）：
每日 > 个人 > 帮派 → 自己接的排前 → 未被接的排前 → 已激活的排前 → 最后按 `DisplayOrder`。

### 3.3 积分

```
显示分 = floor(基础积分 score × 加成 bonus / 100)
```
（`GangSportQuestSubView.cs:159`；`bonus > 100%` 时 UI 显红色加成标）

**联盟积分由服务端聚合**，客户端只从 `ActvUnionCompetitionQuestUpdateNtf.unionScore/unionRank` 增量更新。

### 3.4 🔴 防搭便车：帮派宝箱的二级门槛（已核实 `UIGangSportRewardsSubView.Union.cs:60`）

```
帮派积分够了还不够 —— 个人积分必须 ≥ 该节点的 limitVal，否则该帮派宝箱领不了
文案：LC_EVENT_gang_league_limit
```

> **这是整套设计里最该抄的一条，我原案里漏了。**
> 集体活动最大的敌人是搭便车：全盟拼命，我躺着领。
> 这条锁把「集体奖励」变成「集体达标 + 个人达标」的双条件，
> **每个人都必须自己出力**才拿得到集体的东西 —— 直接服务付费率目标。

### 3.5 付费买参赛次数

`BuyActvUnionCompetitionChanceReq` → 消耗 **CD（镭射唱片，P2 的硬通货）**，
**价格递增**（ack 回 `nextCost`），本期上限 = `CActivitySpecial(21211164).Arg1`。

```
可买次数 = Arg1 + Package.use − maxChoose
```

另有独立付费轨：**运动会战令 / 豪华补给**（`ActivitySimpleBattlePass` 模块，prefab `ui21201053Supplypkg`）。

### 3.6 奖励发放与结算

1. 任务分 → **个人积分进度条** + **帮派积分进度条** 双轨宝箱，可单领或一键领（`GetActvUnionCompetitionBarAllRewardsReq`）
2. 帮派宝箱带 §3.4 的个人积分锁
3. 个人榜 / 帮派榜排名奖 **活动结束后邮件发放**
4. **退盟不影响个人排名结算，但退盟后收不到帮派排名奖邮件**
5. 活动结束后 `IsOnlyShowRank` 置真，界面只保留两个排行榜 tab
6. **银河战争（KvK）期间不升降段；同段位帮派数不足时不处理升降段**

---

## 四、UI 结构（只看结构，皮不要）

主视图 `UIActivityGangSportMainView` 有 **4 个 tab**：

| Tab | 子视图类 | 内容 |
|---|---|---|
| 1 任务 | `GangSportQuestSubView`（770 行） | 任务列表；品质框 Black/Blue/Purple/Yellow、Bonus 加成标、每日/个人标、倒计时、进行中特效 |
| 2 帮派排名 | `GangSportRankSubView(Union)` | 帮派榜；自己名次行提示「即将升/降段」 |
| 3 个人排名 | `GangSportRankSubView(Personal)` | 个人榜 |
| 4 积分奖励 | `UIGangSportRewardsSubView` | 双列进度宝箱（个人列 / 帮派列，帮派列带锁） |

顶部常驻：段位图标 + 个人积分/排名 + 帮派积分/排名。三态入口：可检票 / 主界面 / 非原盟。

其余文件：`GangSportQuestSubViewPopup`(任务详情弹窗) · `GangSportQuestParser`(进度数值格式化) ·
`UIGangSportRankReward`(排名奖弹窗) · `UIActivityGangSportRankInfo`(段位说明弹窗) ·
`UIGangSportBattlePassPkg`(战令) · `GuideFirstGangSport`(首次引导)。

事件枚举集中在 `GameCommon\TEventType.cs:3526-3539`。

---

## 五、P2 有 / 没有

| 子模块 | P2 | 备注 |
|---|---|---|
| 分级联赛（5 段位 + 升降段 + 同段分组） | ✅ **核心** | 青铜→传说，6~12 盟一组，KvK 期间冻结 |
| 双轨积分进度宝箱 | ✅ | 个人条 + 帮派条，帮派条带个人积分锁 |
| 战令付费轨 | ✅ | 运动会战令 / 豪华补给 |
| 付费买参赛次数 | ✅ | 消耗 CD，价格递增，有上限 |
| 个人称号 / 军衔 | ❌ **无** | `league_title` 是**帮派**段位名，不是个人称号。竞品有（5 档花匠称号），X3 想要得自己做 |
| 兑换商店 | ❌ **无** | 活动 components 只有 `union_competition`。竞品有（按段位解锁货架），X3 想要得挂 exchange 组件 |

---

## 六、P2 其他联盟集体活动（备选，都不如运动会贴近）

| 活动 | id / constant | 逻辑类 | 为什么不如运动会 |
|---|---|---|---|
| **帮派崛起** RISE OF GANGS | `21121165` / `event_gang_fighting` | `ActivityGangRise.cs`（`[ActModule(21201061)]`） | 5 条**固定**任务线（修配送站/占遗迹/捐科技/集结打野/送礼），**没有段位、没有任务池抽取** |
| **帮派集结** GANG RACE | `21121119` / `event_build_guild_together` | `ActivityUnionRally.cs`（`[ActModule(21201050)]`） | 4 固定帮派任务 + 1 个人任务，**按完成总耗时排名**，不是积分制 |
| 帮派宝藏 / 盛宴 / 挖宝队 | `EVENT_gang_treasure_*` / `EVENT_union_feast_*` | — | 充值/捐献驱动的集体进度条，非任务积分制 |

---

## 七、搬到 X3 时，P2 这套里该拿什么

### 必拿（结构性设计，拿了少踩坑）

1. **入场三门槛**，尤其 **联盟成员数 ≥ N** —— 解决人数不均的第一道闸
2. **🔴 帮派宝箱的个人积分锁**（`limitVal`）—— 防搭便车，本案最该补的一条
3. **三类任务按归属分**（个人消耗次数 / 集体共享板显示头像 / 每日不消耗），比按内容分更贴合实现
4. **帮派任务只有 R4/R5 能刷新** —— 把刷新权做成官职特权，天然的联盟内秩序
5. **任务品质 + 积分加成 %**（`task_quality` × `reward_bonus`）—— 比单纯三档积分更有层次
6. **升段双条件（名次+积分）/ 降段只看名次 / 底层段位纯积分直升**
7. **中途换盟被锁 + 退盟收不到集体奖邮件** —— 防决赛圈跳槽
8. **两张表的切法**：段位表（每段一套参数）× 任务池表（group 分池），X3 配置层可直接同构

### 可拿可不拿

- 战令付费轨（X3 已有 BP 体系，要接就接现成的）
- 买参赛次数（X3 版建议保留，是天然的小额钩子）

### 不拿

- 整套 P2 界面与 prefab（用户已明确）
- 5 段位分级联赛 —— **V1（5d / 7 天节日）放不下，进 V2**

---

## 八、对 X3 策划案的直接修订

| 原案 | 按 P2 修订 |
|---|---|
| P1 待拍：节点阈值按人数分段 | **改为 P2 方案**：入场卡联盟成员数下限 + （V2）同段位分组匹配。人数分段阈值降为备选 |
| 未设计防搭便车 | **新增**：联盟节点奖必须「联盟达标 + 个人积分达 limitVal」双条件 |
| 任务按内容分 A/B/C | **改为二维**：归属（个人/联盟/每日）× 内容（免费/导流/消费） |
| 付费钩子 4 个 | **+1**：付费买参赛次数（消耗钻石，价格递增，有上限） |
| 积分按三档定值 | **改为** 基础分 × 品质加成 %，同 P2 |
