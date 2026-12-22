---
name: AI-to-SQL Skill
description: Datain 数仓 Trino SQL 查询技能，路径在 ADHD_agent 仓库下，支持玩家日志/建筑/资产/付费明细查询
type: reference
originSessionId: f6f8a545-b15c-4f6e-a240-0fc5532e47ae
modified: 2026-09-23T08:38:29.282Z
---
## Skill 路径
`C:\ADHD_agent\.agents\skills\ai-to-sql\`（2026-07-08 实测：已迁到 `.agents\skills`，旧路径 `.claude\skills\ai-to-sql` 与 `~\.claude\skills\ai-to-sql` 均不存在）

## 核心脚本
```
C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\
  get_game_info.py    # 获取游戏列表+表权限（每次会话先执行）
  search_tables.py    # 搜索表名 --keyword "xxx"
  rag_search.py       # 检索指标参考 SQL + wiki 文档
  explore_tables.py   # 探索表结构（字段、类型、分区）
  query_trino.py      # 执行 Trino SQL
```

## 游戏编码
- 1041: P2 (TRINO_AWS)
- 1089: X2 (TRINO_HF)
- **1090: X3 (TRINO_HF)**
- 1076: P2_CN (TRINO_AWS)

## X3 关键表（TRINO_HF，non-full-access 用 v1090 视图格式）
- `v1090.ods_user_daily` — 玩家每日快照
- `v1090.dl_user_rlevel_all_info` — 等级明细
- `v1090.dim_building` — 建筑维度
- `v1090.ods_user_order` — 付费订单
- `v1090.ods_user_asset` — 资产变动
- `v1090.ods_user_activity` — 活动参与

## 视图格式规则（non-full-access）
- 表格式: `v{game_cd}.{layer}_{table}`
- 例如: `ods.user_daily` → `v1090.ods_user_daily`
- v1090 视图已内置 game_cd 过滤，SQL 无需再加 WHERE game_cd=1090
- TRINO_HF 环境: iceberg catalog 为默认，hive 的表需加 `hive.` 前缀

## 鉴权
- 使用环境变量 `DATAIN_API_KEY`（同 datain-skill 共享）
- 不需要 web session，API Key 直接可用

## How to apply
查游戏玩家明细数据（建筑等级、付费订单、活动参与等）时用 ai-to-sql skill，不用 datain-skill 的聚合 API。
datain-skill 适合查 Cohort LTV/ARPU 等聚合指标；ai-to-sql 适合查明细原始数据。

## 🔴🔴 查 X3(1090) 必须显式 `--datasource TRINO_HF`(2026-06-26 纠正,极易踩)
**`query_trino.py` / `search_tables.py` 默认 `DEFAULT_DATASOURCE="TRINO_AWS"`(老游戏 P2/AWS 集群)。X3 在 TRINO_HF，不加 `--datasource TRINO_HF` 就打到错集群**——**静默返 0 行 / `SHOW CATALOGS` 只剩 hive+system / 查任何 X3 玩家都"查不到"**，极易误判成"数仓没数据/停更/玩家不存在"。
- ✅ **加上 `--datasource TRINO_HF` 后,X3 `v1090.ods_*` 数据新鲜到当天**(2026-06-26 实测 `ods_user_activity`/`ods_user_task`/`ods_user_battle` max(partition_date)=当天,13亿+行)。**下方"ODS停更2026-01-08"是上一版打错AWS集群得出的错误结论,作废**。
- 例:`python query_trino.py --datasource TRINO_HF --sql "SELECT max(partition_date) FROM v1090.ods_user_activity"`。
- ⚠️ **TRINO_HF 上 catalog 是 hive**(不是 memory 旧写的"iceberg默认");`v1090.<表>` 直接用不加 catalog 前缀即可。`search_tables` 返回的 `iceberg.v{...}` 前缀只是元数据提示,当前 key 实际连的是 hive。
> 🔴 2026-09-23 口径未统一：另见本文「☠ 两个静默坑（2026-09-10）」第 1 条写「`v1090.<表>` 直接查报 Schema does not exist，必须 `iceberg.v1090.<表>`/`hive.v1090.<表>`」；用前现查：确认带了 `--datasource TRINO_HF`，先裸 `v1090.<表>` 试，报 `Schema v1090 does not exist` 就加 `iceberg.`（或 `hive.`）前缀；详见 skill `x3-data-regression` SKILL.md 第 8 节

## v1090(X3) 查询字段坑(TRINO_HF)
- `user_id` / `server_id` / `partition_date` 全是 **varchar**:过滤加引号(`user_id='1684352'` / `partition_date>='2026-06-25'`),整数比较或 `date'...'` 比 partition_date 都报 `Cannot apply operator`。
- 时间戳列(`created_at` 等)比较用 **`TIMESTAMP '2026-06-26 08:00:00'`** 字面量,别用裸字符串。`created_at` 是**北京时间**。
- 直接 `SELECT * FROM v1090.<表> LIMIT 1` 看列,比 explore_tables/DESCRIBE(要 schema 前缀)省事。
- **dev/本地 `-e local` 服(如 3080)不上报数仓**(v1090 只收生产/CBT 段 server_id 1000–1560);本地服行为日志只在 `C:\x3-project\server\GameServer\bin\Debug\net8.0\logs\game-<sid>.bi.log`。
- 活动类玩家查询见 [[reference_x3_score_activity]]「BP积分诊断链路」(BP日志按升级才写/积分任务不进 ods_user_task/击杀对账走 ods_user_battle)。

## ☠ 两个静默坑（2026-09-10 查 X3 服活跃时踩到）
1. **表名必须带 catalog 前缀**：`v1090.ods_user_daily` 直接查报 `Schema 'v1090' does not exist`；
> 🔴 2026-09-23 口径未统一：另见本文「🔴🔴 查 X3(1090) 必须显式 --datasource TRINO_HF」节写「TRINO_HF 上 catalog 是 hive、`v1090.<表>` 直接用不加前缀」；用前现查：确认带了 `--datasource TRINO_HF`，先裸 `v1090.<表>` 试，报 `Schema v1090 does not exist` 就加 `iceberg.`（或 `hive.`）前缀；详见 skill `x3-data-regression` SKILL.md 第 8 节
   `search_tables.py` 返回的形态才是对的 —— **`iceberg.v1090.<表>`**（或 `hive.v1090.<表>`）。
   `explore_tables.py --table iceberg.v1090.xxx` 也会被它内部拼成 `DESCRIBE v1090.xxx` 而失败，
   ⇒ 看字段直接用 `query_trino.py --sql "SHOW COLUMNS FROM iceberg.v1090.<表>"`。
2. 🔴 **`partition_date` 是字符串，不是 date**：写 `WHERE partition_date = DATE '2026-09-09'` **不报错、直接返回 0 行**，
   极易误判成"那天没数据"。**必须写 `partition_date = '2026-09-10'`**（字符串比较）。
   先用 `SELECT max(partition_date)` 确认最新分区与格式，再写条件。

## ★查「某批服现在还活着吗」＝ `dl_server_login_info`（比配置表和 iGame 接口都准）
```sql
SELECT server_id, sum(login_times) AS logins
FROM iceberg.v1090.dl_server_login_info
WHERE partition_date = '<今天>'
GROUP BY server_id ORDER BY server_id
```
字段：`partition_date / server_id / source / register_udid_count / min_register_time / max_register_time / login_times / game_cd / partition_month`。
- 拿它和待部署的服列表做交并集：「名单里今天没登录的」= 疑似死服，「有登录却不在名单的」= 可能漏服。
- ☠ **但它不能当"合服判活"的硬证据（2026-09-18 推翻上一版结论）**：**合服当天的源服照样有登录记录**
  （1400/1570 当天各有 67/52 人登录，因为合服在上午 10:28 执行，之前的流量已经记进当天分区）
  ⇒ 只看这张表会把当天刚合掉的服判成"活着"。它只能筛出**昨天之前**就合掉的服。
- 对照另两个源都有短板：`gdconfig/tsv/Server__Server.tsv` 的 `MergeTo` **会滞后于实际合服**；
  iGame `serverMgr/serverList/getServerList`(`/ark/flow/servers`) **只返回 86 条导量流程相关服、且 ccu/regUserCnt 全空**，
  X3 周年庆的 96 服里有 30 个老服根本不在里面。
- 2026-09-10 实证：周年庆 96 服 vs 当日登录服，**双向差集都是 0**，一次性证明名单无死服、无漏服。

## ★★ 合服唯一硬判据 = 玩家 user_id 跨两天 join（2026-09-18 立）
配置表 `MergeTo`（滞后）/ iGame `serverMerge/*`（404 或只给在途）/ 当日登录表（合服当天源服仍有记录）
**三个源全都判不出"今天有没有合服"**。唯一能钉死的是**同一个玩家昨天在 A 服、今天在 B 服**：
```sql
SELECT a.server_id AS old_sid, b.server_id AS new_sid, count(DISTINCT a.user_id) AS n
FROM (SELECT DISTINCT user_id, server_id FROM iceberg.v1090.ods_user_login WHERE partition_date='2026-09-17') a
JOIN (SELECT DISTINCT user_id, server_id FROM iceberg.v1090.ods_user_login WHERE partition_date='2026-09-18') b
  ON a.user_id=b.user_id
WHERE a.server_id <> b.server_id
GROUP BY 1,2 ORDER BY n DESC
```
出现 `n` 几十人的 `A→B` 就是 `A` 合进了 `B`（个别玩家换服是零星 1-2 人，量级一眼分得开）。
三条旁证用来交叉确认（缺一条也能定，但四条齐了才敢下结论）：
①迁移玩家在目标服的**首次登录时刻**（本例 `10:28:33`）= 合服执行时刻；
②目标服 DAU 跳变（1620 从 101→167）+ 源服掉（1400 71→67、1570 71→52）；
③源服**最后一条登录时刻**明显早于全服（1400 `09:53` / 1570 `09:41`，而 1620 跑到 `16:59`）
—— 扫全服 `max(login时刻) < 15:00` 只会命中当天被合掉的服 + 跨服 9998。

## ★X3 联盟维度查什么表（2026-09-23 立，联盟总动员盘点用过）
- `search_tables.py` **不吃 `--datasource`**（只有 `--keyword`）；X3 联盟表关键词是 **guild**（union/alliance 一个都搜不到）。
- **`iceberg.v1090.dl_guild_info_sum`**：**成员×天** 一行（user_id / guild_id / server_id / guild_member_count / guild_power / `is_daily`=1 当天登录过、0 与 -1 少量未深究 / join_times / quit_times / help_times / gift_times）⇒ 算「盟内 7 日活跃成员数」直接 `count(DISTINCT user_id) WHERE is_daily=1 GROUP BY guild_id`；当天到 T 日新鲜。
- `iceberg.v1090.ods_guild_daily`（snapshot_type=2）：**盟×天**快照，`snapshot_value` JSON 里有 memberNum / memberMaxNum / totalPower / nowSeaArea / shipLevel。
- `iceberg.v1090.dl_guild_info`：盟事件流水（reason_id 如 `Guild_Trap_Damage_Reward` / `user_daily`）。
- 付费接盟：`ods_user_order`（`pay_status=1`，`pay_price` USD，`total_pay_price`=LTV）按 user_id join 到 `dl_guild_info_sum` 的成员表即可；范式 SQL 在 `KB\产出-数值设计\X3_联盟总动员\11_活跃联盟盘点_付费点设计输入_20260923.md` §五。

## ☠ `query_trino.py` 默认 `--limit 100` 静默截断（2026-09-18 踩，长得像业务异常）
源码 `def execute_sql(sql, limit=100 …)` + `limited = rows[:limit]`：**超出的行直接不返回，不报错、不提示**。
本例：按天做「服列表差集」时每天只拿回 4~13 个服（真实 113~120 个），
读起来完全像**"服务器每天在批量消失/新增"**，差点当成大规模合服。
⇒ **任何 GROUP BY 出多行的查询都必须显式 `--limit`（宁可给 5000）**；
自检法 = 结果行数正好等于 100（或等于你给的 limit）时，一律当截断处理、加大重跑。

## X3 玩家DLC／资源版本回退取证（2026-11-02）

`ods_user_login.attribute4`是登录上报`clientInfo.patchVer`（`BIUserLogin.cs:167-168`），不能用`appversion`不变排除DLC变化。按单玩家逐次登录时间看高→低→恢复，再以生产`LoginReq.cInfo.patchVer/tableDataVer/msgVer`小窗交叉核对；只证明上报版本，不证明所有资源文件完整性。设备标识先比哈希一致性，稳定标识仍不能排除同设备重装／清缓存，不能直接说同一安装自动回滚。反馈提交时间与故障发生起始分开。配对匹配版本常量的历史源码仅为旧资源缺配置的旁证，实际包体／manifest／运行时仍需验证。已走通证据与源码链：`C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\20261102_BUG复查_095056\entrance_case\dlc_followup\DLC追查结论.md`。

## X3 玩家画像能查到什么（2026-11-12 实测，男主角定形案）
- 有：`ods_user_login.country`（登录上报，按 IP 归属）/ `locale_language`；按玩家取窗口内最后一次登录值即可做国家、语言分布。
- **没有年龄、性别、生日字段**（全库 information_schema 搜 gender/sex/age/birth 只命中 language/package 类列）；`ods_pb_user_survey` X3 下 0 行；`ods_questionnaire_data_pf` 视图失效（stored view column count 30≠31）直接报错。要年龄只能去投放后台受众报表或历史问卷。
- 表名前缀实测（TRINO_HF）：`iceberg.v1090.<表>` 能查，`hive.v1090.<表>` 报 Schema 'v1090' does not exist。上面两处「口径未统一」以此为准。
- 范式与复跑脚本：`KB\产出-数据分析\X3_玩家画像_男主角定形_20261112\`（q_run.py 改 W0/W1 即可）。
