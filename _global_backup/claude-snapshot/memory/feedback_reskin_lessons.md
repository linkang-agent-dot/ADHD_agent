---
name: feedback-reskin-lessons
description: X2 节日换皮（2026 占星节→拓荒节，20 活动 553 行）两轮踩坑合并——换皮脚本 ID 分配/替换、引用链只追一级漏掉 JSON 内二三级引用、rowIds 白名单静默漏行（名字对≠实物对）、新增必检表、GSheet 写入位置/页签/克隆列坑；下次换皮前逐条过
metadata:
  node_type: memory
  type: feedback
  modified: 2026-09-23
  merged_from: [feedback_reskin_lessons, feedback_reskin_lessons]
---

# X2 节日换皮踩坑清单（2026-05-18~19 拓荒节第一轮 + 测试阶段第二轮 + 06-08 BP 解锁 BUG）

> 适用：X2 GSheet 配置换皮（表号 2112/2115/2121/2011/2013…为 X2 表）。**下次换皮前按节逐条确认已落地**。GSheet 通用写入铁律见 [[feedback_gsheet_write_rules]]，本文只留换皮特有的。案例存档：`config-library/cases/2026_pioneer_reskin_from_astrology/`。

## 一、引用链：脚本只追一级，JSON 内的二三级引用全漏（第二轮头号问题）
- ☠ 换皮脚本只追 `2112 → components → 子表` 一级；子表行内 JSON 字段（expr/status/iap_status/category_param）还引用更深层的表，没自动追踪。⇒ **换皮后必做全链路验证**：从 2112 出发递归查每个引用子表行，再查行内 JSON 里所有 ID。
- 漏掉的链路实录（表现 → 修复）：
  - 2121 wonder_egg_drop → expr 内 2124 drop ID：Wonder 金蛋还是旧奖池 → 替换 expr 内 7 个 drop ID
  - 2121 task_group → array 内 2115 任务 ID：Wonder 积分任务还是观星球 → 新建 15 个任务 + 更新 array
  - 2121 discount → status 内 2011 IAP ID：掉落转付费礼包不触发 → 新建 2011+2013 + 更新 status
  - 2011 iap_status → drop ID（随机礼包奖池）：Gacha 随机礼包不出 → 新建 5 行 2124 + 更新 iap_status
  - 2141/2142 通过 activity ID 关联（不在 components 里）：Gacha 内圈没奖池 → 新建 2141(2行)+2142(9行)
  - 2024 iap_custom_chest 通过 2013 template_id 关联：周卡自选坑位空 → 新建 30 行
  - 1111 金蛋道具 category_param → 2124 drop ID：金蛋掉旧道具 → 替换 7 行
  - 1111 周卡解锁 category_param → 2013 ID：解锁不对 → 修正 3 行
  - ☠ 累充 2122 score_rule 必须包含**所有新 2011 ID**：每新增一个 2011 都要加进去，否则购买不计入累充
- ⚠️ 需手动检查的表：2141/2142（activity ID 关联）、2024（2013 template_id 关联）、1111 category_param（内含 2124/2013 引用）。
- 已知追踪链（待补进 table-reference.md）：Wonder 金蛋 `2112→2121(wonder_egg_drop)→2115(task)→2124(drop)`；BP `2112→2130→2131` + `2122→2118`。
- ☠ **复用旧组件≠不用检查**：复用的旧行 JSON 可能引用旧节日道具/活动 ID。

## 二、名字对 ≠ 实物对：rowIds 白名单静默漏行（06-08 拓荒节 BP 解锁 BUG）
- ☠ `gsheet-config-replace` 的 item 替换会**静默跳过**不在 `rowIds` 白名单里的行，不报错不警告 ⇒ 引用侧改成新值、发放侧实物没改。
- 实证：买 IAP(`2130.Pkg`) → `2013.A_ARR_other_items` 发通行证道具 → 该道具被消耗时**必须 == `2130.QualityUpItem`** 才翻 PayType。换皮把 `2130.QualityUpItem` 改成新道具 `111111319/320`，但 2013 的 `2013910062/063` 两行没进白名单 → other_items 仍发旧占星道具 `11119495/96` → 买了、道具自动消耗、PayType 停 0 不解锁。更阴：这两行 `temp_desc/pkg_title/config_id` 另一步已改成「拓荒节2026」，单看名字以为换好了。
- ✅ 做法：①凡「某表引用道具 ID + 另一表发这个道具」的配对（BP 的 QualityUpItem↔IAP other_items、解锁道具↔发放道具）两边逐一比平 ②跑 replace 前确认 rowIds 覆盖全部该改行，尤其 2013 的 BP/解锁类 product 行 ③**X2 BP「买了不解锁」先查**：`2130.Pkg`(买啥) → `2013.other_items`(发啥，col18，serial_number:100/ishighlight:true 那个是通行证道具) → `==2130.QualityUpItem/LevelUpItem` → 翻 PayType。
- ⚠️ LC key 也会漏：2013 pkg_title 还用 astro LC key（脚本只换了 2112 的）⇒ 所有含 LC key 的表都要查。

## 三、换皮脚本（activity_reskin.py / run_all.py）
- ✅ 已修：①子表 ID 跨活动碰撞（每活动独立查 tail，GSheet 没写入 tail 不变）→ run_all.py 累积 next_id 传给下个活动 ②2116/2122/2118 的 id_col 配错（ID 不在 col[1]）→ 逐表确认修正到 X2_TABLES ③base_activity_id 被全局替换 → clone_rows 加 `preserve_cols=[6]` ④2013 反向查 idrange 过大（630 行污染）→ Step 2 加 target ID 过滤 + Step 4 按跨度分段读 ⑤tail 不支持 `--id-col` → get_tail_max_id 只传 `--tab`。
- ☠ **ID 替换链式错误**（354→355→356… 全变 359）⇒ 先建完整映射 dict 一次性 `re.sub`，禁 for 循环逐个替换。（待优化）
- ⚠️ 待优化：JSON 配置加 `reuse_types: ["drop","retake",...]` 声明哪些子表复用；COMPONENT_TABLE_MAP 补全 wonder_egg_drop→2124、battle_pass→2130→2131、rank→2122→2118；手动补配后把 next_id 写回 `next_ids.json`（否则撞自动分配 ID），或统一走脚本生成。

## 四、写入（write_activity.py 与手写脚本）
- ✅ write_activity.py 已修：禁 append INSERT_ROWS 改 insertDimension+values.update；备份页签 `xxx_bak_` 被 gsheet_query 优先选中 → 改 `_bak_` 前缀；2115 写错页签（装备打造 vs 线上）→ TABLES 改线上页签。其余（写前查已存在、从后往前删、崩溃先验状态、首写前备份且每 spreadsheet 只备份一次、超长 JSON 超 Windows 命令行 8000 字符 fallback 逐 cell/临时文件、补 p2_title 列、克隆读 A:AZ）已固化进 [[feedback_gsheet_write_rules]]。
- ☠ TABLES 配置必须补全所有可能涉及的表（2118/2130/2131/行军特效曾不在里面，手动写入绕过了安全机制）。
- ☠ **`len(values)` 定位最后行已犯 3 次**（2142 数据插到表头）→ 用 `gsheet_utils.py` 的 `find_last_data_row()`。
- ☠ **页签名要跟导表工具读的完全一致**：2142 有带/不带后缀两个同名页签，默认写到了不带后缀那个；「天赋投放活动」这类后缀不能省。
- ☠ 克隆必须按目标表头列数补全（2024 源行 10 列、目标 11 列，缺 A_INT_max；源行 19 列只复制 10 列）——INT 列空 fwcli 报错。
- ⚠️ 改列前先对比源行确认列位置（修 1111 category_param 列号算错，use_labels 列被写入错误数据）。

## 五、换皮必检表（原 reskin skill 只覆盖 2112/2115/2116/2121/2122/2124/2135/2011/2013/2137）
| 表 | 说明 | 何时需要 |
|---|---|---|
| 2141 activity_without_gacha_pool | 无底 Gacha 奖池 | 有 Gacha 抽奖 |
| 2142 activity_without_gacha_reward | 无底 Gacha 奖励 | 同上，页签名可能带后缀 |
| 2024 iap_custom_chest | 自选礼包坑位 | 有周卡/自选礼包 |
| 2151 activity_monopoly_gacha_map | 大富翁地图 | 有大富翁 |
| 1365 march_effect | 行军特效外观 | 有行军特效，全列克隆 |
| 1187 FurnitureBuild | 装饰品家具 | 有装饰品 |

## 六、知识库待补（第一轮留的尾巴）
- X2 各表 id_col + QA 页签名完整对照 → table-reference.md；1365/1187/2151 的 SheetID 与字段 → table-reference.md。
- 每类活动子表依赖链（新建 vs 复用）、掉落转付费/强消耗/累充等「部分复用」活动的复用规则 → `config-library/cases/` 存档。

- ☠ **2026-10-19 去掉奖励里的一样东西＝改该奖励组的行，别换/删整个奖励号**：万圣星光集结 820701 至尊 Lv1 原奖励 82033014 = 庆典弹珠×45 + 凌霜表情；10-14 先换成只含阿迪娜表情的新组（弹珠×45 已丢）、5 分钟后整组删掉 ⇒ 格子全空，四分支（df/dev/qa/master）都带上了。判据：动奖励号前先 `awk '$2==<组>'` 看组里几行，只删表情那一行。

- 11-03 黑五抢购 3733：克隆上期礼包、把「节日钥匙/代币」等量换成本期的时候，要先核一下本期这种代币的消耗活动，在礼包售卖窗口里还开不开。不开的话，玩家买到手就是用不掉的东西。1:1 照抄数值不等于这一项不用核。

- ☠11-03 每日 P3：把旧道具换成新道具时「数量照抄」，会把便宜货的数量套到贵货上（黑五钥匙 20/100 → 万能传奇信物 20/100，$24.95 白送约 $400）。克隆时只要换了道具，就必须按价值重新换算数量，再拿现役同价位礼包的投放量做上限；「1:1 照抄」只适用于没换的道具。
