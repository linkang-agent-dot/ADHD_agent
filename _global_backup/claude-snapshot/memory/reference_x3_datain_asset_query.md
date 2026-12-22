---
name: x3
description: X3 Datain 查皮肤/道具拥有率、R级分布、付费额的正确口径——asset_id 带类型前缀是最大坑
metadata: 
  node_type: memory
  type: reference
  originSessionId: 490ce72b-3baa-4614-9fe0-430f6331e079
  modified: 2026-09-09T09:43:18.168Z
---

X3 Datain（TRINO_HF, v1090）查外显/道具的**拥有率、R级分布、付费额**。脚本走 `C:\ADHD_agent\skills\ai-to-sql\scripts\_datain_api.py` 的 `execute_sql(sql,'TRINO_HF')`。

## 🔴 最大坑：asset_id 带类型前缀（裸 ID 全返 0）
`ods_user_asset` / `dl_active_user_asset_balance_d` 里 **asset_id 是带类型前缀的字符串**，不是裸数字 ID：
- 道具：`Item_5303401`（英雄皮肤道具）、`Item_81101`(岛屿皮肤道具·永久)/`Item_81103`(3天)/`Item_81104`(7天)
- 皮肤本体：`Skin_1011`（岛屿皮肤解锁，岛屿皮肤的"拥有"看这个）、`Hero_1034`（英雄）、`FurnitureSkin_1003`（家具皮肤）
- ⚠️ `asset_id='5303401'`（裸）→ **0 条**；必须 `asset_id='Item_5303401'`。`change_type` 也是字符串，用 `change_type='1'`（不是 `=1`，否则 varchar=integer 报错）。
- **不知道前缀就反查 `dim_asset`**：`SELECT asset_id,asset_name FROM v1090.dim_asset WHERE asset_name LIKE '%海风旅者%'` → 给出真实 asset_id。
- 🔴**一个英雄有多个资产形态，查"解锁英雄人数"必须合并去重**（2026-07-29 皮肤获取率案踩坑）：`Item_500XX`=本体、`Item_500XXn`=晋升形态（如格蕾丝 `Item_50001`本体+`500011`史诗+`500012`传奇；霍普金斯 `50034`+`500341`）。**只查本体 → 分母偏小甚至为 0**，实测斯隆本体 0 人、克里斯塔尔仅 2 人，算出 500%/210700% 的假获取率；合并后 106/99 才对。
  - **一条 SQL 解决（别逐英雄查，31 个英雄逐条查会跑超 10 分钟超时）**：本体与晋升形态**前 10 字符相同**，故 `SELECT substr(asset_id,1,10) AS base, count(distinct user_id) FROM ods_user_asset WHERE asset_id IN (<dim_asset 反查的全部英雄资产>) AND change_type='1' AND <服段> GROUP BY 1`，base 即英雄键（`Item_500XX`）。⚠️各形态人数**不能相加**（同一玩家会重复计）。
  - 英雄资产全集反查：`SELECT asset_id,asset_name FROM v1090.dim_asset WHERE asset_id LIKE 'Item_50%' AND asset_name LIKE '英雄-%'`（80 条）。
  - **成品脚本**＝`skills\p2-festival-monitor\x3_skin_ownership.py`（全皮肤清单×获取率，`--all-servers` 切全服，产出同目录 json）。
- ⚠️**英雄本体别用 `Hero_10xx`**（dim_asset 里有但 ods_user_asset/余额快照**流水全零**=假资产形态，2026-07-10 实证）：英雄获得的真实形态=**`Item_50xxx`「英雄-XX」**（规律=50000+英雄尾号：爱莉希雅 Item_50040/霍普金斯 Item_50034/诺娃 Item_50055；晋升形态带后缀如 Item_500341）。查英雄保有一律 `asset_id='Item_50xxx' AND change_type='1'`。

## 海妖皮肤怎么查（2026-10-08）
海妖皮肤(MechaSkin 表，如 40020202 紫夜迷航)**没有 `Skin_`/`MechaSkin_` 资产形态**，拥有口径=解锁道具 `Item_54001`(永久)/`Item_54002`(7天) 的 change_type=1；获得即 use_item 消耗，余额恒 0。渠道看 reason_id(榜结算=`Mail`，挖孔关卡=`dig_keys_reward`)。脚本范本=`KB\产出-数据分析\X3_周年庆_挖孔分R_20261008\siren_skin_flow.py`。
- **海妖本体拥有（2026-10-16）**：数仓无海妖本体资产、无 mecha 表；代理＝碎片 `Item_22000x`（2提亚马特/3阿斯忒里亚/4斯库拉）`change_type='2' AND reason_id='mecha_skill_upgrade'` 的去重人数（下限，只解锁没升技能的不算）。结果=`KB\产出-数据分析\X3_海妖拥有率_20261016\`。

## 排行榜名次怎么还原（2026-10-08）
数仓**没有排行榜表**；积分来自消耗某道具的榜(挖孔=铲子)用 `ods_user_asset` 该道具 change_type=2 求和排序即可代理名次，再用榜奖专属道具(如皮肤)的 Mail 获得者校验前 N 名。内部/测试号特征=大量 buy_gift 获得但无对应订单、只活跃 1-2 天，排名时要剔除。

## 没关卡埋点时还原「打到第几关」（2026-10-08）
关卡活动每关通关奖励若是单件道具：从配置把每关（道具,数量）跟全表其他奖励比对，挑出唯一签名的关；`ods_user_asset` 按该活动 reason_id（挖孔=`dig_keys_reward`）命中的最高唯一关=最远关卡。☠`change_count` 是 bigint，比较别加引号（`change_type` 才是字符串）。范本=`KB\产出-数据分析\X3_周年庆_挖孔分R_20261008\dig_level_funnel.py`。

## ★纪念卡怎么查（2026-09-09 实证，`Card_` 那批是别的东西）

| 东西 | asset_id | reason_id 特征 |
|---|---|---|
| **纪念卡** | **`Item_180xxx`**（如 `Item_180084` 鎏金魅影） | `activity_reward` / `activity_exchange` / `buy_gift` / `Mail` / `use_item` |
| **集卡册**（完全另一个系统） | **`Card_1123xxxx`** | `card_gallary_donate` / `card_gallary_recycle` |

☠ 别混：我先按 `Card_%` 捞，结果全是集卡册流水、还撞上 **100 行截断**（本文别处记过这个坑），
白跑一轮。**先 `dim_asset` 反查再查**：
```sql
SELECT asset_id, asset_name FROM v1090.dim_asset WHERE asset_name LIKE '%纪念卡%'
```

### 列名坑：是 `change_count` / `balance`，不是 `change_num`

`ods_user_asset` 的数量列叫 **`change_count`**，余额列 **`balance`**。
写 `change_num` 直接 `Column cannot be resolved`。忘了就先 `SELECT * FROM v1090.ods_user_asset LIMIT 1` 看列。

### ✅ 纪念卡「末余额恒为 0」是正常的，别当异常

纪念卡是**用掉即转成图鉴等级**的消耗品 ⇒ 获得总量 == `use_item` 消耗量、余额 0。
本次三张卡都是收支完全平（69/69、5/5、24/24），这不是数据错。

### ★判「某玩家某道具数据不对」= 按 `reason_id` 拆获得渠道 + 同族横比

别只看总量/余额（那样看不出问题）。**按 `reason_id` 分组，再拿同批同族的道具横比**：

```sql
SELECT asset_id, change_type, reason_id, count(*) cnt,
       sum(TRY_CAST(change_count AS bigint)) total,
       max_by(TRY_CAST(balance AS bigint), created_at) last_bal, max(partition_date) last_d
FROM v1090.ods_user_asset
WHERE user_id='<uid>' AND asset_id IN (<同族全部 asset_id>)
GROUP BY 1,2,3 ORDER BY 1,2,3
```
**本次产出**：玩家 729515（服1460）三张卡里，`Item_180083` 有 `activity_reward` 44 张、
`Item_180090` 有 9 张，而 **`Item_180084` 一张 `activity_reward` 都没有**（只有兑换店 2 + 付费礼包 3）
⇒ 和配置侧「84 在 Reward 表只有 2 行且都挂付费成就礼包，83 有 29 行含 18 组免费渠道」完全对上。
⇒ **不是玩家数据错，是该道具的免费投放渠道没配**。玩家感受＝「同批两张卡，一张能白拿一张只能买」。

## 拥有率（曾获得=拥有，外显永久）
```sql
SELECT count(distinct user_id) owners
FROM v1090.ods_user_asset
WHERE asset_id='Item_5303401' AND change_type='1'
  AND TRY_CAST(server_id AS INTEGER) BETWEEN 1000 AND 1880   -- 1-88/89服
```
- 岛屿皮肤拥有口径优先用 `Skin_xxxx`（解锁本体）；英雄皮肤用 `Item_530xxxx`（道具，皮肤"使用后获得"）。
- 拥有率分母：MAU = `ods_user_login` 近30天去重(`partition_date>='YYYY-MM-DD'`，partition_date 是 **varchar**)；或累计登录总玩家。

## 拥有者 × R级分布
join `dl_user_rlevel_all_info`（按日快照，game_cd=1090，rlevel=chaoR/daR/zhongR/xiaoR=超/大/中/小R；表不全→未命中=未分级）：
```sql
WITH o AS (SELECT DISTINCT user_id FROM v1090.ods_user_asset WHERE asset_id='Item_5303401' AND change_type='1' AND <服段>)
SELECT COALESCE(r.rlevel,'未分级') lv, count(DISTINCT o.user_id) c
FROM o LEFT JOIN (SELECT user_id,rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='<最新>') r
  ON CAST(o.user_id AS varchar)=CAST(r.user_id AS varchar)
GROUP BY 1
```

## 拥有者付费额
join `ods_user_order`（pay_status=1；🔴USD 口径只有一种正确写法: `currency_type='usd' ? actual_charge : pay_price`——**别写 `IN ('usd','TOKEN')`**，TOKEN 的 actual_charge 自 2026-06-02 起是代币单位=USD×100，写错直接把代币付费玩家放大 100 倍（2026-08-27 马戏大富翁 Top 榜实测：某玩家被算成 $210,900，真实 $5,768）。见 [[workflow_data_analysis_must_check]]）。可算终身付费 / 某活动礼包付费（iap_id IN 礼包集）。礼包名反查 `dim_iap.iap_id_name`。
> ⚠️ 2026-09-23 已修正：收入写法统一成 **`sum(pay_price)` + `pay_status=1`**（usd 单 actual_charge==pay_price，数值与本文公式一致；统一写法少一处出错点，TOKEN/RUB 等本地币单永远别碰 actual_charge）；裁定依据=workflow_data_analysis_must_check「X3 订单收入一律 sum(pay_price)」+ reference_data_analysis_playbook 08-24「收入公式统一」；详见 skill `x3-data-regression` SKILL.md 第 8 节

## 🔑 reason_id + reason_sub_id：按来源拆资产变动（隔离竞猜/免费领取等）
`ods_user_asset` 有 **`reason_id`(来源类型)** + **`reason_sub_id`(来源具体id)** + reason_sub_id_level/reason_status。这是按「为什么获得」拆资产流水的关键（订单表拆不出免费/非付费时用它）。
- Item_1146(世界杯抽奖券)获取 reason_id 分布(2026-06-27实测)：**`buy_gift`(买礼包,reason_sub_id=礼包号)** / `activity_battle_pass_score_reward`(BP) / `activity_reward`(累充/签到等) / item_op_activity_unclaimed_reward。
- **竞猜参与(含免费!)的正确查法**=`asset_id='Item_1146' AND change_type='1' AND reason_id='buy_gift' AND reason_sub_id LIKE '894%'`,按 reason_sub_id 分组=每个竞猜礼包的领取(免费档894xx0=进界面+选队=触达;付费894xx1/2/3=买家,与订单表对得上)。
- **界面触达率代理**=免费竞猜领取distinct人数 / 55服DAU(`ods_user_login` distinct,同期);竞猜无UI曝光埋点([[reference_x3_config]]),免费参与率是最佳触达代理(领免费=必进界面选队)。2026-06-27 D0实测=2192/6375=34.4%,付费23人/0.36%,免费→付费转化1.05%。
- 通用:任何"买礼包/免费领礼包"参与都可用 `reason_id='buy_gift' + reason_sub_id=礼包号` 拆,不限竞猜。
- 📈**竞猜免费→付费漏斗发现(2026-06-29实测,累计D0-D3)**:免费档参与4532人;各付费档买家 $4.99=29/$9.99=23/$19.99=12人(随价递减);**免费→$9.99转化率=23/4532=0.51%**;★**$9.99买家100%先领过免费包**(0人不碰免费直接买付费)→验证"免费竞猜=付费入口/漏斗顶"飞轮设计成立,免费引流是付费前置。算法:免费=reason_sub_id%10=0,$4.99/$9.99/$19.99=%10=1/2/3,转化=两集合 pid(user_id||server_id) INTERSECT。
- ⚡**ods_user_asset 近实时(2026-06-29实证)**:`created_at`/`event_start_time` = **timestamp(6) 北京时间**(time_zone_name=Asia/Shanghai),ETL 滞后仅~10min(etl_time)→**可做小时级/实时分析**(不像订单表 T+1)。⚠️SQL 比较 created_at 必须用 `TIMESTAMP '2026-06-29 13:00:00'` 字面量(timestamp≠varchar,直接字符串比报错)。免费档=`CAST(reason_sub_id AS INTEGER)%10=0`(竞猜免费包894xx0,结尾0)。重复领取查法=`GROUP BY user_id,server_id,reason_sub_id HAVING count(*)>1`;玩家跨小时去重重叠用 `INTERSECT`。
- ✅**更正(2026-08-28 马戏拼图事故实证)：活动奖励能精确拆到 cfgId——但不在 asset 表，在 `ods_user_activity_result`**。该表 **`attribute1` 列 = `{"activityCfgID":101831}`**（服务端 `LogActivityRewardBI` → `BIUserCommonActivityResult.ActivityRewardReceived` 打的点），**`reward` 列 = 本次发放内容 JSON，键为 `{itemType}_{itemID}`**（如 `{"1_1210":5}`＝马戏勋章x5、`{"1_180083":1,"1_1210":20,"1_1002":2000}`＝集齐大奖包）。另有 `activity_type`(=ActvType)、`activity_step`/`activity_total_step`(已领档次/总档次)、`activity_start_time`/`activity_end_time`(可用来区分同类型不同期活动)、`target_id`(=user_id)。
  → **判「某活动实际发了什么给谁」一律走这张表**。它比 asset 表多两样关键信息：**能锁到具体 cfgId**，以及**能区分「发了什么」**（同一活动发错东西时，asset 口径只会看成「没领」）。
  → ⚠️**污染程度要按道具分别判，别一刀切说 asset 口径不可用**（2026-08-28 复核实证）：马戏勋章 `Item_1210 x5` 走 asset 口径其实很干净（与 cfgId 口径 3,311 vs 3,314 条，差 0.09%，且全服无一条落在活动服段之外）；但 `Item_1057 航海罗盘 x3` 严重污染（常驻航海之路拼图的连线奖 603702 与错发的 603705 **内容完全一致**，同批服同时在跑，asset 层拆不开，误差达 3 倍）。**判据＝该道具/数量组合是不是某活动独占**。
  → 同理 `ods_user_task`（`task_id/status=1`）记录了**任务级完成**，拼图 25 格逐格可还原（`task_id = 组基址 + (行-1)*5 + (列-1)`），是算「应得」的真源。
- ⚠️**（下面这条只适用于 asset 表）活动奖励类在 `ods_user_asset` 里拆不出单个cfgId**:`activity_reward`/`activity_daily_free_reward`/`activity_resign` 的 **reason_sub_id 都是空**,且 **asset 表 activity_id 列全空**(没用)→无法把签到(101403)等精确锁到单活动。只有"买礼包"(buy_gift)带reason_sub_id=礼包号。签到的最佳口径=`reason_id='activity_daily_free_reward'`(每日免费奖励·签到走它,但可能含其他每日免费活动,非严格101403);补签=`activity_resign`(给Item_1002钻·小众·付费玩家0)。
- **付费玩家触达对比口径(2026-06-27 D0实测)**:付费玩家=`ods_user_order pay_status=1`当日distinct(55服);触达=JOIN asset对应reason的distinct user。结果:付费玩家499,**竞猜触达316/63.3%**(buy_gift 894%) vs **签到94.2%**(daily_free_reward)。付费玩家碰竞猜概率≈普通DAU(34.4%)的2倍。⚠️今日订单数仓T+1延迟(订单max分区滞后1天),"今天"无数据时用最新可用日。

## 道具获取量「异常增加」排查口径（2026-07-06 Item_11005 案）
- **先看绝对量再定级**：低流通道具的小时倍数放大（5~10倍）可能只是 +30个/小时的正常波动，别按倍数直接报事故。
- 三步：小时聚合对基线（前2天同时段+当天其余23h）→ 窗口内按 reason_id+reason_sub_id 拆来源 → 按 user_id+server_id 看集中度（少数人高频=疑刷；同服一批人=活动结算潮；全服普涨=运营发放）。
- **`shopitem_buy_item` 的 reason_sub_id 格式 = `{ShopID}_{ShopItemID}`**，直接反查 `C:\x3\gdconfig\tsv\Shop__ShopItemCfg.tsv` 秒定位商品/货币/单价/限购（如 1501_1501017 = 争霸赛商店1501 商品1501017）。
- 定性铁证=对价配对：每笔入账同毫秒应有对应货币扣减；多玩家秒级同 timestamp 是 BI 批量落盘特征、非脚本。
- ⚠️ **定性前必须回看 ≥2 个完整业务周期**：本案初查只回看 6 天恰落在周期谷底，得出「该商品 07-04 才放量」的错觉，差点把双周例行误判成新事件；拉长到 6 周后确认每期结算都有同款峰。
- **公会争霸赛周期锚点（监控白名单可用）**：双周制、**周六结算**（实测 06-06→06-20→07-04，下期 07-18），结算邮件=MailTemplate 2000029（徽章 Item_1123 入账 `reason_id='Mail' AND reason_sub_id='2000029'`，另 2000035=击败奖励），结算日大峰+3~5 天领取衰减尾 → 结算后 1~3 天争霸赛商店（Shop 1501）兑换小峰。「兑换峰与 2000029 同期出现」= 正常，勿报异常；峰值逐期抬升=参赛服数自然增长（57→62→75 服）。
- **BI 道具异常告警系统（bi-docs.tap4fun.com/数据分析报告/Asset_anom/，报告名 `x3_anom_report_{Item}_{时间}.html`）**：脚本 `X3_asset_detect_anomolyV02.R` 每小时扫 104 个道具；两阶段判定=①S-H-ESD(α=0.005)+涨幅>30% 预筛 → ②R1 单渠道暴起(贡献≥30% 且>14d同时段P99×4)/R2 少数人刷量(人均×10 且人数更少) 命中才推钉钉。数据源 `dm.asset_hour_detail`+ods 明细。报告 Part3 有 100 天 ESD 历史清单——**争霸赛双周周六凌晨潮每期都被统计层检出**（04-11 起 7 期全在），07-05 之前未推送疑因系统 6 月中后才上线（待向数据部核实）。误报白名单建议：归因=争霸赛商店(1501_*)且当日有 2000029 邮件峰→只记录不推送。
- **「同时段采样」监控的盲区（2026-07-06 实证）**：用户的道具获取监控=每天只采 10~11 点档对比 30 天。争霸赛兑换潮往期集中在**北京凌晨 4~6 点**（玩家时区活跃段），10 点档一直没量所以从未报警；07-05 报警纯属 1270 服公会碰巧 10:16~10:45 集中兑换。教训：①同时段采样天然漏掉发生在其他小时的周期性事件，排查"为什么之前没报"先拉结算日全天分小时分布；②该监控名义"人均"实际按总量触发（历史 10 点档人均 4.0/5.0 的单人多买日均未报，总量 35 才报）——判读报警先核实际生效口径。建议规则：总量异常 且 当日无 2000029 结算邮件峰才报警。

## 养成线缺口/饱和度三件套查法（2026-07-14 手册推广案实测，源自尼罗回归饱和度法）
问"某养成线还有多少付费空间"用三个数拼：①**需求宽度**=近30天 `change_type='2'` distinct 消耗人数；②**需求强度**=消化率(消耗量/获取量，数量列=`change_count` 需 TRY_CAST，80%+=供不应求)；③**库存薄度**=`dl_active_user_asset_balance_d` 最新分区 `approx_percentile(balance,0.5)` 中位余额 ÷ 人均日耗 = runway 天数（≤2天=到手即耗=缺口敞开）。⚠️两坑：balance 快照**无 server_id**（不分服段，只能全局）；`reason_id='buy_gift'` **含免费礼包**（付费供给要交叉订单表口径，别直接当付费量）。X3 核心养成材料 asset_id 速查：美酒7002/万能信物52001-3/传奇技能书19003/阅历1008/木板55100/金属55101/屏障55004/秘币1143/**海妖驯养经验1142**/海妖碎片220002-3/装备袋165905（全带 `Item_` 前缀）。海妖线付费货架=2009招募链式/2014秘币弹窗/2810驯养链式/30009经验周卡；秘币100%付费无免费渠道。**消耗者等级分布查法**：`ods_user_asset` 事件行自带 `player_level` 列(事件时点等级),按 change_type='2' 分桶即得"哪个等级段在耗这条养成线"(2026-07-14实测:改装/海妖消耗量89%/84%在20级后)。**系统解锁点真源**=gdconfig `FunctionUnlock__FunctionUnlock.tsv`(c8玩家等级/c7开服时间闸门);⚠️命名映射:海妖=机甲(枚举SirenMecha,机甲转盘mecha_wheel_reward发的就是驯养经验1142)。实测结果见 [[project_x3_hero_handbook]] 缺口段。

## 查「某活动玩家消耗了什么资产」（2026-07-23 冠军之路补偿案，通用）
活动内消耗（付费选项/买次数/开抽等）在 `ods_user_asset` 里带**活动专属 reason_id**，`change_type='2'`=消耗。**按 reason_id 一过滤就把该活动消耗从所有货币消耗里精确摘出**（不用愁金币/钻石消耗太泛无法归因）。
- reason_id 命名规律 = 服务端 `SysOpReason` 枚举小写：冠军之路(type55)=**`item_op_activity_hero_champion_road_item_cost`**（服务端 `ActivityMeta.HeroChampionRoad.cs` ReduceItem 打的 reason，reason_sub_id=`{contentId}_{option}`）。**不知道确切串就探**：`SELECT reason_id,count(*) FROM ods_user_asset WHERE change_type='2' AND server_id IN(..) AND lower(reason_id) LIKE '%<活动关键词>%' GROUP BY 1`。
- 消耗明细：`SELECT server_id,asset_id,count(distinct user_id) u,sum(TRY_CAST(change_count AS bigint)) total FROM ods_user_asset WHERE reason_id='<串>' AND change_type='2' AND server_id IN(..) AND partition_date>='..' GROUP BY 1,2`。asset_id 带 `Item_` 前缀；量列 `change_count` 需 `TRY_CAST`。
- 冠军之路消耗道具速查：`Item_1001`金币 / `Item_1008`**冒险阅历(=英雄经验,提升英雄等级,已核实dim_asset+Item表)** / `Item_1002`钻石 / `Item_55101`金属 / `Item_7001`/`Item_57003`(零星)。**补偿口径=按 user_id 逐人退实际消耗**(别用人均一刀切,鲸鱼会亏)。

## 🔴 查「玩家当前余额」用快照表,别用 ods_user_asset 的 balance 字段(2026-07-24 冠军之路回收案踩坑)
`ods_user_asset` 有 `balance` 列(变动后余额),但**稀疏**——不是每条事件都写 balance,取 `row_number() ORDER BY created_at DESC =1`(最新一条)常落到 balance 为空的事件→大量假"无记录/余额不足"(实测宽窗口反而更多空,坏数据)。**当前余额权威源=`dl_active_user_asset_balance_d` 每日余额快照**(取 `partition_date=max`),asset_id 带 `Item_` 前缀,**无 server_id 但 user_id 全局唯一可直接按 user_id 查**。实测冠军之路回收:用流水balance误判468/554不足,用快照表实际仅123不足(三大货币90-99%够)。判"扣道具用GM还是DebtRecycle"必用快照表算够扣/不足。

## 其他表
- `dl_active_user_asset_balance_d`：活跃用户资产**余额快照**（无 server_id，user_id 全局唯一可直接查）。**查当前余额的正源(见上)**。注意：皮肤"用后解锁"余额可能为0，拥有看 ods_user_asset 的 change_type='1' 流水更准。

## 工具选择
- **按道具ID查拥有/付费明细 → 用 ai-to-sql（Trino 明细查询）**，不要用 `datain-skill`（那是聚合指标 DNU/留存/付费，查不了单道具拥有）。

实战来源：2026-06 深海节查海风旅者(Item_5303401,41人/超R5)、赛米拉(Item_53017,17人)、月心珍珠(Skin_1011/Item_81101,30人/人均终身$22k)。

## 抽奖/开箱大奖皮肤「获取价格」查法（2026-07-10 夏日皮肤案）
- 链路：ActvOnline 开箱行(ActvType15)→ContentID→`ActvCrafting__ActvCrafting.tsv`(消耗券/奖池组/里程碑组)→**大奖皮肤不在奖池也不在花瓣兑换,走 Mail 发放**(夏日=邮件模板1000018)→数仓 `asset_id='Item_53xxxxx' AND reason_id='Mail'` 圈获得者→JOIN 订单表算这批人在开箱族包上的花费。
- 夏日恋语实测(5/29-6/8·88服)：皮肤=永恒誓约·赛米拉(Item_5301702)15人获得,**获取价中位$370/均值$366($210-550),零白嫖**;开箱族总流水$11,775÷15件=$785/件;15人窗口总付费人均$1,070。**皮肤价$370≈货架天花板$495的3/4**(渗透15/245买家=6%)。⚠️结论修正(07-10用户纠正):夏日开箱**本身带排行、鲸鱼冲榜意愿没问题**(顶部是把$495货架买光的)——板子不在"没循环"而在**排行投放物不值得继续掏+货架封顶限制冲榜弹药**;定向方向=**皮肤分层投放**:普通皮肤走量+高级皮肤(互动场景+属性技能+华丽妆造)当排行头奖,冲榜消耗无上限=绕开货架天花板给top1%开深度;先例=海风旅者带专属技能"商会互惠条约",配置链路见[[reference_x3_cosmetic_attribute_chains]]。

## UI 曝光/触达 + 转化率代理口径（2026-06-29 异国美酒储蓄罐双档回归实测）
**X3 有两套 UI 点击埋点表**：`v1090.ods_user_click`（基础）+ `v1090.ods_pb_user_click`（更全，列 control_id/from_page_id/to_page_id/json_attrs/business_name）。但**覆盖不全**——只埋了主界面/活动队列(UIActivityNewQueue)/卡包(UICardPackResult)/推币机(UICoinpusher*)/联盟(UIAlliance*)等少数界面；`to_page_id` 整列为空（页面维度没上报）。~~储蓄罐/获取途径面板无埋点~~ **⚠️已过时(2026-07-17 更新)：储蓄罐 HUD 改造(MR!668)自带三埋点，07-09 起有数**——点击 `piggybank_hud_click`(ods_pb_user_click)、曝光 `piggybank_hud_show` + 登录弹窗 `piggybank_obtain_popup`（表=`v1090.ods_pb_client_application_log`，**界面show类事件走这张表**，列 event_name/json_attrs/sid，created_at 北京时间；别搜 ods_pb_application_log 那名字不存在）。储蓄罐触达从此用真埋点，不再用下面的货币消耗者代理（代理法保留给其他无埋点界面）。查某界面曝光前先 `SELECT control_id,count(distinct user_id) FROM ods_pb_user_click WHERE partition_date=... AND control_id LIKE 'UIxxx%' GROUP BY 1` 确认有没有埋点。
- **没曝光埋点时的触达/转化代理**：用「持有/消耗某货币的玩家」做曝光上界（这群人才会进该货币的获取途径面板看到卡）。异国美酒储蓄罐案：分母用**当日消耗异国美酒玩家**(`ods_user_asset asset_id='Item_7002' AND change_type='2'` distinct)，分子=当日储蓄罐买家(订单 iap_id IN 档位 distinct)，转化率≈2.7–2.9%。注明「分母是曝光上界、真实曝光更少→真实转化率更高」。
- **付费转化曲线读法**：转化率(买家/货币使用者)几乎不动 + ARPPU 大涨 = 改造靠「深度」(老买家买更深)不靠「广度」(拉新买家)。回归付费深度款时这是关键判据。

## 礼包蚕食归因法（2026-06-29 异国美酒储蓄罐回归实测，做"新礼包有没有抢其他礼包生意"必用）
判断一个新礼包/新档对其他礼包的蚕食，**只能跟"卖同一纯货币"的礼包比，且要按实际发放内容拆分**，否则会把无关礼包的波动赖到新礼包头上（实测教训：差点把"凌霜武道挑战""英雄豪礼"的下滑算成储蓄罐蚕食，其实它们绑特定英雄/掺钻石）。三步：
1. **找全投放该货币的礼包**：`SELECT reason_sub_id, count(*) FROM ods_user_asset WHERE asset_id='Item_<货币>' AND change_type='1' AND reason_id='buy_gift' AND <日期段> GROUP BY reason_sub_id`（reason_sub_id=礼包/Pack id；buy_gift 才带 sub_id，见上文）。
2. **拆每个礼包实际发放内容**：`SELECT reason_sub_id, asset_id, count(*) FROM ods_user_asset WHERE reason_id='buy_gift' AND reason_sub_id IN (...) AND change_type='1' GROUP BY 1,2`，再 `dim_asset` 译名。**只发该纯货币的=真替代品；掺钻石(Item_1002)/VIP点数(Item_2022)/英雄信物(Item_510xx,如信物-凌霜/夜玫瑰/维奥莱特)的=不可比，剔除**（绑英雄的按英雄上新/退场周期走，与新礼包无关）。
3. **只对"真替代品集合"算前后流水差**=该新礼包的蚕食额；新礼包增量 − 蚕食 = 对该货币直接销售的净增。实测：储蓄罐+$435/天，纯异国美酒礼包(11600系，只发Item_7002)−$125/天 → 净增~+$310/天；其余英雄礼包波动不算。
- ⚠️ 别用"全品类大盘前后差"下结论：大盘可能恰好被无关礼包的生命周期波动掩盖（实测大盘看着-0.6%持平，但拆开后净增是正的）。
- 关键道具id：Item_1002=钻石、Item_2022=100VIP点数、Item_7002=异国美酒、Item_510xx=英雄信物(碎片)。

## 查「某活动有没有玩家在玩 / 开在哪些服」（2026-07-30 用于确认 BINGO 漏出）
v1090 里活动相关只有 5 张表：`dim_activity` / `ods_user_activity` / `ods_user_activity_result` / `test_*`。
- **参与面**：`ods_user_activity` —— 一人一行，能出 `COUNT(DISTINCT user_id)` + `COUNT(DISTINCT server_id)` + `MIN/MAX(partition_date)`。**用它判活动是否已实际对玩家开放、开在几个服、从哪天起**。
- **结算/领奖面**：`ods_user_activity_result` —— 有领奖/结算记录才有行。**判"有没有人已经拿到奖"**（决定能不能回收窗口）。
- `activity_id` 是字符串，比较时 `CAST(activity_id AS VARCHAR) IN ('101830',...)`；必须带 `partition_date >=` 剪分区。
- ⚠️ `information_schema` 查表名要写 `iceberg.information_schema.tables WHERE table_schema='v1090'`——写成 `iceberg.v1090.information_schema.tables` 会报 `Too many dots in table name`。
- **典型用途**：配置疑似提前漏出时，这两张表是**最快的事实判据**（比查 iGame/Mongo 快），能同时回答"漏没漏 / 影响多少人 / 有没有人已领奖 / 开在几个服"。

## ★用数仓判「配置改动是否已在生产生效」（2026-07-30 验 BINGO 止损时定型）
`ods_user_activity` 有 **`created_at`（timestamp 精确到秒）**，不是只有 partition_date ⇒ 能做分钟级判读。
**判据不是"总记录还在不在"，而是"改动生效时刻之后还有没有【首次参与】的新玩家"**——老玩家在线操作会持续产生日志，看总量会误判。

```sql
WITH before AS (  -- 生效时刻之前已参与过的
  SELECT DISTINCT user_id FROM iceberg.v1090.ods_user_activity
  WHERE partition_date='<当天>' AND CAST(activity_id AS VARCHAR)='<活动ID>'
    AND created_at < timestamp '<生效时刻>'),
after_ AS (
  SELECT user_id, MIN(created_at) AS first_seen FROM iceberg.v1090.ods_user_activity
  WHERE partition_date='<当天>' AND CAST(activity_id AS VARCHAR)='<活动ID>'
    AND created_at >= timestamp '<生效时刻>' GROUP BY user_id)
SELECT COUNT(*) AS after_users,
       COUNT(*) FILTER (WHERE b.user_id IS NULL) AS brand_new,  -- ← 关键
       MAX(a.first_seen) AS latest_entry
FROM after_ a LEFT JOIN before b ON a.user_id=b.user_id
```
- `brand_new = 0` ⇒ 已不再创建新实例 ⇒ **配置已生效**；`> 0` 且持续 ⇒ 服务器仍在用旧配置（导表或热更没到位）。
- ⚠️**先确认数仓最新数据时间**（`MAX(created_at)`）：若它早于你的生效时刻，说明只是数据还没到，不能判失败。本案第一次查时最新数据只到 20:59:55、而 MR 20:58 才合，那 2 分钟的"仍有新玩家"是数据边界不是失败。
- `activity_start_time/end_time` 字段是**实例创建时固化的窗口**，配置改了它也不变 ⇒ **不能用它判配置是否生效**。
- **⚠️数仓不能用于紧急验证**：`ods_user_activity` 的入库**延迟可达 1 小时以上**（2026-07-30 实测：22:10 查询时，全表 665 万条的 `MAX(created_at)` 仍停在 20:59:59，21 点后一条都没入库）。⇒ **改配置后想立刻验证"生效没"，别等数仓**——用两个更硬的证据：①让人拿个号实际登录看（最快最准）②读代码判机制。数仓适合**事后**复盘影响面（多少人/多少服/多少人领奖），不适合实时验证。

## 🔴 判「玩家有没有领到某活动的每日奖励」的口径坑（2026-08-27 手册丢单案实测，踩了三轮）
- ☠ **`activity_reward` 是「多天一次性批领」**：养成手册一次进账常见 `Item_165905 x400 / x1200 / x1400`（=4/12/14 天合并），**按「单日金额」判 ×1/×2 或判有没有领，全是错的**——第一轮按 200/100 精确匹配扫出 90 个假阳性。
- ☠ 反过来放宽成 `mod(amt, 单日量)=0` 又会被别的活动的同道具进账污染（`Item_52003/7001/19003` 噪音极大），扫出 2 个假阴性。
- ✅ **正确指纹 = 拿「豪华档 Day1 的独占数量」当锚**：手册 Day1 = 万能传奇信物 ×10（基础）/ **×20（豪华）**，`reason_id='activity_reward' AND asset_id='Item_52003' AND 当日合计 % 20 = 0 AND >=20` → 干净区分「买了豪华且领过」。1274 单豪华订单扫下来只剩 7 个候选，逐个看明细后确认 4 全丢 + 1 只拿基础量。
- ✅ **同时要用「玩家自己的活动实例窗口」对齐**：`v1090.ods_user_activity` 里 `activity_id='102702'` 的行就是 `PlayerActivityStart` 打点，带 `activity_start_time/activity_end_time`——个人 TimeCycle 活动每人边界不同（`Attribution=1` 的活动边界恒在 **00:00 UTC = 08:00 北京**），必须按玩家自己的窗口圈领奖记录，不能按自然月/固定区间。
- ⚠️ `ods_user_asset` 的量列叫 **`change_count`**（不是 change_num）；`ods_user_order.pay_status` 是 **integer**（`pay_status=1`，加引号报 `Cannot apply operator: integer = varchar`）。
- ⚠️ `query_trino.py` **默认只返 100 行**，扫名单类查询必须显式 `--limit 5000`，否则静默截断（两次都正好返 100 行才发现）。


## 门头三件套 / 家具类的 asset_id 链路（2026-09-04 实查）

**表 ID ≠ asset_id**，这一族最容易查空：

| 外显 | 配置表 ID（`FurnitureSkin__FurnitureSkin.tsv`） | 数仓 asset_id |
|---|---|---|
| 圣诞庆典·横梁 | `1001011` | **`Item_152024`** |
| 圣诞庆典·地板 | `2001016` | **`Item_152025`** |
| 圣诞庆典·墙纸 | `3001012` | **`Item_152026`** |

- **门头三件套全集＝`Item_152001` ~ `Item_152032`**（38 条里剔掉 `Item_15201`~`15206`＝小克拉肯/阳光/翡翠/星辰/烈焰/银河，那是别的东西）。
  节日款按主题成组：樱花 152007-09 / 自由意志 152011-13 / 灵潮之殿族 152014-16 / 海滨假日 152017-19 /
  团圆之夜 152021-23 / **圣诞庆典 152024-26** / 新春典藏 152027-29 / 2周年典藏 152030-32。
- ☠ **`FurnitureSkin_100X` 前缀不是门头**，那是**家具皮肤**（青铜/白银/黄金＋建筑名，对应 `FurnitureDecorateSkin` 表）。
  拿它去查门头会返回完全不相干的东西。
- 反查姿势：`SELECT asset_id,asset_name FROM v1090.dim_asset WHERE asset_id LIKE 'Item_152%'`，
  名字形如「圣诞庆典（横梁）」，一看就能对上主题＋部位。

### ⚡ 查拥有人数的性能配方（这张表巨大，前台 120s 扛不住）

实测三次超时后才跑通，配方是：

1. **用精确 `asset_id IN (...)`，别用 `LIKE`** —— `LIKE 'Item_152%'` 走全表扫，直接 120s 超时。
2. **必带 `partition_date` 窄窗口**，按「该外显实际发放的档期」截（圣诞款就截 `BETWEEN '2025-12-01' AND '2026-01-31'`）。
3. **别加 `TRY_CAST(server_id AS INTEGER) BETWEEN ...` 服段条件** —— 它挡不住扫描量还拖慢查询；
   要服段就事后拆，或接受全服口径（那就把分母也换成全服 MAU，**别分子全服、分母成熟服**）。
4. 仍可能超 120s ⇒ **直接 `run_in_background` 跑**，输出重定向到文件再读。

### ⚠️ 中文输出是双重编码

`query_trino.py` 吐的 JSON 里中文是「UTF-8 字节被当 GBK 解读」的结果（显示成 `鍦ｈ癁`）。
转回来：`s.encode('gbk','replace').decode('utf-8','replace')`。
封装好的查询器＝`KB\方法论\tools\trino_q.py`（查询＋中文修复＋表格化，见工具目录表）。

### 实测数据锚点（2026-09-04）

**★门头三件套三期横比（全服，按各期档期窗口，change_type='1'）**：

| 期 | 窗口 | 横梁 | 地板 | 墙纸 | 备注 |
|---|---|---|---|---|---|
| 团圆之夜（25 中秋） | 2025-09~10 | **5** | **20** | **10** | 三件人数不同 ⇒ 不是成套发 |
| **圣诞庆典（25 圣诞）** | 2025-12~26-01 | **50** | **50** | **50** | 三件一致 ⇒ 同一批 50 人拿全套；**三期里最高** |
| 新春典藏（26 春节） | 2026-01~03 | **22** | **22** | **22** | 成套 |

对比成熟服（1000-1880）近 30 天 MAU＝**10,692** ⇒ 拥有率 **0.05%~0.5%**
（⚠️分子全服、分母成熟服，口径未完全对齐，是上界；真实更低）。
- ⇒ 业务含义：门头这个位**不是"大家都有了"，而是投放到不了人手里**（与头像框「96 款、深海款零成交」同类症状）。
  开新门头美术单前先查这个数，见 [[reference_x3_festival_art_type_checklist]] 第 0 步。

## 🔑 数仓能直接查「活动实例的雪花 activityId」——省掉整轮 print GM（2026-09-11 实证）

`v1090.ods_user_activity` **自带 `activity_id`（雪花实例 id）**，不用为了拿它去 prod 提 print GM 排审批。

    SELECT json_extract_scalar(attribute1,'$.activityCfgID') AS cfg,
           server_id, activity_id, activity_start_time AS st, activity_end_time AS et
    FROM v1090.ods_user_activity
    WHERE partition_date>='<够早>'
      AND json_extract_scalar(attribute1,'$.activityCfgID') IN ('100604','103904')
    GROUP BY 1,2,3,4,5

字段：`activity_id` 雪花 · `attribute1={"activityCfgID":N}` · `server_id` · `activity_start_time/end_time`
· `activity_step/total_step` · `target_id`(=user_id) · `activity_type`(=ActvType)

**实战收益**：96 服 × 2 cfg 的「查实例雪花 id」原计划 192 条 prod GM（每条都要人审），改数仓一条 SQL 出完，
只剩 remove 那 192 条还得走 GM。

### ☠ 限制：这是**参与面**表，没玩家参与的服查不到实例
玩家有参与才有行。要判「是不是所有服都覆盖到了」，拿查出的服号集合跟在运营服列表比一遍，缺的服才单独 print。

### ☠☠ `query_trino.py` 默认 `--limit 100`，**会静默截断**把你带沟里
我拉 384 行明细没加 `--limit`，拿回 100 行，据此得出「只有 25 服 / cfg=103904 零实例」——**全是截断假象**
（ORDER BY 让 103904 整个排在 100 行之外）。差点据此下「103904 不用处理」的错结论。
- 判据：**返回行数正好等于 limit 就当它被截断了**，别信。
- 解法：`--limit 3000`（纯客户端截断 `rows[:limit]`，加大无副作用）；
  或按 cfg/服段分批拉。明细类查询一律显式给 limit。

### ☠ 时区：数仓是北京时间，iGame 界面是 UTC，差 8 小时会**跨日**
同一个实例：数仓 `activity_end_time = 2026-09-21 07:59:59`（北京）= iGame 显示 `09/20/2026`（UTC）。
对账时两边日期差一天是正常的，别当成两个不同实例。

---

## 「误开活动有没有重复发奖」查证口径（2026-09-18 跨服酒馆争霸 AO100702 实证）

排查「TC 误占导致活动多开一份，玩家是不是拿了两次奖」时，四道坎按顺序过：

1. **先验结算邮件模板是不是唯一指纹**。`RankCfg` 里 `MailID` 列大量共用：`1000018` 被 **70+ 个 RankID** 用（积分榜/世界排名/海域排名/战功/世界入侵/陨星之争…），拿它圈"某活动发奖"= 虚高到没法用；`1000046` 只被 RankID 147 用 ⇒ 才是酒馆总榜的干净指纹。**开工第一步 = `grep` RankCfg 的 MailID 列数一下这个模板被几个榜引用**，只有唯一才能当口径。
2. **asset 表的 `activity_id` 在 `reason_id='Mail'` 行上全空**（和活动奖励类同病），发奖归属**不能**靠这列。归属只能靠「唯一邮件模板 + 日期 + 与各实例参与名单交叉」。
3. **数仓记的是"领取"不是"发送"**。`ods_user_asset` 的 Mail 行 = 玩家点了领取才落，⇒ 结算当天的人数只是已领的一部分，**重复领取人数会随时间继续涨**。判"影响面封顶"要用 `ods_user_activity` 的两实例参与人交集，不是已领人数。
4. **重复的判据是"同一比赛窗口结算两次"，不是"两天都领了奖"**。同服连着两轮活动本来就会在相邻日各发一次（本例 09-10 是上一轮 09-07→09-10 的正常结算，58/66 命中该实例）⇒ 必须把每个 `activity_id` 的 `activity_start_time/end_time` 拉出来比，**窗口相同才是重复**。

本例结论范式：两实例窗口都是 09-11 08:00 起（正常工单 09-17 结算 / 误开实例 09-18 结算），误开实例 176 人**全部**落在正常实例的 338 人里（交集 176/176）⇒ 服层面确认同一段成绩结算两遍；玩家层面按 `1000046` 两天交集只 1 人（1000 钻 + 1 道具），量级远低于追回成本。

⚠️SQL 坑：`ods_user_activity` 的 `activity_start_time/activity_end_time` 是 **timestamp(6)**，比较必须用 `timestamp '2026-09-11 08:00:00'` 字面量（`partition_date` 才是 varchar）；同一 `activity_id` 会同时存在 `activity_type='0'/'4'` 两种行（0=参与主体、4=子面），统计人数固定 `activity_type='0'` 否则重复计。

## 2026-09-23 · 外显（皮肤/主城/航迹/互动信物）获取查法
- X3 的英雄皮、岛屿皮、航迹、互动信物在数仓里都是 `Item_<道具ID>`（不是 `Skin_` 前缀；非 Item 前缀只有 ShipSkin / FurnitureDecorateSkinID / Card / HeroEquip 等）。道具 ID 从 `Item__Item.tsv` 按名字或备注里的「周年/岛屿皮肤/航迹」搜。
- 获取渠道看 reason_id：`buy_gift`（sub=Pack号）/ `activity_exchange`（`<AO>_<兑换位>`）/ `shopitem_buy_item` / `activity_reward`（本服榜等）/ `Mail` 1000018（跨服榜结算）/ `activity_crafting_reward`（开箱直出）/ `actv_marble_task_reward` / `use_item`（宝箱开出）。
- ☠ 至尊组件里「获得后自动消耗」的那几件（头衔凭证、耳语/亲昵信物 5304313-15 / 5301413-15）在数仓里**没有获得记录**，查出 0 不等于没发，集齐率要另找口径。
- 脚本=`KB\产出-数据分析\X3_周年庆_付费结构_20260923\q5_skin.py`（改 IDS 字典即可复用）。
- ☠ 行军皮（船只皮肤）的配置在 `Ship__ShipSkin.tsv`（例：23=黑帆掠夺者），发的道具是 `Item_1516x`（UseEffect 9，参数=`皮肤ID|秒数`，-1=永久），解锁记录是 `ShipSkin_<id>`（reason `item_op_use_item_gain_ship_skin`）。**按名字搜「行军」搜不到**，要到 ShipSkin 表里找；限时版 UseType=2 会先进背包、之后才用掉。周年初版就因为这个把行军皮漏成了「0 人」。
- ☠ `activity_reward` 这个 reason **同时包含本服榜奖和累计阶段奖**，不能按 reason 区分。判断方法：看该玩家的累计次数有没有过阶段门槛（例：周年传说皮 5304302 的 48 人全部开箱 ≥5000 次 ⇒ 是累计奖，不是榜奖）。同时要查 `ActvCraftingOtherReward`（累计奖）和 `RankRewardSlotCfg`（榜奖）两处配置。
- ✅ 通用做法（2026-09-23 被用户连纠两次：黑帆行军皮、传说皮渠道）：给外显「定渠道」之前，**先 `git -C C:\x3-project grep -n -w <道具ID> origin/<分支> -- 'gdconfig/tsv/*.tsv'` 把所有出现的地方列全**（Reward→反查奖励组是被榜 / 累计 / 礼包 / 商店哪一处引用），再用数仓数据去对，不要看 reason 名字猜。
- 宝箱类道具（UseEffect 2 / 奖励组 = UseParameter）的实际掉率：用「开箱消耗行（change_type=2, use_item）」和「同一玩家、同一天、±2 秒内的 use_item 获得行」配对，分母取开箱次数。周年庆典弹弹乐宝箱 1231 配对率 97%，各档实际掉率和配置一致。脚本 `KB\产出-数据分析\X3_周年庆_付费结构_20260923\q13_box.py`。
- ☠ 圈「皮肤礼包」别用 `Pack.PackType=1`（通用礼包类型，混着城建包、英雄信物包、装备包）。要按礼包内容判：Content→Reward 里有 `Item.Type=21 且 UseEffect=22` 的道具（英雄皮肤）才算。脚本 `KB\产出-数据分析\X3_周年庆_付费结构_20260923\q17_skinpacks.py`。

## ★查「某活动多少人领了奖」= `ods_user_activity_result`（2026-09-28 寻宝累充实证）
- `ods_user_asset` 的 `activity_id`/`reason_sub_id` 是空的，按活动筛不了。改用 **`v1090.ods_user_activity_result`**：`json_extract_scalar(attribute1,'$.activityCfgID')='<AO号>'`，`activity_step`=领第几档，`reward`=JSON 串 `{"1_1228":30}`（`cast(json_parse(reward) as map(varchar,bigint))` 再 UNNEST 就能求和）。
- 区分同一 AO 的不同 iGame 单：用 `cast(activity_start_time as varchar) LIKE 'YYYY-MM-DD HH:MM%'`（它是 timestamp，直接 LIKE 会报错）。
- 活动参与/进度看 `ods_user_activity`（同样是 attribute1.activityCfgID）；付费看 `ods_user_order`，`iap_id`=Pack ID，`pay_status=1`，按 `created_at >= timestamp '...'` 截窗口。
- 案例：寻宝累充 100602（iGame 14848，94 服，09-21 08:00 开、约 15:20 下线）→ **80 人领奖、115 次、46 服**，共发 1228×1215。

- ☠(2026-10-08) `ods_user_activity_result` 最早只有 2026-07-16 的数据（`ods_user_activity` 最早 06-25）⇒「某人没领过某活动」只对这个日期以后有效。判断「某奖励的规则改没改过」**看玩家实际获得的数据**（获得时距账号首条记录多少天 + 获得时的累计付费，按月分桶），别翻配置 git 历史（tsv 历史只到 2026-05，又慢；用户明确要求这么做）。范本=`KB\产出-数据分析\X3_尼罗王后皮肤_无英雄买家_20261008\q4_*.py`。

## 挖孔（DigKeys 108501）逐关行为日志（10-08 发现）
- `ods_user_activity` activity_type='19'：每挖一格一条，attribute1 = `{"levelId":8,"row":0,"col":0,"consumeItem":8501001,"consumeNum":1,"stageComplete":false,"rewardID":0,"totalDigCount":57,"activityCfgID":108501}`；levelId 负数 = 奖励关，9999 = 循环关。
- 每人最远关 = max(正 levelId)，精确到单关；别再用「通关奖励指纹」反推（只能分出 55 关，会把相邻几关合并成假卡点）。脚本范式 `KB\产出-数据分析\X3_周年庆_挖孔分R_20261008\细看\q_level_exact.py`。

- ☠☠(2026-10-08 实摔) **查「谁有某英雄」必须把信物合成算进去**：合成（`HeroMeta.HeroFusion`，扣 Hero 表 PiecesNum 个 PiecesID 信物）直接给英雄，**不会**产生 `Item_500xx` 获得记录。口径 = `Item_500xx%` change_type=1 **∪** `Item_510xx` change_type=2 AND reason_id='hero_fusion'。只看 Item_500xx 时，尼罗王后皮买家「没英雄」算成 337，实际 245（96 人是合成的）；还据此错误断言「VIP 礼包给信物、换不到英雄」。

## reason 笼统时反查来源：共发道具签名法（10-08）
- `activity_reward` 的 reason_sub_id 为空、attribute1 也不带活动 ID。☠**大富翁阶段奖（ActvVoyageOtherReward）记在 activity_reward，不是 activity_voyage_reward**。
- 反查法：同用户同 created_at、同 reason 一起到账的道具拼成签名 → 按节前/各期汇总（节前为 0 = 节日新增）→ 签名去 Reward 表匹配奖励组 → git grep 引用表。脚本 `KB\产出-数据分析\X3_周年庆_整体回归_20261008\英雄ROI摊平\q_item_source_fingerprint.py`。
- 榜结算邮件模板 1000018/1000026 大头是常驻周榜（节前每周日约 1.4 万个 52003）；判节日榜奖要减去周日基线。
- ☠ 别凭 reason 名字归渠道：曾把 activity_reward 37.5 万当「累充/阶段奖」，实际周年累充/每日充值任务都不送 52003。
- **通行证拆分（10-09）**：所有 BP 的奖励都记 `activity_battle_pass_score_reward`、无子 ID；用共发道具认归属（福箱 BP 带庆典钥匙 1226、巡游 BP 带罗盘 1057、挖孔 BP 带能量铲 8501001），再 join 该 BP 购买者拆「免费轨（非买家）/买家」。脚本 `…\英雄ROI摊平\q_bp_52003_split.py`。
- ☠ 判「BP 投放的养成道具每 $ 多少」要拆免费轨：周年节日 BP 的 52003 四分之三发给非买家，直接除以 BP 流水会高估 4~6 倍。

## 📦 玩家 DLC（热更资源）拉取率查法（2026-10-16 万圣实测）
- ☠ `ods_user_login.app_version` / `ods_pb_client_network_info.bundle_version` 都是**安装包版本**（如 0.10.4615 / 3849），**不是 DLC 号**，查不到 4627 这种热更号。
- DLC 号在 `v1090.ods_pb_client_application_log` 的 `event_name='GameBoot_UpdateResManifestAfter'`，`json_extract_scalar(json_attrs,'$.res_version')`；设备用 `$.deviceId`（启动阶段还没 user_id）。平台按 app_version 前缀分：0.10.4xxx=安卓、0.10.3xxx=iOS。res_version 等于安装包号 = 没用上 DLC。
- 口径：按设备取最后一次启动的 res_version（max_by(rv, created_at)），≥目标号即算拉到；分时看「当小时启动设备里新 DLC 占比」。
- ☠ 实测 DLC **要第二次启动才生效**：只启动过 1 次的设备几乎全停在旧资源（安卓 6915 台里只有 209 台是新号）。和模拟器上「重启才出来」的现象一致。
- 万圣快照：开场后到 10-17 09:00，按最后一次启动算，安卓 38%（5005/13071）、iOS 47%（2513/5319）的设备用上新 DLC；当小时启动设备的新 DLC 占比从 15:00 的 16% 涨到 08:00 的 70%。10-16 21:33 起又推了 4630 / iOS 3893。
- 工具化：`KB\方法论\tools\x3_dlc_adoption.py --since "<北京时间>" --android <号> --ios <号>`（出设备拉取率 + 每小时占比）。
- 按付费分层看 DLC：启动事件的 deviceId 关联 `ClientBoot_OnLoginAck`（同表，有 user_id，取每人最后一次登录的设备），再关联 `dl_user_rlevel_all_info`（只收录付费玩家，chaoR/daR/zhongR/xiaoR，关联不上的就是非R）。☠ 该表的 sid 不是 iGame 服号，要限定服段请关联订单表的 server_id。10-17 09:00 快照：超R 74%、大R 82%、中R 73%、小R 63%、非R 34%；近 30 天在万圣 102 服付过费的 2700 人里 70% 已拉到。

## 🎬 开箱/皮肤视频触达（2026-10-19 万圣实测）
- `ods_pb_client_application_log` event_name=`Video_PlaySuccess`，`json_extract_scalar(json_attrs,'$.urlPath')` 是视频路径，attrs 里还带 res_version（可直接对 DLC）。失败事件：Video_PlaybackFailed / OpenTimeout / ExtractFailed 等。
- 万圣：福箱展示 `nightrose_skin03_entrance`（至尊）/ `skin02_entrance`（传说），挚礼 `skin04_entrance`（私密），宣传 CG `HeroSkinCG/nightrose_skin03_promo`。周年 W1：凌霜池 `frost_skin02_entrance`。
- ☠ 用 regexp_like 筛路径，别用 LIKE '%_42_%'（下划线是通配符，会把一堆无关视频带进来）。
- ☠ 「看过开箱视频」和「用上新 DLC」几乎是同一拨人（超R/大R 有新 DLC 却没看的只有 0/4 人），视频可能是自动播放的，不一定等于玩家主动点进开箱界面——下结论前要和程序确认播放时机。
- 工具：`KB/方法论/tools/x3_box_video_reach_daily.py`（两节日按开场后 24h 对齐的每日视频触达×R级）、`x3_halloween_unreached_dlc.py`（未触达的中R以上拆新/旧 DLC）、`x3_halloween_video_funnel.py`（新 DLC→看视频→节日付费）。
- 🚪 **节日 HUD 入口触达**：`v1090.ods_pb_user_click` 的 control_id=`UI_ActvGroup_<ActvGroup号>_hud_cli`（万圣狂欢 149；周年狂欢 148 / 周年巡航 147；大富翁独立入口按各自组号）。10-19 实测万圣入口每日触达和开箱视频触达几乎完全一样（超R D0 都是 82.8%），说明进节日入口默认就在福箱页、视频自动播放 ⇒ 「开箱视频触达」本质就是「节日入口触达」。签到弹窗没有专门的弹出埋点，领奖流水的 reason_sub_id 为空，拆不出来。工具 `KB/方法论/tools/x3_festival_hud_reach_daily.py`。

## 🃏 集卡册 CardBook（大收藏家 1081001）怎么查（2026-10-19）
- 卡=`Card_<1123xxxx>`，卡包=`Item_230000~230006`，回收币=`Item_230007`，册奖头像框=`Item_230008`。上线 2026-06-08。
- **收集度直接查余额快照** `dl_active_user_asset_balance_d` 单分区（`asset_id LIKE 'Card_%'` 只要 ~20s；余额>0=点亮，回收不能清空最后一张）。☠快照只覆盖近期活跃玩家（98.5% 在 MAU 里），终身口径用领奖 reason `card_gallary_book_reward`/`card_gallary_category_reward`（组档用 `Item_1022` 数量区分）。
- 开包=`use_item`(卡包ct2/卡ct1，1包1卡)；回收=`card_gallary_recycle`；赠卡=`card_gallary_donate`；心愿/赠卡事件在 `ods_user_event.event_name IN ('SetWishCard','DonateCard')`，参数在 `event_paramter`。
- `activity_reward` 发的卡包用 `ods_user_activity_result.reward` 里 `1_23000x` 按 activityCfgID 拆，能 100% 对上（远航战备 104801 占 47%）。
- ☠ Datain API（`_datain_api.execute_sql`）**单次最多返回 50,000 行**，静默截断；人级明细按 `mod(user_id,N)` 分片（HAVING 只能放在按 user_id 原样 GROUP BY 的 CTE 上）。`ods_user_asset` 按 7 个卡包 IN 查一周 30~450s，4 个月一次查必超时，按月拆。

## X3 `ods_user_order.pay_channel` 实测分布（2026-10-19，X3NEW-3847 排查）
- `2`=GP 安卓(usd) · `1`=iOS(usd) · `63`=代币TOKEN付礼包 · `80`=RUB 俄区 · `70`/`85`=**web 收银台(aggregate H5)真实币种充值**(本币 eur/gbp/czk/huf…,量很小,platform 字段为空)。
- web 礼包支付链路：客户端 `GiftMeta.WebPay.cs` 按 PackPrice.Dollar 映射 `Pack__WebPrice.tsv` 通用档位 WebKey(`com.gamename.web.19.99`)走 `SDKPayV3Proxy.Provider.AGGREGATE`；开关=ConstCfg `GpWebPayOpen/GpWebPayQuickOpen/RegDaysWebPayReviews(30)/LevelWebPayReviews(10)`，服务端判定 `PayMeta.CalcWebPayOpen`。⇒ 收银台报 "Error on merchant config" 这类=支付平台商户侧(按币种/地区)问题，不是礼包配置，WebKey 不分礼包。

## 皮肤「玩家生命周期第几天拿到」查法（2026-10-20 黑天鹅案）
- 首次获得=`ods_user_asset` change_type='1' 的 min(created_at)；注册=`ods_user_register` min(created_at)；服龄=`dl_server_login_info` min(min_register_time)（开服日0点=北京08:00）。成品=`KB\产出-数据分析\X3_黑天鹅皮肤获取时点_20261020\`（q.py 跑 sql/ + compute.py）。
- 克里斯塔尔转盘：一期=ActvLuckyWheel **1001**(→530592)、二期=**1002**(→530593)、三期=**1011**(→530594，OtherRewardGroup 1002)；券 1067 消耗 `reason_id='lucky_wheel'`，reason_sub_id=转盘ContentID(08-27起才有)；十连9券=10次。转满500次≈$250(223-325)转盘券礼包。皮肤档推断≈08-28才上线(未验证)。

## 🔍 单个玩家「活动消失/界面变旧」先查 DLC 回退（2026-10-22 CS 2553467@2630 实证）
- 工具：`KB\方法论\tools\x3_player_dlc_history.py <user_id>`（按 user_id 反查全部 deviceId，列每次启动 res_version，标「母包/回退」）。iOS 重装/修复后 deviceId 会变，别只盯一个。
- 判因三件套（同表 `ods_pb_client_application_log`）：①`GameBoot_InitResFinished.needClearCache=True` = 这次启动前有人点了「修复」（标记文件由 设置页修复 / 登录页修复 / 启动报错弹窗的 Repair 写入，`GameBoot.Res.cs` MarkClearResCache）→ 清缓存回母包；②`event_name='Exception'` 的 `condition` 含 `rawAssembly` = 本地 DLC 缺热更 DLL（`HotFixMgr.LoadAssembly` 拿到 null），启动弹「修复」；③启动链停在某事件后无 `GameBoot_BootEnd` = 卡住。
- 该 Exception 全服每天 1~3 台、几乎全是 iOS，节前就有 ⇒ 个例不是版本事故。母包 3849 没有万圣内容，回到母包=节日入口消失。
- 玩家侧处理：别再点「修复」（修复=清 DLC），好网络下进游戏等下载完，彻底关掉再开（DLC 第二次启动才生效）；还不行就清出存储空间后删包重装。
- **安卓/iOS「更新后活动图白块」先查 CDN 可达（2026-10-23 AI-43052 实证）**：新安装包会让旧的按需下载缓存失效，图要重新从 DLC CDN 下（万圣节图大多在 `UI/Spirits/ActivityImg_Download`）。判据：同设备 `GameBoot_DetermineCDN.result='all unreachable'`，且 `Streaming_Download_Start` 没有对应的 `Streaming_Download_Complete` ⇒ 网络连不上 CDN 的个例。全服基线是每天 1~4% 设备 all unreachable，按包号比，新包不高于老包就不是包的问题。客服话术：换网络、停留等图下载完、别点修复。汇总记录 `KB\_自动流水\BUG排查\CS-20261023_万圣资源白图与入口消失_汇总.md`。
- **「活动消失」先看是不是批量修复潮（2026-10-23 舆情实证）**：按小时统计 `GameBoot_InitResFinished.needClearCache='True'` 的去重设备数（基线：安卓约 5/h，iOS 1~2/h）。10-23 01:00 黑金之海结束时涨到安卓 50、iOS 10，同一时段 `Exception` 里 `SlideEventTrigger.Start` 空引用从 6 台涨到约 890 台（黑金战场聊天区 ActvAC/ChatArea）⇒ 别的玩法出问题 → 玩家集中点修复 → 退回母包 → 节日入口消失。客服单只看单人会误判成个例；舆情群「x3 舆情群」（cidCHXNyAzmv1My7yOEXZAKaw==）的自动预警要一起看。dws 读不了群里的加密消息。
- 工具化＝`KB\方法论\tools\x3_repair_wave.py`（已实跑）。黑金之海（ActvAC）负责人看 git：服务端 gaoyadong，客户端 wangjuanhan / shaorui（10-23 shortlog）。

## 活动结束道具回收怎么查（2026-10-26 万圣勋章案）
- 回收扣道具：`ods_user_asset` reason=`item_op_activity_close_item_recycle`（change_type 2，change_count 为正，**玩家登录时触发**，不是活动结束一次性）。
- 补偿领取：`Item_1002` reason=`item_op_activity_close_item_recycle_replace`，**按回收道具拆行**（钥匙/勋章各一行，金额=数量×单价），用「金额==该道具数×单价」认定领的是哪份。
- 成品脚本：`KB\产出-数据分析\X3_万圣_勋章回收多发_20261026\build_debt_list.py`（已领/未领/待人工三份名单）。
- DebtRecycle 生效机制（热更/登录入账、水印防重复、已上线版本补人要新版本号）见 `KB\产出-数据分析\X3_万圣_勋章回收多发_20261026\README_目录说明.md`。

## 大富翁（航海之路）圈数：数仓没有日志，按罗盘消耗折算（2026-11-05）
- ods_user_activity 对大富翁只有 `activity_start`（activity_step 恒 0），ods_user_event / activity_result 也没有圈数事件。
- 折算依据 `ActivityMeta.Voyage.cs`：1057 每个随机走 1~6 步（`ACTIVITY_VOYAGE_MAX_STEP=6`，均值 3.5）；1058 自选 1~6 步；过起点 laps+1 并触发成就礼包解锁。棋盘 24 格（ActvVoyageIsland 每组 24 行）。
- 估算圈数 = ⌊(3.5×n1057 + S×n1058)/24⌋，S 取 3.5 或 6，两种结果几乎一样。罗盘消耗 = reason_id `activity_voyage`、change_type '2'；每人窗口取自己那期 activity_start 的 activity_start_time ~ activity_end_time（每期有主批次和新服批次，时间不同）。
- 范本 SQL：`KB\产出-数值设计\X3_11月黑五节日\大富翁成就礼包投放_20261105\q_laps.sql`。结论：周年/万圣成就礼包第 5~6 档「解锁了也只有 2~8% 买」，门槛不是瓶颈。

## UI 自动采集 UITape（ui_win / ui_tape）怎么查（11-13）
- 表是 `v1090.ods_pb_user_event`（TRINO_HF），字段在 `json_attrs`（JSON 字符串）。☠ `ods_user_event` 里查不到这两个事件，别误判成没数据。
- ui_win 每次窗口访问一行：`json_extract_scalar(json_attrs,'$.win')`，另有 from / clk / rej / dead / rage / hitch / hitch_max / quality / gs / part。
- ui_tape 是录像：`$.text` 先按 chr(10) 切行，再按 chr(9) 切字段。D = 点到非按钮节点（窗口、路径、坐标），Q = 连点，R = 被吞，H = 卡顿，W = 窗口出现；坐标 0~1000，原点在左下。格式见 `client/Assets/Scripts/UITape/UITapeRecorder.cs` 34~38 行注释。
- 范例 SQL：`KB\产出-数据分析\X3_黑五福箱_点击卡顿_UITape_20261113\sql\`。单天 ui_tape 约 100 万行，按 `json_attrs LIKE '%窗口名%'` 先过滤，几十秒就能跑完。
- UITape SQL 的坑（11-13）：ui_tape 切出来的行字段数不一，取第 5 列以后要用 `element_at(f,5)`；直接写 `f[5]` 会报 Array subscript 错。按时间关联前后事件，用 `(user_id, $.t0)` 当一次启动的键，ms 在同一次启动内单调递增。

## 玩家报「礼包买不了」先查埋点三件套（2026-11-24 玩家2670375 大富翁成就礼包案）
- `ods_pb_user_click` 按 user_id 拉当天：①`pack_view.seen`(json_attrs 里 packID/giftID/ui/state=buyable|soldout，按钮真渲染了才有) ②`gold_shortage.show/click`(金砖模式余额不足弹窗，带 cost/balance/packID，btn=cash|gobuy|close|none) ③`UIActvVoyage.BtnAchievementPack` 等入口点击。截图看不清是哪个界面时，用 pack_view 的 `ui` 字段定位（如 UIMonopolyAchievementPkg = 大富翁/挖孔共用成就礼包窗）。
- ✅本案根因（11-24 Loki 实证）：**团购接管金砖支付时不认成就礼包子档**。`ActivityMeta.UnionRechargeBargain.Payment.cs` `ExecuteUnionRechargeBargainLocalPurchaseAsync` (和 `GiftMeta.OnBuyGiftReq` 的 actualPackId) 只认 subChainPackID，不认 achievementPackPackID ⇒ packId 取成首档(2801131)，CheckCanBuyGift 用首档价对比子档 realPackPrice ⇒ 价格不符被拒；首档/同价档能买。触发条件=金砖支付+礼包被团购计分期接管+非首档且价位不同。代码作者 zhangli(团购 10-27/11-05)。☠教训：prod Loki 有 `GiftMeta->BuyGiftReq` 但没有随后的 `OnBuyGiftReq:`/`UseRes` = 服务端拒了；先拉 Loki 再猜。金砖不足那几次是 10 点的另一回事。
- 一键工具=`KB\方法论\tools\x3_player_purchase_trace.py`(订单+pack_view+gold_shortage+全服同日成交)。
- 点击表/资产表/订单表都是**整小时批量入库**(截止时间停在 HH:59:59，下一小时约过 1 小时才到)；ETL 约 30~60min 滞后，玩家刚报的那几分钟可能还没进表，结论要写数据截止时间。
