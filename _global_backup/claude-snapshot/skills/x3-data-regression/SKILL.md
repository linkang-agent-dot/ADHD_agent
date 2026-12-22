---
name: x3-data-regression
description: >-
  X3 节日 / 活动 / 模块的数据回归与效果分析唯一入口，走「模块装配」流程：先建框架定模块清单 → 逐模块翻规则卡认靶 → 三方确证 → 取数 → 出报告 → task-checker 守门。
  每个模块都必须同时读三方来源并在报告里标来源：①历史回归产物（KB 往期报告 + 口径统一.md）②Datain 数仓真实数据 ③x3-project 代码与 tsv 配置，用代码校验口径假设；缺一方写「未核」。
  触发词：数据分析、数据回归、回归报告、复盘、模块分析、付费分析、数据对比、效果分析、活动效果、节日回归、这个活动数据怎么样、
  卖得怎么样、ARPU、ARPPU、付费率、头部付费、冲榜、漏斗、渗透、拉宽拉深、X3 节日数据、模块收入。
  P2 / X2 的回归不走这里。
---

# X3 数据回归（模块装配 + 三方确证）

> 本 skill 只做编排，**口径细节全在 memory 里**，引路径不复制。memory 前缀 `M\` = `C:\Users\linkang\.claude\projects\C--Users-linkang\memory\`。
> 三份真源：`M\workflow_data_analysis_must_check.md`（开工必过，30 秒扫完）· `M\reference_data_analysis_module_registry.md`（★模块规则卡）· `M\reference_data_analysis_playbook.md`（完整方法论）。和本文冲突时**以 memory 为准**，并在收工时回来修本文。

## 0. 适用 / 不适用
| 适用 | 不适用（转去哪） |
|---|---|
| X3 节日整体回归、单模块深挖、多模块诊断、跨期对比（vs 上届/前代节日）、头部/冲榜分析、给 +2 的提升点汇报 | P2 节日回归 → `generate_event_review` skill（见 playbook §五）；X2 回归 → X2 相关 skill/KB，本文不展开 |
| 「这个活动数据怎么样」「XX 卖得好不好」类口头问题 | 纯聚合指标速查（DNU/留存/大盘 LTV）→ 直接 `datain-skill` |
| | 节日期间每日监控 → `C:\ADHD_agent\skills\x3-festival-monitor\`（日报脚本，模块映射真源） |
| | 定数值 / 算 ROI → `x3-numerical-design` |

## 最短执行序（每次照这个走）
1. 问设计 → 2. 读 / 建口径统一.md → 3. 列模块清单并和用户对齐 → 4. 每个模块：翻卡认靶 → 填三方确证表 → 取数 → 5. ground-truth JSON → 渲染 → 审计 → 6. 单文件内嵌 → 归档 → 7. task-checker → 回写口径 / 规律。
中途任何一步三方对不上、或 task-checker 报 block：停下来报给用户，不硬往下走。

## 1. 开工（框架先于取数，不许先查数）
1. **先问设计方案**（`M\workflow_data_analysis_must_check.md`）：这次做了哪些设计动作？每个动作的目的 / 预期 / 档位定价？有策划案或数值表就先读。没有预期就先反推一个，后面算 gap。「设计了但没人买」本身是结论。
2. **找本案「口径统一.md」**：有 → 先读，禁自创口径；没有 → 当场建（服段 / 窗口 / 分母 / iap 四段起步），模板见 `references\口径统一_模板.md`，范式 = `C:\ADHD_agent\KB\产出-数据分析\深海节&世界杯回归\数据口径统一.md`。
3. **列模块清单 = 报告目录**，先跟用户对齐再动手。来源：问策划 / 查 `ActvOnline__ActvOnline.tsv` / 排期甘特 / 往期同节日报告。
4. **给活动下判词**：拉宽（付费率 / 渗透）还是拉深（ARPPU / 客单）？后面所有结论都围绕这句话。
5. 选体裁：只有 1 个模块要深挖 = 单模块报告（先写「回归框架.md」目的 / 数据 / 优化三列）；全模块 = 节日整体；每段带判词 = 多模块诊断（playbook §〇）。

## 2. 逐模块认靶（禁承袭上一个模块的范围）
清单里每个模块去 `M\reference_data_analysis_module_registry.md` 翻卡，按四格走：**验证/意图 → 靶指标 → 度量口径 → 踩坑**。口径由靶倒推（排行榜的靶 = 头部付费，不是整体付费率；阶段奖的靶 = 节点转化）。库里没有的模块 = 当场建卡（先想清目的和靶），收工写回模块库。
兜底四问：① 窗口 = 该模块**自身**活动窗口 ② 人群 = 靶要求的那群人 + 实际部署服段 ③ 分母 = 该窗 × 该段总付费人数（或靶要求的分母）④ 对照 = 形式同构的先例 + 自然衰减基线。
每个模块收尾必须回答一句：**它有没有达到目的？**

## 3. ★三方确证（本 skill 的骨架）
**每个模块取数前填一张小表**（模板 `references\三方确证_模板.md`），三方对不上 = 先停，查清再算，不许挑一个顺眼的往下走。

| 维度 | ①历史怎么算 | ②代码 / 配置怎么写 | ③数仓怎么查 |
|---|---|---|---|
| SKU / 付费件家族 | 往期报告的 iap 清单 | Pack 表按活动名反查全部 PackType（链式 / 成就 / 储蓄罐 / 锚点 / BP / 抢购 / 每日） | 开放式全量 iap 扫描：拉窗口内全部售出 iap 肉眼扫，加阳性对照服 |
| 窗口 / 服段 | 口径统一.md 的服段/窗口段 | ActvOnline 时间 + iGame 部署单的 servers | `ods_user_activity` 参与口径（`attribute1` 里的 `activityCfgID`） |
| 进度 / 积分 / 名次 | 往期同形式怎么定义 | 服务端 handler 实际怎么累计、怎么结算 | `activity_step` / `change_count` 数量指纹 |
| reason_id 语义 | 往期踩坑记录 | reason 写入处的调用链 | `change_type` + 同玩家同时间的配对 reason |

### ①历史回归产物
- 目录 `C:\ADHD_agent\KB\产出-数据分析\`，先看 `_索引_产出-数据分析.md`，再找**同模块 / 同形式**的往期报告和该案 `口径统一.md`。
- 复盘 README 范式 = `C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_开箱头部付费_20260910\README.md`（口径 → 结论表 → 产物 / 换期复跑说明；带 FINAL 标注，被推翻的口径写「作废」）。
- ☠ 往期报告的数字可能被后来推翻（例：09-10 按花费排序代理名次 → 09-16 用真实榜作废）。引用前先看同目录有没有更新的追加段。

### ②x3-project 代码与配置
- **配置真源只认** `git -C C:\x3-project show origin/<分支>:gdconfig/tsv/<表>.tsv`。☠ `C:\x3-project\gdconfig\tsv` 这个目录本身是老仓的 nested checkout，在它里面 `git -C` 读到的是老仓；⛔ 老仓 `C:\x3\gdconfig` 及 `gdcfg-*` 一律不查（见 MEMORY.md「X3配置真源」行）。要的是**窗口期线上版本**：用当时的 commit，别信 HEAD（口径统一范式 §8 BP 归属踩过）。
- 常用表：`ActvOnline__ActvOnline`（活动 / 窗口 / RankID / 累充白名单 col49）、`Pack__Pack`（92 列，限购 = [20]BuyCount，内容 = [13]Content）、`Rank__RankCfg`（`RankCondition` 上榜门槛、`MailID` 结算模板）、`ActvExchange__ActvExchange`（单价 / Limit）、`ActvCrafting__*`（福箱）、`ActvBattlePassScore__*`（BP 档位与购买包）、`Reward__Reward`。
- 业务逻辑：`C:\x3-project\server\GameServer.Hotfix\PlayerMeta\Activity\ActivityMeta.<玩法>.cs`（玩家侧）+ `C:\x3-project\server\GameServer.Hotfix\ServerActivityMeta\`（服级实例）。用它校验：积分 = 什么行为累计？名次按什么排？结算发什么？某 reason 是增还是扣？共享随机 / 选档有没有版本修复（`git log` 看上线时间）？
- 查配置也可用 `x3-repo-config-query` / `x3-config-export` 的 `actv_lookup.py`（只读用法）。**本 skill 全程只读，不改 tsv。**

### ③Datain 数仓
- 明细 SQL：`python C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py --datasource TRINO_HF --limit 5000 --sql "..."`（用法见 `M\reference_ai_to_sql.md`）。聚合指标（大盘付费人数 / DAU / Cohort）：`datain-skill`。
- 表：`v1090.ods_user_order`（收入）/ `ods_user_asset`（资产，看 reason_id + reason_sub_id + change_count）/ `ods_user_activity`（参与、BP 等级）/ `ods_user_login` / `dim_iap`（名字、iap_type3 场景标记）/ `dl_user_rlevel_all_info`（R 级快照）/ `dl_active_user_asset_balance_d`（余额）。表名要不要带 `iceberg.` 前缀，memory 里两种说法都有，先 `SELECT ... LIMIT 1` 试一下。
- 资产查法、reason 拆渠道、结算邮件核验：`M\reference_x3_datain_asset_query.md`。dim_iap 分类与节日白名单：`M\reference_x3_dim_iap_master.md`。

### 报告里怎么标来源
每个模块章的口径注脚写一行：`来源：①<往期报告/口径统一 路径 §> ②<表名@分支commit / 代码文件:方法> ③<SQL 脚本名 + 跑数日期>`。
缺哪方写 **「①/②/③ 未核：<原因>」**，不许省略。推断没实证的结论行内标「未验证」（`M\workflow_data_analysis_must_check.md`：只标这个，不搞置信度分级）。

## 4. 取数与计算 · 口径铁律 checklist
逐条过，出处都在 memory：
- [ ] **收入 = `sum(pay_price)` + `pay_status=1`**。禁把 TOKEN 单走 `actual_charge`（代币单位 = USD×100，会虚增百倍）。→ `M\workflow_data_analysis_must_check.md`、playbook §三 数据源映射
- [ ] **活动付费 ≠ 玩家全游戏付费**：报「某活动 / 某榜的付费」必须按活动线 SKU 圈，能差一倍以上（周年福箱 $142,860 vs $62,822）。→ must_check §三
- [ ] **圈全付费件家族**：Pack 表反查 + 开放式全量 iap 扫描两路互验；BP 奖励在轨道里、扫 Pack.Content 扫不出来要手补；跨节日共用包（130020/021、1002001、周卡、存钱罐）按 iap 拆不开，要走活动 ID。→ must_check §三、`M\reference_x3_dim_iap_master.md`
- [ ] **三件套**：收入 / 买家 / **付费玩家付费率** / ARPU / ARPPU / 复购 / max，逐档带；跨模块比拉动力以**付费玩家 ARPU** 领衔。→ `M\workflow_data_analysis_must_check.md`
- [ ] **ARPU 分母 = 该窗该段总付费人数**（含没买本活动的付费玩家），不是活动买家；判衰减 / 趋势再用 /DAU。→ `M\workflow_data_analysis_must_check.md`
- [ ] 转化率 / 购买率用**付费玩家**当基底；条件漏斗分母 = 到达该阈值的窗口付费玩家。
- [ ] R 级固定档（超R ≥$1000 / 大R $200-999 / 中R $50-199 / 小R $1-49），快照取**活动开始前一天**。→ playbook §二
- [ ] 服数不同只比率；服段不同再补一次「限回共同服段」稳健性检验，两个数都报。对照窗口先核排期甘特有没有并行节日。→ playbook §二
- [ ] **asset_id 带前缀**（`Item_` / `Skin_` / `Card_`…），裸 ID 返 0；`change_type='1'` 是字符串；列名 `change_count` 不是 `change_num`；英雄多形态要合并去重。→ `M\reference_x3_datain_asset_query.md`
- [ ] **结算邮件模板不能直接当指纹**：先 grep `Rank__RankCfg` 的 MailID，数它被几个榜共用（1000018 被 70+ 榜用）；Mail 行 `activity_id` 全空；数仓记的是「领取」不是「发送」。→ 同上文件末节
- [ ] 名次用**结算奖励数量指纹**拿真实榜，禁按花费排序当代理；先看 `RankCondition` 门槛。→ must_check §三
- [ ] `query_trino` 默认只回 100 行：显式 `--limit`，**返回行数 = limit 就当截断**；未返回 ≠ 0；全量扫描加已知阳性对照，阳性为 0 整批作废。
- [ ] 日粒度多指标**先各自聚合再按日期关联**，禁订单 × 参与 × 付费直接多表 JOIN；重复实例先做唯一实例白名单，三路共用。
- [ ] 圈族禁裸 ID 前缀（同前缀 ≠ 同功能），出结论前换成 grep 名字得到的具体名单；模块按名字语义归类不靠 id 段。
- [ ] Datain 同名指标先辨 cohort（`_0d` = 当日新增，查大盘禁用）；交付前核 ARPPU 合理性（SLG 大盘 $10~30 量级）。
- [ ] 数仓 = 北京时间，iGame = UTC，对账差一天正常；`partition_date` 是字符串。
- [ ] 钻石估值 1 USD = 500 钻（充值口径）；对照节日数值表前先验它用的是不是 1000 钻，同一份对比只用一套。→ `M\reference_x3_roi_valuation.md` §一 / §一·五
- [ ] 免费投放报**人均**不报总名义；事件型模块（场次 / 轮次）先归一化到单事件再判走势。→ `M\workflow_data_analysis_must_check.md` 规则 5
- [ ] 大 R 集中服单独标注或排除；n<15 标「波动大」。

## 5. 出报告
**结构**（playbook §三 报告结构模板）：一句话总结论 → 3-4 个 KPI 卡 → 逐模块章（按模块清单，每章：黄框大结论 + 胶囊切换视图 + 每视图蓝框小结论，窗口 / 服段 / 分母 / 三方来源写在章注）→ 设计回溯（设计 vs 实际对账，单模块页用礼包 / 流程 / 数值三支思维导图）→ 待人工补充清单 → 下期建议（P0/P1/P2）→ 口径附录。
- 每条结论 = 一句话判词 + 数据锚点 + 配图，先结论后图；🤖数据 → 👤一句大白话判断 → 🔧建议；判词配色（正常绿 / 关注橙 / 异常红）。
- 增长结论要点名在动的因子（增长 = ARPPU × 付费率 × 盘子）。
- **全貌一次列全**：算不出 / 无锚 / 归不了类的**单开一栏标「未计入」**，代码里每个 `continue` / `filter` 都要在输出里有去处（`M\workflow_data_analysis_must_check.md`）。
- **不引入置信度分级**，只给推断行标「未验证」。
- 用语：禁「对打」（写「历史数据对比」）、禁「本质上 / 定位是」这类没数据的抽象话。
- 给 +2 的版本只留四类：收入总额 / 涨幅% / ARPU / 节日收入占比；界面图用 `C:\Users\linkang\Pictures\X3验收\` 真机截图（`M\workflow_data_analysis_must_check.md`）。

**生产链**（`M\workflow_data_analysis_must_check.md` 第六节）：
1. SQL 结果先落 **ground-truth JSON**（一个数只算一次）；
2. HTML 只读 JSON 渲染；
3. 渲染后跑审计，渲染值 ≠ JSON 就是报告改漏了。三件套模板走 `x3-repo-bi-dashboard` skill（真源 `C:\x3-project\.claude\skills\online-bi-dashboard\assets\template-{compute,generator,audit}.py`，复制到案子目录改，不在仓里改）。
4. 胶囊 / 大小结论的 CSS+JS 可直接抄 `C:\ADHD_agent\KB\产出-数据分析\X3_深海世界杯_框架回归\_gen_母题4.py`；图表选型可用 `chart-visualization` / `data-analysis`。
5. 发出去的 HTML 必须单文件自包含：`python C:\ADHD_agent\KB\方法论\tools\html_inline_assets.py`（JS 动态拼的图片路径它吃不到，要手动内嵌）；交付前验所有 `<img>` 都是 data URI，并复制到隔离目录打开验一遍。
6. HTML 本地打开，不发 Artifact；要发内网 demo 才走 `html-deployer` / `C:\ADHD_agent\KB\方法论\tools\demo_publish.py`。

**归档**：`C:\ADHD_agent\KB\产出-数据分析\X3_<节日或模块>_<主题>_<YYYYMMDD>\`，放：报告 HTML（FINAL 标在文件名或 README）+ `README.md`（口径 / 结论表 / 产物清单 / 换期复跑改哪里）+ 取数脚本 + ground-truth JSON + 本案 `口径统一.md`。作废版本在 README 标「作废」，别删别混。

## 6. 收工
1. 派 `task-checker` agent，`type=data-analysis`，传报告 HTML 路径 + 本案口径统一.md 路径。清单 = `C:\ADHD_agent\.claude\quality-gate\data-analysis-checklist.md`（11 条客观项，其中 窗口口径标注 / 分母写进表注 / 表带三件套 / 口径文档一致 / 结论配图成对 5 条为 block）。有 block 先修再报。
2. 本案新定的口径（服段 / 窗口 / iap / 脚本）→ 回写该案 `口径统一.md`。
3. 通用新规律 → 追加 `M\workflow_data_analysis_must_check.md`（浓缩）/ playbook 对应层；新模块或靶被修正 → 改 `M\reference_data_analysis_module_registry.md` 对应卡。不新开 feedback 文件。
4. 三方确证里发现的「代码和往期口径不一致」要写进口径统一.md，并在往期报告 README 追加订正。

## 7. ☠ 坑清单（一行一条，细节在括号里的 memory）
- 用 TOKEN 的 `actual_charge` 算收入 → 虚增百倍、造出假巨鲸（`workflow_data_analysis_must_check`）
- 把榜上玩家的全游戏付费报成活动付费 → 差 2.3 倍（must_check §三 周年福箱）
- 按花费排序当排行名次 → 改用结算奖励数量指纹（must_check §三）
- 结算邮件模板当指纹 → 先数 MailID 被几个 RankID 共用（`reference_x3_datain_asset_query` 末节）
- 只按一张表（如 AchievePack）圈活动收入 → 漏链条包家族，「零变现」误判（must_check §三 航海案）
- 裸 ID 前缀圈族 → 混入别的活动，+29% 被吹成 +95%（must_check §三 海妖案）
- `query_trino` 静默截断 100 行 → 读成「服务器在消失」（`reference_ai_to_sql` 末节）
- asset_id 不带前缀 / `partition_date` 当 date 比 → 静默 0 行（`reference_ai_to_sql`、`reference_x3_datain_asset_query`）
- 多指标原始表直接 JOIN → 笛卡尔放大金额和人数（must_check §三 纪念卡 D7）
- 用节日全窗算晚开模块付费率 → 周卡 3.6% 低估，自窗 5.1%（口径统一范式 §6b）
- 服段不同直接比比率 → 马戏 −10% 其实打平（playbook §二）
- 基线窗口被并行节日污染 → 先核甘特（playbook §二）
- 挑最亮眼的先例当对照 → 先核形式同构（`workflow_data_analysis_must_check` 规则 6）
- 按日均判事件型模块「衰减」→ 单场归一化后结论反转（同上 规则 5）
- 用层号 / 档位序号当跨版本漏斗横轴 → 改用累计付费额或终点产出（playbook §四 16）
- 凭 reason_id 名字判「兑换 / 回收」→ 看 change_type + 配对 reason + 代码调用链（must_check §三）
- 配置没变但某档奖励突变 → 查共享随机 / 选档代码的上线时间（must_check §三 航海 Item_11003）
- 判「付费深度不够」没拆人浅 vs 货架浅 → 结论反转（must_check §三 海妖地牢）
- 构成表按自认为的重要性裁剪 → 用户连纠三次（`workflow_data_analysis_must_check`）
- 从数据反推礼包结构 → 漏掉「设计了没人买」的档（`workflow_data_analysis_must_check`）
- 在 `C:\x3-project\gdconfig\tsv` 里 `git -C` → 读到的是老仓（MEMORY.md 配置真源行）

## 8. memory 里还没统一的口径（用前自核，别照抄旧写法）
| 点 | 说法 A | 说法 B | 本 skill 取 |
|---|---|---|---|
| 收入公式 | must_check §三 / playbook §三：一律 `sum(pay_price)` | `workflow_data_analysis_must_check`、`reference_x3_datain_asset_query`、周年 README 09-10 段：`usd` 取 actual_charge，其余取 pay_price | A（usd 单两者相等，数值一致；写法统一成 A，少一处出错点） |
| playbook 货币口径行 | 「Datain pay_price≈USD×2」 | 同文件下方：「pay_price 是美元标价」 | 以下方为准，前一句疑为旧口径 |
| 排行名次 | must_check §三（09-16）：禁按花费排序当代理 | 模块库「排行榜」卡周年锚点 + 09-10 README：按花费排序当代理 | A；模块库卡片待回写 |
| 表名前缀 | `reference_ai_to_sql`：`v1090.<表>` 直接用 | 同文件 09-10 段：必须 `iceberg.v1090.<表>` | 先试，报错就加前缀 |
| dim_iap 源表路径 | `reference_x3_dim_iap_master` 写 `C:\x3\gdconfig\tsv\Pack__Pack.tsv` | MEMORY.md：老仓已禁用 | 一律改读 x3-project `origin/<分支>` |

## 9. 关联
- 真源：`M\workflow_data_analysis_must_check.md` · `M\reference_data_analysis_module_registry.md` · `M\reference_data_analysis_playbook.md`
- 口径：`M\workflow_data_analysis_must_check.md` · `M\workflow_data_analysis_must_check.md` · `M\workflow_data_analysis_must_check.md` · `M\workflow_data_analysis_must_check.md` · `M\workflow_data_analysis_must_check.md` · `M\workflow_data_analysis_must_check.md` · `M\workflow_data_analysis_must_check.md`
- 数仓：`M\reference_ai_to_sql.md` · `M\reference_x3_datain_asset_query.md` · `M\reference_x3_dim_iap_master.md` · `M\reference_x3_roi_valuation.md`（只看开头口径段）
- Skill：`datain-skill` · `x3-repo-bi-dashboard` · `chart-visualization` · `data-analysis` · `html-deployer` · `x3-numerical-design`（算 ROI）
- 守门：`C:\ADHD_agent\.claude\quality-gate\data-analysis-checklist.md` + `task-checker`（`C:\Users\linkang\.claude\agents\task-checker.md`）
- 外部范式：`C:\x3-project\AIDocs\x3-frameworks\bi-analysis\`（audit-checklist / analysis-methodology）· `C:\ADHD_agent\KB\方法论\X3工程仓_skill与AIDocs盘点_20260923.md`
