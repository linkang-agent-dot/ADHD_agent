> ## ⚠️ 状态更新（2026-09-03 晚）：本报告结论已被推翻，勿据此行动
>
> - **qa 侧已显式撤回本次 W2 涨价**：`b43b5f46` Revert "Merge branch 'feature/anniv-skinpack-w2-live-qa-20260903'"，经 `a583a450` 合入 qa → origin/qa 与 origin/dev 的 Pack 19242 已回到 39.99/113。（不是 merge driver 静默丢改动，是主动 revert。）
> - **master 侧进一步在撤整个 feature**（含 ActvType 87 礼包壳）：见第 2 章产物 `../X3NEW-周年史诗皮肤礼包revert-master_20260903/`。
> - **本报告仍可参考的部分**：门禁实跑法、数值基线对齐（$99.99 皮肤包家族）、5 个 finding 的判据。**「可上 qa」这个结论作废。**
> - 当前项目状态以 memory `x3-anniv-skinpack-9999-open-questions` 顶部「状态翻转」段为准。

# 26周年史诗皮肤礼包 W2(赛米拉) 上线版本同步到 qa —— 配置改动风险审查（FINAL）

- **审查对象**：`58e7908d`（gdconfig，分支 `feature/anniv-skinpack-w2-live-qa-20260903`，基线 `5a742453` = 当时的 `origin/qa`）
- **审查日期**：2026-09-03　**结论**：可上 qa；4 个非阻塞项 + 3 个流程项需跟进
- 上游背景与 W2/W4 分期状态见 memory `x3-anniv-skinpack-9999-open-questions`

## 1. 改动是什么（5 表）

| 表 | 改动 | 意图 |
|---|---|---|
| `Pack__Pack.tsv` | 19242：`列5` 39.99→99.99、`Price` 113→115 | 涨档到 $99.99 |
| `Reward__Reward.tsv` | 删 16104821-825，增 16104837-842（组号 15901343 不变） | 内容升级为 皮肤+50000钻+500VIP+25钥匙+25罗盘+**80庆典弹珠(1214)** |
| `ConstConfig__ConstCfg.tsv` | `MainPackSpecial` 追加 `19242` | 该包不参与主界面礼包集中显示 |
| `ActvOnline__ActvGroupSchedule.tsv` | 新增 10736：102805 → 106106，`StartTime=0`、`DurationType=2` | **本次真正的结构性改动**：礼包活动 106106 从"独立 iGame 提单"改为随 hub W2 开、随 hub 结束 |
| `i18n/Text__Text.tsv` | 从 `ActvName_106106\|HeroSkin_Name_101703\|Item_Name_5301703\|Pack_Name_19242` 合并行中**拆出** `TXT_Pack_Name_19242`＝「周年皮肤特惠·赛米拉」 | 礼包名与皮肤名解耦 |

**范围只到 W2**：19243(玛琳娜/W4) 在本分支保持 39.99/113 + 老奖励组 16104826-830。

## 2. 门禁（全绿）

| 检查 | 命令 | 结果 |
|---|---|---|
| 静态自检 | `python scripts/pre_push_check.py --dry-run HEAD 5a742453` | exit 0（显式传基线才跑到真校验） |
| i18n | `python scripts/i18n_check.py all 2>&1 \| grep -E "19242\|106106\|15901343\|1610484"` | 零命中 |
| 导表实跑 | `cd Tools/table_exporter && python -c "import ExportTable; ExportTable.export_tables(r'../../temp_review_gate', r'../../tsv', [])"` | exit 0，无 ERROR（产物已清） |
| 运行时复核 | `exec temp_review_gate/data/{Reward,Pack}Data.py` | 15901343 六行数量正确；`Price=115`、`Name=TXT_Pack_Name_19242` |
| 跨分支撞号 | 16104837-842 / 调度 10736 在 master/qa/dev/dev_3rd | 0 命中；dev_festival 上逐字段相同 → 回流无冲突 |

数值面：$99.99 皮肤包家族基线（18013 柳柳 / 19078 霍普金斯 = 皮肤+50000钻+500VIP）完全对齐；`Tag 2700%` 是 141 个包跨价位共用的固定营销标签，**不是漏改**。

## 3. findings（按严重度）

| # | 级别 | 问题 | 位置 | 处理建议 |
|---|---|---|---|---|
| 1 | 🟡 P1 | `Pack.Name` 中文源列仍是「海盗船长·赛米拉」，与新拆出的 `TXT_Pack_Name_19242` zh「周年皮肤特惠·赛米拉」不一致。运行时取 Text 所以**显示正确**，但下次 i18n 扫描可能按 tsv 中文源把 zh 打回旧文案 / 重新并回 HeroSkin 行 | `tsv/Pack__Pack.tsv` 19242 行 `Name` 列（dev_festival 上 19242+19243 同样） | 把 `Name` 列改成「周年皮肤特惠·赛米拉」 |
| 2 | 🟡 P2 | 80 庆典弹珠(1214) 唯一出口是 `ActvMarble 8501` / `ActvOnline 101030`(group **148**)，礼包活动挂 hub 102805(group **147**)。两者 `TimeController=0`，窗口全在 iGame，配置层查不到 | 排期 | 对甘特图确认 101030 在 W2 期间或之后仍在线。**缓解**：1214 无 `ItemLife`（可囤）+ 101030 配了 `ItemRecycle 1214,2071` 兜底 → 只有「101030 在 W2 开始前就结束」才是真死资源 |
| 3 | 🟡 P2 | `Pack.TimeCycleID=6014` = TriggerType 5(触发后计时) / 167h59m59s = **7 天**；改成随 hub 开关后，若 W2 窗口 >7 天，礼包先过期而活动位还在 | 排期 | 确认 W2 hub 窗口 = 7 天（<7 天方向无害，活动先关） |
| 4 | 🟢 P3 | 106106 是全表 44 个调度子活动里**唯一 `ActvIcon` 为空**的；`ActvType=87` 全表只有 106106/106107 两行，无兄弟先例 | `ActvOnline__ActvOnline.tsv` | 问客户端：type 87 是否走 hub 页签渲染；若走，空 icon = 空白页签 |
| 5 | 🟢 P3 | 与 dev_festival 的 i18n **合并键顺序**不同（本分支 `ActvName\|HeroSkin\|Item`，df `HeroSkin\|Item\|ActvName`），键集合相同、功能等价，但双方相对 base 都改过这一格 → tsv3way 判真冲突 | `tsv/i18n/Text__Text.tsv` | 改成 dev_festival 的顺序，省一次人工裁决 |

小 nit：调度行 10736 备注列写「周年庆航海之路-W2赛米拉」（无空格），兄弟行 10722/10731 是「-W2 赛米拉」。纯注释列，不影响导表。

## 4. 流程项（非配置缺陷，但影响上线）

1. **绕过了 dev**：本分支基于 `origin/qa` 直接改。dev/master 上 19242 仍是 39.99/113 + 老奖励组，`MainPackSpecial` 也没有 19242。仓库约定是 `dev → qa → master`。
2. **W4 完全没进来**：19243 涨价、`Reward 16104843-848`、调度行 10737、`MainPackSpecial` 的 19243 都只在 dev_festival。**W4 开卖前必须把 dev_festival 推完整条链**，否则玩家买到老价格老内容。
3. **dev_festival→qa 回流预告两处同格双改真冲突**（均取 dev_festival 值）：
   - `ConstCfg.MainPackSpecial`：qa `...|10028|19242` vs df `...|10028|19242|19243`，base `...|10028`
   - 上面 finding 5 的 Text 键序格

## 5. 复现/接管入口

```bash
# 一次性把本报告的横切结论跑出来（工具已固化）
python "C:/ADHD_agent/KB/方法论/tools/x3_actv_crosscut.py" sched-crosscut      # finding 4
python "C:/ADHD_agent/KB/方法论/tools/x3_actv_crosscut.py" type-census 87       # finding 3
python "C:/ADHD_agent/KB/方法论/tools/x3_actv_crosscut.py" transpose ActvOnline__ActvOnline 106106,106107,101349,101835,101030
python "C:/ADHD_agent/KB/方法论/tools/x3_actv_crosscut.py" cellconflict tsv/ConstConfig__ConstCfg.tsv MainPackSpecial origin/qa origin/dev_festival <base-sha>   # 流程项 3
```
方法论（为什么这么查）→ memory `x3-config-sibling-row-review` 第 1/4/8/9/10 条、`x3-config-static-check-gotchas`。
