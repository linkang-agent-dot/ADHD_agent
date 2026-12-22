# ActivityConst.TriggerType 编号登记

- **源文件**：`client/Assets/Scripts/CSShared/Common/Const/ActivityConst.cs`（类 `ActivityConst`，`#region TriggerType`）
- **规则**：全局单调递增。网页端编辑本文件 → 取下表最大编号 +1（允许跳号、欠番不补）→ 提交即占号；被"文件已变更"挡回＝有人刚占号，刷新取更大号重来 → 回 x3-project 功能分支追加同名 const 并实现。
- **同步**：策划在配置表（ActivityCfg / gdconfig）里填的 TriggerType 必须与常量值一致。
- 机制详见 [README](./README.md)。

| 编号 | 常量名 | 含义 | 功能/Jira | 预约分支 | 预约人/日期 |
|----|--------|------|-----------|---------|-----------|
| 1 | TRIGGER_TYPE_SIGN | 签到 | 历史 | — | — |
| 2 | TRIGGER_TYPE_GROWTH | 玩家等级成长 | 历史 | — | — |
| 3 | TRIGGER_TYPE_WONDER_TASK | 奇观任务 | 历史 | — | — |
| 4 | TRIGGER_TYPE_ROMANCE_TASK | 七日活动任务 | 历史 | — | — |
| 5 | TRIGGER_TYPE_TASK | 活动任务 | 历史 | — | — |
| 6 | TRIGGER_TYPE_SINGLE_STAGE_RANK | 单阶段积分排行榜 | 历史 | — | — |
| 7 | TRIGGER_TYPE_MULTI_STAGE_RANK | 多阶段积分排行榜 | 历史 | — | — |
| 8 | TRIGGER_TYPE_EXERCISE | 沙盘活动 | 历史 | — | — |
| 9 | TRIGGER_TYPE_INTELLIGENCE | 限时情报怪活动 | 历史 | — | — |
| 10 | TRIGGER_TYPE_LUCKY_WHEEL | 转盘活动 | 历史 | — | — |
| 11 | TRIGGER_TYPE_BATTLE_PASS | 战斗通行证 | 历史 | — | — |
| 12 | TRIGGER_TYPE_UNION_SINGLE_RANK | 联盟单阶段积分排行榜 | 历史 | — | — |
| 13 | TRIGGER_TYPE_EXCHANGE | 兑换活动 | 历史 | — | — |
| 14 | TRIGGER_TYPE_RESIGN | 补签活动 | 历史 | — | — |
| 15 | TRIGGER_TYPE_CRAFTING | 制作活动 | 历史 | — | — |
| 16 | TRIGGER_TYPE_SHIP_EQUIP_EXERCISE | 船只装备挑战活动 | 历史 | — | — |
| 17 | TRIGGER_TYPE_FISHING | 钓鱼活动 | 历史 | — | — |
| 18 | TRIGGER_TYPE_PUZZLE | 拼图活动 | 历史 | — | — |
| 19 | TRIGGER_TYPE_INVADE | 入侵活动 | 历史 | — | — |
| 20 | TRIGGER_TYPE_KVK | KVK活动 | 历史 | — | — |
| 21 | TRIGGER_TYPE_HERO_PIECE_EXCHANGE | 英雄碎片兑换 | 历史 | — | — |
| 22 | TRIGGER_TYPE_BATTLE_PASS_SCORE | 积分BP | 历史 | — | — |
| 23 | TRIGGER_TYPE_REVIVE | 复活士兵 | 历史 | — | — |
| 24 | TRIGGER_TYPE_CROSS_PREPARE | 跨服准备阶段 | 历史 | — | — |
| 25 | TRIGGER_TYPE_MAIL | 留存活动 | 历史 | — | — |
| 26 | TRIGGER_TYPE_WISHING | 许愿活动 | 历史 | — | — |
| 27 | TRIGGER_TYPE_PAY_SIGN | 登录养成手册 | 历史 | — | — |
| 28 | TRIGGER_TYPE_VOYAGE | 航海之路 | 历史 | — | — |
| 29 | TRIGGER_TYPE_PROGRESS_PACK | 进度礼包 | 历史 | — | — |
| 30 | TRIGGER_TYPE_KVK_SEASON | KVK赛季活动 | 历史 | — | — |
| 31 | TRIGGER_TYPE_DONATE | 捐献活动 | 历史 | — | — |
| 32 | TRIGGER_TYPE_TRANSPORT | 运输船活动 | 历史 | — | — |
| 33 | TRIGGER_TYPE_KVK_BATTLE_PASS | KVKBattlePass | 历史 | — | — |
| 34 | TRIGGER_TYPE_HERO_UP | 英雄进阶 | 历史 | — | — |
| 35 | TRIGGER_TYPE_RANK_POWER_CAP | 声望排行榜 | 历史 | — | — |
| 36 | TRIGGER_TYPE_KVK_MONUMENT | KVK丰碑争夺 | 历史 | — | — |
| 37 | TRIGGER_TYPE_BOUNTY | 悬赏令 | 历史 | — | — |
| 38 | TRIGGER_TYPE_TAVERN_ADVENTURE | 酒馆奇遇 | 历史 | — | — |
| 39 | TRIGGER_TYPE_KVK_TASK | 赛季日常任务 | 历史 | — | — |
| 40 | TRIGGER_TYPE_DIAMOND_REBATE | 钻石返利 | 历史 | — | — |
| 41 | TRIGGER_TYPE_EXPD_SEASON_HERO | 赛季英雄 | 历史 | — | — |
| 42 | TRIGGER_TYPE_UNION_TASK | 公会任务 | 历史 | — | — |
| 43 | TRIGGER_TYPE_HERO_SECRET | 英雄秘密 | 历史 | — | — |
| 44 | TRIGGER_TYPE_HERO_UP_ROUTE | 武道大会 | 历史 | — | — |
| 45 | TRIGGER_TYPE_COMMUNITY | 社区活动 | 历史 | — | — |
| 46 | TRIGGER_TYPE_UNION_MERGE | 公会合并 | 历史 | — | — |
| 47 | TRIGGER_TYPE_HERO_SKILL_SELL | 英雄技能售卖 | 历史 | — | — |
| 48 | TRIGGER_TYPE_DAILY_RANK | 日常小榜 | 历史 | — | — |
| 49 | TRIGGER_TYPE_ACTIVITY_UNDERPANTS | 内裤活动 | 历史 | — | — |
| 50 | TRIGGER_TYPE_WISHING_POOL | 许愿池 | 历史 | — | — |
| 51 | TRIGGER_TYPE_HERO_SKILL_TRY_OUT | 英雄技能试用 | 历史 | — | — |
| 52 | TRIGGER_TYPE_DWARF | 小矮人活动 | 历史 | — | — |
| 53 | TRIGGER_TYPE_GVG | GVG活动 | 历史 | — | — |
| 54 | TRIGGER_TYPE_SCORE_GUILD_INTERNAL | 公会内排名 | 历史 | — | — |
| 55 | TRIGGER_TYPE_HERO_CHAMPION_ROAD | 天下第一武道冠军之路 | 历史 | — | — |
| 56 | TRIGGER_TYPE_VISIT_PACK | 拜访礼包活动 | 历史 | — | — |
| 57 | TRIGGER_TYPE_SOLDIER_EQUIP_TASK | 士兵装备任务 | 历史 | — | — |
| 58 | TRIGGER_TYPE_HERO_VERIFY | 英雄验证 | 历史 | — | — |
| 59 | TRIGGER_TYPE_WONDER_SCORE | 奇观积分 | 历史 | — | — |
| 60 | TRIGGER_TYPE_MECHA_WHEEL | 双圈机甲转盘 | 历史 | — | — |
| 61 | TRIGGER_TYPE_NEW_QUEUE | 新兵排队充值 | X3NEW-591 队列礼包强化（commit ae1cca9b03f，代码实际值为 61） | — | — |
| 62 | —（欠番） | | 原误登记为 NEW_QUEUE，代码从未使用 62，实际落地为 61 | | |
| 63 | TRIGGER_TYPE_CHAIN_PACK | 链式礼包活动 | 历史 | — | — |
| 64 | TRIGGER_TYPE_CHOICE_GIFT_PACK | 三选一礼包 | X3NEW-604 首充三档选一礼包（commit c229f957a9a） | — | — |
| 65 | TRIGGER_TYPE_COIN_PUSHER | 推币机 | 推币机 | — | — |
| 66 | TRIGGER_TYPE_ALLIANCE_IPO | 联盟IPO | 联盟IPO（X2→X3 迁移） | dev_x3_800_IPO | gaoyadong/2026-06-16 |
| 67 | TRIGGER_TYPE_RED_PACK | 联盟红包活动 | X3NEW-联盟红包活动（commit ab91efb15c2，UIActvRedPack） | — | — |
| 68 | TRIGGER_TYPE_SLG_METEOR_WAR | 陨星之争/抢车位 | 陨星之争/抢车位（X2→X3 迁移） | dev_X3NEW-803 | gaoyadong/2026-06-16 |
| 69 | TRIGGER_TYPE_PAY_GACHA | 惊喜藏品屋 | 惊喜藏品屋付费抽奖收集活动（CollectionPayGacha, X2→X3 迁移） | dev_x3_jhl | jianghualiang/2026-06-30 |
| 70 | TRIGGER_TYPE_WEEKLY_CARD | 活动自选周卡 | X3NEW-自选周卡（commit bc77d823d54） | — | — |
| 71 | TRIGGER_TYPE_WORLD_CUP_GUESS | 世界杯竞猜（二选一助威礼包） | X3NEW-世界杯竞猜（commit e5e2f0dbb83） | — | — |
| 72 | TRIGGER_TYPE_SIREN_MEMORY | 深海失忆（海妖记忆回溯活动） | X3NEW-2197（commit e7abb319926，换皮自内裤的踪迹 type=49） | — | wangjuanhan/2026-07-30 |
| 74 | TRIGGER_TYPE_TRAVEL_DATE | 与她同游 | X3NEW-与她同游约会活动（5地点找珍贵回忆，命中发R5炫彩卡） | dev_jhl_raidant_card | jianghualiang/2026-07-19 |
| 81 | TRIGGER_TYPE_PIONEER_CITY | 拓荒者之城 | X3NEW-2038（commit a91c4430e47） | — | zhangli/2026-07-09 |
| 82 | TRIGGER_TYPE_BP_FUND | BP集结奖励（基金） | X3NEW-2041 8月马戏节-BP集结基金（commit a8bf162f40f） | — | zhangli/2026-07-13 |
| 83 | TRIGGER_TYPE_CIRCUS_GACHA | 马戏节扭蛋机（免/付双池加权抽奖，单服活动） | X3NEW-马戏节扭蛋机阶段1（commit b68261ca862） | — | linkang/2026-07-10 |
| 85 | ~~TRIGGER_TYPE_AC~~ → 实际被 `ACTV_TYPE_DIG_KEYS`（挖孔/异星探索）占用，**该功能未登记** | AC 已让号至 90，勿再取 85 | 本行原为 X3NEW-515 AC（2026-08-07 登记）；挖孔未占号即在 dev 用了 85（`gdconfig/Tools/table_exporter/def/actvonline_def.py` 注释标 2026-08-03 加，归 SINGLE_SERVER 集合），2026-09-15 发现时其配置已并入 dev，故 AC 主动让号 | — | gaoyadong/2026-09-15 修正 |
| 86 | TRIGGER_TYPE_MARBLE | 庆典弹弹乐（弹珠GACHA，P2 MarbleGacha 迁移） | X3NEW-庆典弹弹乐：5 发射口打弹珠撞幸运环、底部 7 槽产出弹珠币 | dev_festival | zhangli/2026-08-17 |
| 90 | TRIGGER_TYPE_AC | AC战场-边境夺宝（联盟 vs 联盟跨服 PvP） | X3NEW-515 卫星战场玩法迁移（由 85 让号而来；活动 ID 同步 108501→109003） | dev_X3NEW-515_ac | gaoyadong/2026-09-15 |
| 91 | TRIGGER_TYPE_SIREN_SECRET | 缚饰秘密问答（A2「主仆私语」，无主体秘密收集） | X3NEW-3430 海妖装备(缚饰)开放期框架活动 A2：新增一版而非改现有酒后闲谈（PRD 5.2「105001~105006 六期在跑，不能动其表结构与逻辑」）；玩法复用 43 的 UI 与代码，配置走新表 SirenSecretActv（无 MainHero，不绑定英雄/海妖，PRD 3.3-①③） | dev_X3NEW-3430_SirenActv | liuweiwei/2026-09-16 |
| 92 | TRIGGER_TYPE_WINE_CUP | 猜酒杯（N 杯排列猜色小游戏 + 挂机产出） | X3NEW-猜酒杯：P2 `event_color_guess`（代码层 WineCup，源自 P2 深海节日）搬运；每关 N 杯装 N 种不同酒、猜排列，服务端反馈「哪几杯对」并锁定，消耗 = 单价 × 剩余未锁定杯数；含放大镜揭示、挂机产币、兑换商店（走通用 ActvExchange）、成就礼包（CAchievePack UnlockType=4） | feature/winecup | zhangli/2026-09-17 |
| 94 | TRIGGER_TYPE_KVK_SUPPLY | 魔海补给（KVK 赛季月卡，挂赛季组 3001～3006，每份 7 天领每日补给，含一键购买） | X3NEW-KVK魔海补给与霜锚礼包（MR !4504，合并提交 06d82d0440d） | X3NEW_dev_kvk_supply | linzhangting/2026-10-28 |
| 100 | TRIGGER_TYPE_ACTV_RETURN_BUFF | 回归BUFF | X3NEW-2316 回归玩家二期·4 类系统级增益 BUFF 独立子活动(策划分段=BUFF 类活动 100 段) | dev_X3NEW-2316_UserBack2 | liuweiwei/2026-07-20 |
| 500 | TRIGGER_TYPE_ACTV_RETURN_NEWSERVER | 新区奖励 | X3NEW-2316 回归玩家二期·老服流失玩家导流至新服创角领邮件奖励(策划分段=跨服/新区类 500 段) | dev_X3NEW-2316_UserBack2 | liuweiwei/2026-07-20 |
| 501 | TRIGGER_TYPE_FISHING_GAME | 钓鱼小游戏（P2 FishingGame 完整迁移，双渔场、鱼市、图鉴与重量榜） | P2→X3 钓鱼活动迁移；独立于旧 Fishing=17 | dev_festival_11 | zhangli/2026-10-13 |
| 502 | TRIGGER_TYPE_METEOR_LANDING | 陨潮争夺（两场限时跨服陨石采集争夺） | 陨潮争夺独立活动 | codex/meteor-landing | yaoyuanchao（Codex 代登记）/2026-10-15 |
| 503 | TRIGGER_TYPE_UNION_RECHARGE_BARGAIN | 联盟累充团购（固定联盟累充解锁五档折扣、跨服首达增益） | P2活动21129557完整迁移到X3 | dev_festival_11 | zhangli（Codex代登记）/2026-10-22 |
