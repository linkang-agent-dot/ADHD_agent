---
name: p2-datain-asset-query
description: "P2 数仓查资产/订单/模块流水的正确口径（TRINO_AWS, v1041, asset_id 裸数字, 收入必用 pay_price, TOKEN 单 actual_charge=USD×100）"
metadata:
  node_type: memory
  type: reference
  modified: 2026-08-24
---

P2 Datain（**`--datasource TRINO_AWS`**，game_cd=1041，视图 `v1041`；CN 版是 1076）。补齐 [[reference_x2_datain_asset_query]] / [[reference_x3_datain_asset_query]] 缺的 P2 那块。
脚本：`C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py`（⚠️ 已迁 `.agents\skills`，`.claude\skills\ai-to-sql` 不存在了）。默认 datasource 就是 TRINO_AWS，查 P2 可不加；查 X2/X3 必须显式 `--datasource TRINO_HF`。

## 一、`v1041.ods_user_order`（付费）
- `iap_id` 形如 `'2013101116_normal'` / `'201350104_new_daily_specials'` = **`<iap_template_id>_<后缀>`**。圈某模块的付费件用 `split_part(iap_id,'_',1) IN (...)`，别用 LIKE 前缀（`'20131011%'` 会顺带吃进 2013101110/11 等邻号）。
- 🔴 **收入一律 `sum(pay_price)`（美元标价），`pay_status=1`**。
  - `actual_charge` 是**本地货币原值**：`usd` 单相等；**`TOKEN` 单 = pay_price×100**；`RUB` 单是卢布。实测某两窗 TOKEN 2008 单 pay_price $85.9k 而 actual_charge 8,589,992。用 actual_charge 汇总会虚增几十倍。
  - 币种分布不小：该批 TOKEN 占 57% 流水、usd 39%、RUB 3%——**不是边角料，口径错就整个报告废**。
- `user_id` / `server_id` 是字符串；`total_pay_price` = 该玩家累计付费（可做 R 级分层）。
- `created_at` 是**北京时间**，`partition_date` 用北京日期，不做 UTC 转换（[[reference_p2_datain_asset_query]]）。

## 二、`v1041.ods_user_asset`（资产流水）
- `asset_id` = **裸数字字符串**（如 `'11112175'`），无类型前缀（同 X2，异于 X3 的 `Item_xxx`）。
- `change_type`：`'1'`=获得，`'2'`=消耗/回收（字符串比较，`='2'` 不是 `=2`）。`change_count`=本次变动量（正值）。
- `reason_id`=行为入口（`iap_pack`/`inner_iap_pack`/`item_recycle`/`alliance_chest`/各活动自己的入口名…），`reason_sub_id` 对 iap 类会放 `<iap_template_id>_<后缀>`，**可直接把「道具从哪个礼包来的」串起来**。
- ⚠️ `reason_id` 只能定位代码入口，不能凭名字判语义（见 must-check）；但**它突变往往就是版本/实现切换的分界线**，可当版本标签用。

## 三、🔴 活动类查询：别走 `ods_user_activity`
- `v1041.ods_user_activity.activity_type` 存的是活动号，但**很多活动配置 ID 根本不落这张表**（实测机甲 gacha 的 21127807 查不到，`activity_id` 是实例哈希）。
- **P2 模块回归的标准两表口径**：
  1. **参与/深度** ← `ods_user_asset`：该活动代币的 `change_type='2'` + 对应 `reason_id`；`change_count` 分组 = 各档成本与人数漏斗。
  2. **流水/买家** ← `ods_user_order`：该活动的 iap_template 家族 + `sum(pay_price)`。
- 分母（付费率/占比）：同一 `WITH` 里对**模块实际部署的那批 server_id** 取 `count(distinct user_id)` 与 `sum(pay_price)`，跨期对比再 `INTERSECT` 出同服 cohort——服数不同时只比率不比绝对值。

## 三½、节日窗口怎么切
- `dim_iap` **没有「属于哪个节日」字段**（iap_type2-8 都不是）⇒ 节日窗口靠逐日 `iap_type='混合-节日活动'` 收入断档切（节间日收入跌到 <$2k），名字从礼包名推（如「2026音乐节-xxx」）。节日之间横比只比**开局 7 天**（新节日天数不够）；全游戏收入有非节日大单（2026-06-15 周 ~$1M），横比用付费人数别用总收入。查法=`KB\方法论\P2_Gacha形式T级排行_20260813.md` §五 ④。

## 三¾、全游戏模块增长对比（两段时间按 iap_type 横比）
- 查法：`SELECT d.iap_type, sum(CASE WHEN 前段 THEN pay_price END), sum(CASE WHEN 后段 ...), count(distinct CASE ... user_id END) FROM v1041.ods_user_order o LEFT JOIN v1041.dim_iap d ON d.iap_id=o.iap_id WHERE pay_status=1 GROUP BY 1`（iap_type=模块，如「SLG-机甲协同科技」「混合-BP&月卡」）。
- ☠ **2026-06-15 周有 ~$88万异常大单**：iap_type「SLG-基因片段-宝石」$46.6万/73人 + iap_type 为空 $41.2万/104人，跨期对比必须剔除，否则前段虚高。
- 结论样例（2026-10-28）：P2 08~10 月增长＝新系统「机甲协同科技」首发 + SLG 消耗，节日只 +4%，订阅类掉人；报告=`KB/产出-数据分析/P2_近一年节日收入_模块拆分_20261028.md` §六。

## 四、性能坑
- ☠ `query_trino.py` **默认 `--limit 100` 静默截断**（结果里 row_count=100 不报错），逐日一年/按礼包名明细一定超，必须显式传 `--limit`。2026-10-28 逐日查曾只拿到 100 天。
- ☠ 即使传大 `--limit`，**服务端也会在 5 万行截断**（row_count=50000）⇒ 用户级明细别拉回本地，一律在 SQL 里聚合。☠ 调脚本别用 `python -I`（会忽略 PYTHONIOENCODING，中文乱码），用 `-X utf8`。
- 跨 >2 个月的 `ods_user_asset` 全量扫描会超 120s。**要么用 `OR` 把 partition_date 收成几个窗口（推荐，一次查完多期）**，要么 `run_in_background`。
- Git Bash 下 **`/tmp` 不存在**，脚本输出重定向要落 scratchpad 绝对路径；`PYTHONIOENCODING=utf-8` 必设，否则中文/emoji 打印报 GBK 错。

## 实战案例
[[project_p2_mecha_gacha_revamp_regression]]（六期同服 cohort 对比，含可直接抄的 SQL：`KB\产出-数据分析\P2_机甲抽奖改版回归_20260824.md`）
- **没配置表也能做模块回归（2026-11-03）**：在 p2/gs 仓的 `igame/bi/def/reason.go` 和 `const.go` 里 grep 模块名，拿到 reason_id → 用 `ods_user_asset` 逐日分组就能看出上线窗口和部署服；礼包号段用 `dim_iap.iap_id_name LIKE '%模块名%'` 圈。活动里不入资产表的计数（比如节日宴会的菜品）代码会手动补打点，看模块下的 `bi.go`。案例：KB `P2_联盟宴会_*` / `P2_节日宴会_*_20261103`
- **P2 帮派运动会（11-03）**：`ods_user_activity` activity_type='21121120'，attribute1.cat=101411049 是个人加分（user_id=玩家，delta=任务分），101411050 是帮派加分（target_id=帮派，activity_score=帮派累计分）；两行相差几毫秒，按 server_id+delta+时间配对，就能知道每个玩家属于哪个帮派。attribute4 是榜 ID：21221045/046 = 青铜~黄金合榜（拆不开段位），131/133 = 史诗，132/134 = 传说。期次看 `ods_user_asset` reason_id=union_competition_buy_chance。SQL 见 KB `X3_公会远航赛_首期回归_20261103\档位重定\`。
- **P2 钓鱼（11-05）**：礼包 2013450053~060 钓鱼等级(成就)包 / 061~065 鱼竿 2~6 级（顺序买、限 1，满 $114.95）/ 066~071 鱼饵补给（071 限 10 次=唯一复购点）/ 072~074 随机 / 075 BP；参与者 = 鱼饵 `11112833` change_type='2' reason=`fishing_drop`；只上过两期：春节 2026-01-20~27、深海 06-24~07-01（01-09~16 零星单是测试服）。鱼竿数值在 2121 `actv_fishing_rod` 行 status（本地快照 `KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\_sources\p2_slot_config_2121_*.csv`，1111 道具快照同目录，GSheet CLI 失效时用它）。报告+SQL=`KB\产出-数值设计\X3_11月黑五节日\钓鱼鱼竿权益_P2调研_20261105\`。

- **时区补充**：`created_at` 已是北京时间(UTC+8)，`ods_user_asset`/`ods_user_order` 都别做 -8h。Why：首次按 UTC 转换，窗口偏移、数据量少了约 75%（原文；玩家数 3,019 vs 5,492），与用户对数才发现。X2/X3 是否同理待验证。(原 p2_datain_timezone)
