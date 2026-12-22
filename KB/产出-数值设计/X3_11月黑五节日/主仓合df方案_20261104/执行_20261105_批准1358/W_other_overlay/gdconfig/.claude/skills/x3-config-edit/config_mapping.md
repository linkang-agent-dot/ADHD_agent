# X3 配置表 Mapping

> 由 `.claude/skills/x3-config-edit/SKILL.md` 主技能引用。
> 触发"配表/改表"流程时，**先 Read 本文件**定位涉及的表和模块，再动手。

## 总体结构

- **tsv 是唯一权威源头**：`tsv/<File>__<Sheet>.tsv`（每 sheet 一个文件，git 跟踪）
- **xlsx 工作流已废弃**：`data/<File>.xlsx` 已 .gitignore，仅作策划本地视图，由 hook 单向从 tsv 重建
- 下文表名沿用历史 "Hero.xlsx" 这种叫法以保持沟通习惯，**实际改动一律改 tsv**
- `#` 开头的 sheet（如 `#工人备注`、`#Sheet1`、`#废弃`）**不导出**也没有对应 tsv
- **跨表引用通过表头行 2 声明**：`TargetSheet` 或 `TargetSheet.Column`（行 2 空 = 该列无外键）
- 引用目标用 **sheet 名**，不是文件名

## 核心被引用表（改这些表 = 牵连最广，必先 grep 一遍引用）

| 表（sheet） | 功能 | 主键 | 典型被引用方式 |
|---|---|---|---|
| `Item.Item` | 道具主表 | `ID`（如 1001~999999） | 几乎所有奖励/礼包/商店表 |
| `Reward.Reward` | 奖励包主表（一条 ID 可绑定多个 ItemID + 数量 + 概率） | `ID`（如 240001、260001） | 所有活动表的奖励列、Pack、Mail 等 |
| `Hero.Hero` | 英雄主表 | `ID` | 抽卡、活动、礼包、KvK 英雄 |
| `Soldier.Soldier` | 士兵主表 | `ID` | 战斗、奖励、礼包 |
| `Building.Building` | 建筑主表 | `ID` | FunctionUnlock 解锁、升级费用 |
| `Property.Property` / `Property.BuffTemplate` | 全局属性 / Buff 模板 | `ID` | Hero/Soldier/装备技能效果 |
| `ConstConfig.ConstCfg` | 全局常量（不开放只读改值） | `key` | 各系统读 const；**新增 key 必须追加到末尾，禁止中间插入**（客户端热更按行序索引） |
| `Mail.MailTemplate` / `Mail.MailType` | 邮件模板 | `ID` | 活动结算奖励邮件 |
| `Ship.ShipLevel` 等 | 船 / 主城船战 | `ID` | 船装、船礼包、船战活动 |
| `TaskType.TaskType` | 任务类型枚举 | `ID` | 所有任务类活动 |

> 改这些表前：用 `Grep` 工具搜该表名（如 `Grep "Reward.Reward" tsv/`），看哪些表行 2 引用了它，列出影响面给用户。

---

## 零、口头称呼速查（最常用入口）

策划在需求里常用**中文口头名**指某张表/某个 ID 段，与表的英文正式名不同。**触发本技能后，先在这张表里查用户提的关键词**，再去模块章节找细节。

来源：从近 400 条 commit message 提炼，按出现频率/置信度排序。

### A. 系统/玩法别名

| 用户口头说 | 实际表（sheet） | 主要文件 | 备注 |
|---|---|---|---|
| **海妖** / 机甲 | `Mecha`（MechaData/MechaSkill/MechaLevel/MechaSkillInfo 等） | `tsv/Mecha__*.tsv` | ⚠️ **"机甲"是旧名，CN 已统一改为"海妖"**（X3NEW-443）；英文字段名仍是 Mecha |
| **大收藏家** | `CardGallaryBook.CardGallaryBook` | `tsv/CardGallaryBook__CardGallaryBook.tsv` | OpenReq 控制解锁；ConstConfig 的 `CardGallaryFuncOpen` 是总开关 |
| **集卡册** / 海域藏品 | `CardGallary` + `CardGallaryBook` + `CardGallaryGroup` + `CardGallaryStore` | `tsv/CardGallary*__*.tsv` | ⚠️ **"集卡册"是旧名**，X3NEW-539 改为"海域藏品"；改之前确认是 4 张表中的哪一张 |
| **头像框** | `Personalize.PersonalizeAvatarFrameCfg` | `tsv/Personalize__PersonalizeAvatarFrameCfg.tsv` | 头像框道具在 Item 230008-230011 段 |
| **海妖转盘** / 转盘 | `ActvMechaWheel`（含 Inner/Outer/Other/MechaItemMap 四附属 sheet） | `tsv/ActvMechaWheel__*.tsv` | |
| **天下大势** | `WorldTrend`（WorldTrend + WTPersonalTask） | `tsv/WorldTrend__*.tsv` | |
| **时间轴** | `TimeCycle` | `tsv/TimeCycle__TimeCycle.tsv` | 节点 5912/5913 等指特定时间点 |
| **排行榜** / 跨服排行 | `Rank.RankCfg` + `Rank.RankRewardSlotCfg` | `tsv/Rank__*.tsv` | RankCfg=主配，RankRewardSlotCfg=奖励档位 |
| **服务器名** | `Server.Server` | `tsv/Server__Server.tsv` | ID 段 2010-2370；多语言看 `TXT_Server_ServerName_*` |
| **蓝图商店** | `Shop.BluePrintsShop` + `Shop.BluePrintsShopRefresh` | `tsv/Shop__BluePrints*.tsv` | |
| **公会红包** | `UnionRedPackShow` + Pack 表相关 | `tsv/UnionRedPackShow__*.tsv` | |

### B. 活动俗称

| 用户口头说 | 实际表 | 主要文件 | 备注 |
|---|---|---|---|
| **最佳酒馆** / 跨服酒馆 | `ActvOnline`（100701 本服 / 100702 跨服）+ `ActvScore.ActvScoreMulti` + `Rank.RankCfg` | 3 张表联动 | ContentID=702；跨服走 ActvScoreMulti |
| **阶段奖励** / 最佳酒馆阶段 | `ActvScore.ActvScoreMulti`（70201-70206）+ `Rank.RankCfg`（147/180-185） | 同上 | 6 个 stage 对应 6 个跨服 Rank |
| **狂欢派对** / 派对狂欢 | `Item`（240001-240024 段）+ `Pack.ChainPack` + `ActvOnline` | 多表联动 | 酒馆等级活动；道具 240001-240024 都是派对道具 |
| **海妖争锋** | `ActvScore.ActvScoreTask` + `ActvScore.ActvScoreMulti` | `tsv/ActvScore__*.tsv` | 积分任务排序调整属此类 |
| **活动开关** | `ActvOnline.ActvOnline` | `tsv/ActvOnline__ActvOnline.tsv` | `ActvType`/`CrossServerRank`/`ContentID`/`TimeController` 是关键字段 |
| **内裤大盗** | `Reward`（RewardID 15900304-15900313 段，10 个） | `tsv/Reward__Reward.tsv` | |
| **英雄养成路线** / 武道修行之路 | `Reward`（RewardID 404xxxx 段）+ `ActvHeroUpRoute` 系列 | 多表 | 6 期不同英雄路线（凌霜/维奥莱特/艾琳娜等） |
| **免费紫海妖任务** | `Mecha.MechaFreePurpleTask` | `tsv/Mecha__MechaFreePurpleTask.tsv` | OpenReq CExpression 按 serverid 区分老/新服 |

### C. 礼包俗称

| 用户口头说 | 实际表 | 主要文件 | 备注 |
|---|---|---|---|
| **连锁礼包** / 海妖提升礼包 | `Pack.ChainPack` | `tsv/Pack__ChainPack.tsv` | ⚠️ **"连锁礼包"是旧名**，已改为"海妖提升礼包" |
| **成就礼包** | `Pack.AchievePack` | `tsv/Pack__AchievePack.tsv` | AchievePack 103 = 阿斯忒里亚成就礼包 |
| **装饰礼包** / 夏日装饰 / 尼罗装饰 | `Pack.ChainPack`（647/648）+ `ActvOnline`（106101）+ `Reward`（210917-210919/210632 段） | 多表 | 夏日=Item 210917-210919；尼罗=Item 210632 |
| **破冰礼包** / 阿斯破冰 | `Pack.ChainPack`（650）+ `TimeCycle`（5912/5913） | | 阿斯忒里亚（第三海妖）的破冰连锁礼包 |
| **订单队列** / 建造队列礼包 | `Pack.PackTypeInfo`（27）+ `TimeCycle`（5912） | `tsv/Pack__PackTypeInfo.tsv` | PackTypeInfo27 = 每周驯兽补给 / 海妖周经验礼包 |
| **周经验礼包** | `Pack.PackTypeInfo`（27）+ `TimeCycle` | 同上 | |

### D. 红包/奖励俗称（多对应 Reward 表的 RewardID 段位）

| 用户口头说 | RewardID 段 / Item ID | 实际表 | 备注 |
|---|---|---|---|
| **排行榜红包** | Item 240014-240017 | `Item.Item` | 240014=金（一名）/ 240015-016-017=二三名；多个活动复用 |
| **挑战红包** | RewardID 240012/240013 段 | `Reward.Reward` | 英雄养成路线 / 武道修行之路 Lv20/30 进度奖 |
| **女仆嘉奖红包** | RewardID 720201-720204 配 Item 240019-240022 | `Reward.Reward` + `Item.Item` | "女仆嘉奖 4 个": 720201-204 各 +240019/020/021/022 名次红包 |

### E. 海妖角色俗称（实体名 → Mecha 表 ID 段）

| 用户口头说 | 实际指向 | 备注 |
|---|---|---|
| **阿斯** / 阿斯忒里亚 | `Mecha.MechaData` 第三海妖 + `Pack`（ChainPack 650 / AchievePack 103） | 内部曾叫"海妖3"；道具段 2012xxx/2013xxx |
| **提亚** / 提亚马特 | `Mecha.MechaData` 第一海妖 | 常作为对齐基准（新海妖参考其结构） |

### F. 海域宝箱俗称

| 用户口头说 | Item ID | 备注 |
|---|---|---|
| 碧波宝箱 | 230000 | 基础宝箱 |
| 启航宝箱 | 230003 | |
| **碎波** / 远洋宝箱 | 230004 | |
| 自选航海宝箱 | 230006 | |

---

### 速查表使用规则

1. **触发"配表/改表"时，先看用户的请求里有没有匹配本表的口头名**
2. 命中后，**立刻把"口头名 → 正式表名"在回话里点明**，避免和用户在不同 vocab 里来回（"你说的'海妖'指的是 Mecha 表的 MechaData sheet 吧？"）
3. **改名记录要重视**：用户可能用旧名（"机甲"、"集卡册"、"连锁礼包"），AI 知道这些已改名后要主动同步用户认知
4. **见到陌生中文名**：先 `git log --all --oneline | grep "<关键词>"` 看历史 commit 怎么提的，再确定正式表名
5. **本表条目随项目演进**：新加功能 / 新改名后及时补到这里（commit message 是最佳来源）

---

## 一、活动调度框架（Actv 框架表）

| 表 | 主要 sheet | 功能 |
|---|---|---|
| `ActvOnline` | `ActvOnline`, `ActvGroup`, `ActvGroupSchedule` | 在线活动主调度：组别、时间排程 |
| `ActvScore` | `ActvScore`, `ActvScoreGroup`, `ActvScoreTask`, `ActvScoreTaskGroup`, `ActvScoreMulti`, `ActvScoreMultiServer`, `ActvScoreGuild` | 积分活动：单服/跨服/公会维度通用框架 |
| `ActvTask` | `ActvTask` | 通用活动任务定义 |
| `ActvScoreGuidInternal` | `ActvScoreGuidInternal`, `ActvScoreGuidInternalReward` | 内部引导积分活动 |
| `DailyTask` | `DailyTask`, `DailyTaskReward` | 日常任务（与活动调度独立） |

**典型外键**：所有 Actv* 表 → `Reward.Reward`（奖励 ID）、`TaskType.TaskType`（任务类型）、`Mail.MailTemplate`（结算邮件）

---

## 二、周期 / 积分 / 玩法活动

| 表 | 功能 | 备注 |
|---|---|---|
| `ActvBattlePass` / `ActvBattlePassScore` | 战令 | 含等级 + 奖励两套 |
| `ActvLogin` / `ActvLoginPurchase` | 登录奖励 / 登录充值 | |
| `ActvIdle` | 挂机活动（区别于基础 `Idle`） | |
| `ActvBuildup` | 建造活动 | |
| `ActvCommunity` | 社区活动 | |
| `ActvCrafting` | 打造活动 | 含 OtherReward |
| `ActvDailyRank` | 每日排行 | |
| `ActvDiamondRebate` | 充值返利 | DiamondCostGoto / DiamondRebateMain |
| `ActvDonate` | 捐献活动 | 个人 + 服务器双轨奖励 |
| `ActvExchange` | 兑换活动 | |
| `ActvExercise` | 演习/伤害活动 | `#伤害奖励规划` 是规划草稿 sheet |
| `ActvGrowth` | 成长基金活动 | |
| `ActvIntelligence` | 情报活动 | |
| `ActvInvasion` | 入侵活动 | Debuff / Task 两表 |
| `ActvMail` | 活动邮件 | |
| `ActvNewQueuePkg` | 新队列礼包活动 | |
| `ActvPack` | 礼包活动 | |
| `ActvPuzzle` | 拼图活动 | Reward + Task |
| `ActvRevive` | 复活活动 | |
| `ActvRomance` | 情缘活动 | Reward + Task |
| `ActvSaveDwarves` | 救矮人活动 | |
| `ActvShipEquipSell` | 船装出售活动 | Item + Monster |
| `ActvTavernAdventure` | 酒馆冒险 | Details/GlassGroup/GlassRewards/OpenScoreReward/Main |
| `ActvTransport` | 运输活动 | Ship 副表 |
| `ActvUnderpants` | 内裤活动（梗活动） | |
| `ActvVisitPack` | 拜访礼包 | |
| `ActvVoyage` | 航海活动 | Event/Island/Level/OtherReward |
| `ActvWishing` / `ActvWishingPool` | 许愿活动 | Pool + Reward + StageReward |
| `ActvWonder` | 奇观活动 | Reward + Task |
| `ActvLuckyWheel` | 幸运轮 | OtherReward + Reward |
| `ActvMechaWheel` | 机甲转盘 | Inner/Outer/Other 三层 + MechaItemMap |

**典型外键链**：ActvXxx → `Reward.Reward` → `Item.Item` / `Hero.Hero` / `Soldier.Soldier`

---

## 三、KvK / 跨王国大战

| 表 | 功能 |
|---|---|
| `ActvKvk` | KvK 主调度 |
| `ActvKvkSeason` (含 `KvkTemplate`) | KvK 赛季模板 |
| `ActvKVKBP` | KvK 战令（含 Reward + Task） |
| `ActvKVKBounty` (`ActvBounty` + Reward + Task) | KvK 悬赏 |
| `ActvKVKTask` | KvK 任务 |
| `ActvKvKWonder` (主 + SeasonAward) | KvK 奇迹 |
| `ActvGvG` (GVGBase/GVGRoundTime/GvGFlagShipLevel/GvGLuckyWheel + Reward/GvGRankBase/Reward/Stage) | 公会对战 |
| `ActvGuildMerge` | 公会合并活动 |
| `KVKCellTemplate` (含 KVKInfluenceCost/KVKLODShow/KVKWonder) | KvK 地图格子模板 |
| `KVKMapLog` (含 KVKLogColor/KVKMapLog) | KvK 地图日志 |
| `KVKMonster` (含 KVKEchoMonsterLevel/KVKMonsterGroup/KVKMonsterGroupRefresh/KVKMonsterRefresh) | KvK 怪物刷新 |
| `KVKSeasonHero` (含 KVKSeasonHero/KVKSeasonHeroAttr) | KvK 赛季英雄 |
| `KVKTerritoryColor` | KvK 领地颜色 |
| `KVKTower` | KvK 塔 |
| `Research.KVKResearchInfo` / `Research.KVKResearchStageInfo` | KvK 研究分支 |

**典型外键**：KvK 活动表 → `Reward`、`UnitMonster`、`UnitWonder`、`Hero`、`KVKMonsterGroup`、`Soldier`

---

## 四、英雄 (Hero*)

| 表 | 主要 sheet |
|---|---|
| `Hero.xlsx` | `Hero`（主表）/ `HeroAttributes` / `HeroBreak`（突破）/ `HeroLevel`（升级费）/ `HeroPublicLevel` / `HeroSkill` / `HeroSkillInfo` / `HeroStar`（升星）/ `HeroTalent`（天赋）/ `HeroSkin` / `HeroLabel` / `HeroFavorAll` / `HeroFavorLevel`（好感度）/ `#技能备份0619` / `#经验计算`（草稿） |
| `HeroEquip.xlsx` | 装备主表 + Attribute/AttributeGroup/EnchantmentUpgrade/Level/Slot + `#属性计算器`（草稿） |
| `HeroSecret.xlsx` | 密语：HeroSecret + Activity + Reward + Question + QuestionOptions |
| `HeroStickers.xlsx` | 贴纸：HeroStickers + LightConditionGroup + LightPointsLevel + ShowConditionGroup + StickerBuff |

**关联活动**：
- `ActvHeroChampionRoad` (5 sheet) 冠军路
- `ActvHeroSkillSell` 技能出售
- `ActvHeroSkillTryUse` 技能试用（Task + Try）
- `ActvHeroUpRoute` 英雄养成路（5 sheet：含章节、对话、强化、奖励）
- `ActvHeroVerify` 验证
- `PackHeroPromotion` 英雄推广礼包

**典型外键**：英雄活动 → `Hero.Hero`、`Hero.HeroSkill`、`Property.BuffTemplate`、`Item.Item`、`Reward.Reward`

---

## 五、战斗单位 (Unit* / Soldier* / BattleValue)

| 表 | 主要 sheet | 功能 |
|---|---|---|
| `UnitCity` | `UnitConfigCity` | 城单位配置 |
| `UnitMonster` | `UnitConfigMonster` + `ExtraReward` | 怪物单位 |
| `UnitTroop` | `UnitConfigTroop` | 部队单位 |
| `UnitTypeInfo` | `UnitTypeInfo` | 单位类型枚举 |
| `UnitWonder` | `UnitConfigWonder` + `WonderSeason` | 奇观单位 |
| `Soldier` | `Soldier` + `#备注` | 士兵主表 |
| `SoldierEnhance` | `SoldierEnhance` + `SoldierEnhanceEvent` | 士兵强化 |
| `SoldierEquipLevel` | `SoldierEquipLevel` | 士兵装备等级 |
| `SoldierLvPack` | `SoldierLvPack` | 士兵等级礼包 |
| `BattleValue` | `BattleValue` + `BattleTag` | 战力计算 |

**典型外键**：Unit* → `Soldier`、`Property`；战斗活动 → `UnitConfigMonster`、`UnitConfigTroop`

---

## 六、公会 (Union*)

| 表 | 主要 sheet | 功能 |
|---|---|---|
| `UnionClass` | `UnionClass` + `UnionClassDetail` + `#权限备注` | 公会职位/权限 |
| `UnionColor` | `UnionColor` + `HordeCfg` | 公会颜色 |
| `UnionDonate` | `UnionDonate` + `UnionKVKDonate` | 公会捐献 |
| `UnionGift` | `UnionChestCfg` + `UnionGiftCfg` | 公会礼物/宝箱 |
| `UnionLog` | `UnionLog` | 公会日志 |
| `UnionPirate` | `UnionPirate` + `UnionPirateTask` | 公会海盗 |
| `UnionRedPackShow` | `UnionRedPackShow` | 公会红包展示 |
| `UnionShip` | `UnionShipLevel` | 公会船 |
| `UnionTech` | `UnionResearchCfg` | 公会研究 |
| `UnionTrap` | `TrapReward` + `UnionTrap` | 公会陷阱 |

**典型外键**：Union* 内部互引；与 `Reward`、`Item`、`Hero`、`Building` 关联

---

## 七、付费 / 礼包 (Pack* / PiggyBank / Vip / Privilege / DrawCards)

| 表 | 主要 sheet | 功能 |
|---|---|---|
| `Pack` | `Pack`、`AchievePack`、`ChainPack`、`DailyPack`、`DailyPackHero`、`GoldPrice`、`GrowthFund`、`OptionalPack`、`PackPrice`、`PackRally`、`PackShip`、`PackStall`、`PackTypeInfo`、`PackWeek`、`RecommendPack`、`SoldierPack`、`WeeklyCard`、`#礼包表备份` | 礼包总集（按类型多 sheet） |
| `PackAllowance` | `PackAllowance` | 月卡式津贴礼包 |
| `PackHeroPromotion` | `PackHeroPromotion` | 英雄推广 |
| `PackRecommend` | `PackRecommend` | 推荐礼包 |
| `PiggyBank` | `Grade` + `PiggyBank` | 存钱罐 |
| `Vip` | `Vip` + `VipSignUp` + `#工具表` | VIP 体系 |
| `Privilege` | `Privilege` | 特权 |
| `DrawCards` | `DrawCards`、`CardPools`、`DrawCardsOdds`、`DrawCardsShow` | 抽卡（卡池 + 概率 + UI） |
| `FastBuy` | `FastBuy` | 快捷购买 |
| `DebtRecycle` | `DebtRecycle` | 资源回收 |

**典型外键**：礼包 → `Item`、`Hero`、`Soldier`、`Reward`；DrawCards → `Hero`、`Reward`、`Item`

---

## 八、建筑 / 主城 / 战力 (Building / Expansions / PowerUp)

| 表 | 主要 sheet | 功能 |
|---|---|---|
| `Building` | `Building`、`BuildingDiscount`、`BuildingSpeech`、`BuildingStar` + `#工人备注` | 建筑主表 + 升级/星级/折扣 |
| `Expansions` | `Expansions` | 领地扩张 |
| `PowerUp` | `PowerNum` + `PowerProgress` + `PowerUpMain` | 战力升级活动 |
| `AddPower` | `AddPower` | 战力增加 |
| `FunctionUnlock` | `FunctionUnlock` | 功能解锁条件（被 CardGallary 等大量引用） |
| `FunctionUnlockTask` | `FunctionUnlockTask` | 解锁任务 |

**典型外键**：FunctionUnlock 是关键被引用表 → 用 ID 控制功能开放条件；改前 grep 一遍引用

---

## 九、船战 / 船装备 (Ship*)

| 表 | 主要 sheet | 功能 |
|---|---|---|
| `Ship` | `ShipLevel`、`ShipPart`、`ShipPay`、`ShipSkin` + `#ShipDrawingLevel`/`#ShipPartDrawing`/`#ShipPartLevel`（草稿） | 船主表 |
| `ShipEquipData` | `ShipEquip`、`ShipEquipCollect`、`ShipEquipQuality`、`ShipEquipSuit`、`ShipEquipType`、`ShipEquipUp`、`ShipEquipUpMaterial`、`ShipTerm`、`ShipTermBaseNum`、`ShipTermGroup`、`ShipTermRandom`、`#积分获取途径统计` | 船装备全套 |
| `ShipEquipTask` | `ShipEquipMainTask`、`ShipEquipMainTaskChapterTask`、`ShipEquipTask` | 船装任务 |
| `ShipPartsModification` | `ShipALLStarsReward`、`ShipPartsInfo`、`ShipPartsLevelUp`、`ShipPartsStarUp`、`ShipPartsStarUpAttr`、`ShipSkill`、`ShipSkillStrengthenLevel`、`ShipStarGiveLevel` | 船零件改造 |

**关联活动**：`ActvShipEquipSell` 船装出售活动

---

## 十、家具 / 装饰 / 蓝图 (Furniture* / Blueprints*)

| 表 | 主要 sheet | 功能 |
|---|---|---|
| `FurnitureDecorate` | `FurnitureDecorate`、`FurnitureDecorateSkin`、`FurnitureLv` + `#填表用`/`#表现向家具配置备份` | 家具装饰主表 |
| `FurnitureDefault` | `FurnitureDefault` | 默认家具 |
| `FurnitureSkin` | `FurnitureSkin` | 家具皮肤 |
| `Blueprints` | `Blueprints` | 蓝图主表 |
| `BlueprintsClass` | `BlueprintsClass` | 蓝图分类 |
| `BlueprintsType` | `BlueprintsType` | 蓝图类型 |

**典型外键**：Furniture → Item；Blueprints → Ship / Hero / Item

---

## 十一、商店 / 黑市 / 海星 (Shop / BlackMarket / SecretShop / StarFish)

| 表 | 主要 sheet | 功能 |
|---|---|---|
| `Shop` | `ShopCfg`、`ShopGroupCfg`、`ShopItemCfg`、`BluePrintsShop`、`BluePrintsShopRefresh` | 普通商店 + 蓝图商店 |
| `BlackMarket` | `BlackMarketDialogue`、`BlackMarketItem`、`BlackMarketPrice`、`BlackMarketSeriesWelfare` | 黑市 |
| `BlackMarketTask` | `BlackMarketLeaderboardAct`、`BlackMarketTask`、`BlackMarketWeekTask` | 黑市任务 |
| `SecretShopBubble` | `SecretShopBubble` | 神秘商店 |
| `StarFish` | `StarFishBuyPrice`、`StarFishNPCShow`、`StarFishPriceMultiple`、`StarFishSpeech` | 海星 NPC（流动商）|

---

## 十二、任务 / 引导 / 解锁 (Guide* / Task* / FunctionUnlock / WorldTrend)

| 表 | 主要 sheet | 功能 |
|---|---|---|
| `Guide` | `GuideAction`、`GuideTarget`、`GuideTrigger`、`SingleTask` | 新手引导 |
| `GuideTask` | `GuideChapter`、`GuideTask` | 引导任务/章节 |
| `DailyTask` | `DailyTask`、`DailyTaskReward` | 日常任务 |
| `TaskType` | `TaskType` | 任务类型枚举（**被几乎所有 Actv 表引用**） |
| `FunctionUnlock` | `FunctionUnlock` | 功能解锁规则 |
| `FunctionUnlockTask` | `FunctionUnlockTask` | 解锁任务 |
| `WorldTrend` | `WTPersonalTask`、`WorldTrend` | 世界局势 |

---

## 十三、地图 / 世界 / 集结 / 探索 (Map / Gathering / Route / RallyRefresh / Intelligence)

| 表 | 主要 sheet | 功能 |
|---|---|---|
| `Map` | `Map`、`MapMerge` | 主地图 |
| `MapMark` | `MapMark` | 地图标记 |
| `Gathering` | `Gathering` + `#采集点` | 资源采集 |
| `Route` | `Route`、`RouteLevels`、`RouteMap`、`RoutePack` | 航线 / 路线 |
| `RallyRefresh` | `RallyBand`、`RallyMonster`、`RallyRefresh` + `#填表草稿`/`#集结芬必` | 集结刷新 |
| `Intelligence` | `Intelligence`、`IntelligenceBox`、`IntelligenceTask`、`MainMonster`、`TimeMonster` | 情报系统 |
| `Server` / `ServerSegment` | `Server` / `ServerSegment` | 服务器配置 |

---

## 十四、新功能 / 雾落 / 机甲 (Fogfall / Mecha)

| 表 | 功能 | 备注 |
|---|---|---|
| `FogfallQuarantine.FogfallQuarantine` | 雾落隔离区 | CN 内容可能是 LC 占位符（`{"typ":"lc","txt":"LC_FOGFALL_..."}`），翻译流程**严禁** AI 翻；详见 `x3-translation-automatic` SKILL 陷阱 2 |
| `FogfallQuarantineBroadcast.FogfallQuarantineBroadcast` | 雾落广播 | 同上 LC |
| `Mecha` | 机甲 | MechaChangeExp/MechaData/MechaFreePurpleChainNode/MechaFreePurpleTask/MechaLevel/MechaSkill/MechaSkillInfo |

---

## 十五、UI / 文本 / 提示 / 邮件 / 对话 / 个性化

| 表 | 主要 sheet | 功能 |
|---|---|---|
| `News` | `News`、`NewsMaster`、`NewsText`、`Newsroom` | 新闻 |
| `Mail` | `MailGlobalCompensation`、`MailTemplate`、`MailType` + `#UIType备注` | 邮件模板 |
| `Dialogue` | `Dialogue`、`FriskGameDialogue` | 对话 |
| `ChatAI` | `ChatAIAutoMessage` + `#NPC` | NPC 聊天 |
| `ChatEmojyReply` | `ChatEmojyReply` | 表情回复 |
| `GameTips` | `GameTips` | 游戏提示 |
| `RuleTips` | `GuideScroll` + `RuleTips` | 规则说明 |
| `MarqueeRuntips` | `MarqueeRuntips` + `NotifySetting` | 跑马灯 / 推送 |
| `SliderBubble` | `SliderBubble` | 滑动气泡 |
| `AnnType` | `AnnType` | 公告类型 |
| `PlayerTitle` | `PlayerTitle` | 玩家头衔 |
| `Personalize` | `PersonalizeAvatarCfg`、`PersonalizeAvatarFrameCfg` | 头像 / 头像框 |
| `Skin` | `Skin` | 通用皮肤 |
| `Emoticons` | `Emoticons` | 表情 |
| `TextImage` | `TextImage` | 图文 |
| `NationFlag` | `NationFlagCfg` | 国旗 |
| `Audio` | `AudioList` | 音频 |
| `GameScenes` | `GameScenes` | 场景 |
| `NPC` | `NPC` | NPC 主表 |
| `Like` | `Like`、`LikeRewardRarity`、`LikeRewardTier`、`PlayerDialogue` | 点赞 |
| `PropScene` | `PropScene` | 道具场景 |
| `ItemObtain` | `ItemObtain`、`JumpType` + `#废弃`/`#现阶段道具跳转` | 道具获取途径跳转 |

---

## 十六、排行榜 / 竞技 / 收藏 / 纪念 / 特殊事件

| 表 | 主要 sheet | 功能 |
|---|---|---|
| `Arena` | `Arena`、`ArenaBuff`、`ArenaRankReward`、`RankValue` | 竞技场 |
| `Rank` | `RankCfg`、`RankRewardSlotCfg`、`SpecialRewardSettlement` + `#废弃排行榜` | 通用排行 |
| `CardGallary` | `CardGallary` | 收藏：主 |
| `CardGallaryBook` | `CardGallaryBook` | 收藏书 |
| `CardGallaryGroup` | `CardGallaryGroup` | 收藏组 |
| `CardGallaryStore` | `CardGallaryStore` | 收藏商店 |
| `CustomCard` | `CustomCard` | 自定义卡 |
| `MemorialCard` | `MemorialCard`、`MemorialCardLevel` | 纪念卡 |
| `Date` | `DateEvent`、`Memory`、`MemoryBreakCost`、`MemoryData`、`MemoryGroup`、`MemoryLevelCost` | 纪念日 / 回忆 |
| `HeroStickers` | （见英雄模块） | |
| `SpecialEvent` | `HeroSellEvent`、`PirateInvasion`、`SellEvent`、`SpecialEventRefresh` | 特殊事件 |
| `Chest` | `Chest` | 宝箱 |
| `QualityUpdateItem` | `QualityUpdateItem` | 品质升级 |

---

## 十七、系统 / 基础 (ConstConfig / TimeCycle / 等)

| 表 | 主要 sheet | 功能 |
|---|---|---|
| `ConstConfig` | `ConstCfg` | 全局常量 |
| `TimeCycle` | `TimeCycle`、`TimePoint` | 时间周期 |
| `Date` | （见上） | |
| `Property` | `Property`、`BuffTemplate` | 属性 + Buff 模板 |
| `Slots` | `Slots` | 槽位 |
| `Research` | `Research`、`KVKResearchInfo`、`KVKResearchStageInfo` + `#Sheet1` | 研究 |
| `Idle` | `IdleFish`、`IdleLevel`、`IdleReward`、`IdleWeapon`、`IdleWeaponLevel` | 基础挂机（≠ ActvIdle） |

---

## 十八、多语言 / 国际化 (i18n)

| 文件 | 功能 |
|---|---|
| `data/i18n/Text.xlsx` | 总翻译表（16 语言：cn/en/sp/fr/id/de/kr/zh/ru/ua/jp/it/pl/po/tr/th，改 TXT_ 需全填齐） |
| `data/i18n/LocalLanguage.xlsx` | 策划案 `Text_` 文本来源 |
| `data/i18n/CoderTID.xlsx` | 程序员 TID 来源 |

**改这些表不用本技能** —— 走 `.claude/skills/x3-translation-automatic/SKILL.md`。配置表里的 `TXT_*` 字段通过扫描自动同步进 Text.xlsx。

---

## 跨表引用检测命令速查

```bash
# 1. 看某表（含 sheet 名）被哪些表引用
Grep "<SheetName>" tsv/

# 2. 看自己表的所有外键列（行 2）
sed -n '3p' tsv/<Table>__<Sheet>.tsv | tr '\t' '\n' | cat -n | grep -v "^.*$\t$"

# 3. 全量跨表引用扫描（产物：xref_errors_report.tsv）
python scripts/xref_scan_full.py

# 4. CLI 查表内容
python Tools/query_table.py schema <TableName>
python Tools/query_table.py query  <TableName> ID=<n>
python Tools/query_table.py search <关键词>
```

---

## 自定义复合类型（`data/custom_types.json`）

行 1 字段类型形如 `CXxx` / `CXxx[]` / `{int:CXxx}` 的列，单元格存 JSON。所有 `CXxx` 在 `data/custom_types.json` 声明。

- 改 schema 要 fail-fast 兼容（导表 + pre-push 都会校验）
- 字段名首字母大写
- 消息名必须 `CXxx` 形式（C 开头 + 第二字符大写）
- `domain`：`A`=两端、`C`=客户端、`S`=服务端
- 改 `custom_types.json` 属于 **schema 变更**，不在本技能范围；让用户走结构变更专项

---

## Mapping 维护建议

- 加新表时在对应模块加一行
- 表/sheet 重命名时同步改
- 旧表 deprecated 时打 `(deprecated)` 标签别删，保持历史可查
- 行数较多的 xlsx 列出主 sheet 即可，不全列子 sheet——避免 mapping 失去概览功能

*最后更新：见 git log*
