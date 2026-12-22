# Activity DK 正交并集合并（2026-11-06）

接手者最需要确认：老虎机 v5 与最新节日活动的 DK 和资源链均保留，两张表可以交主线程暂存。

## 结论与范围

已写回 `D:/X3Worktrees/bf-slot-df-b776-20261105` 的两文件，未执行 git add / commit / push：

- `client/Assets/Editor/Config/DisplayKey/Display_Activity.asset`
- `client/Assets/Res/Config/DisplayKey/Path_Activity.asset`

| 记录数量 | Display | Path |
|---|---:|---:|
| BASE | 2103 | 2103 |
| OURS（老虎机 v5） | 2115 | 2115 |
| THEIRS（最新 dev_festival） | 2111 | 2111 |
| 融合结果 | 2123 | 2123 |

固定版本：BASE `b776a1d4c8492dfc9d1315beaa7ed32cfc23c87e`；OURS `19b150d0ac6fde28247d39da8c4895d80497da9e`（linkang，X3NEW-3791 接手 v5）；THEIRS `3cc61def0df120be16d53b48fe50c54344d50e94`（zhangli，X3NEW-3735 黑五特惠导表补齐）。未引用移动的 origin。

## 决策及保留内容

两侧相对 BASE 都只有新增，未改、未删既有 key；新增成员无重叠，按 `x3_skill_conflict §0` 融合。保留 OURS 的完整记录顺序，再附 THEIRS 独有记录；Path 的 keys 与 values 同序生成。没有整侧覆盖，也没有重跑 Unity Save / Generate Code。

- OURS 12 条：`slot_bg_celeste`、`slot_symbol_celeste_{moonsigil,medal,medalbox}`，以及旧机器 `slot_{machine,button_bar,button_round,button_small,title,result_tray,shop,close}`；以上裸 key 均带 `img_Activity_` 前缀。
- THEIRS 8 条：`img_Activity_bf_special_chest_{siren,hero,ship}_tier{2,3}` 六条、`img_Activity_bf_special_title_plate`、`img_Activity_ServerRechargeBargain_BlackFriday_icon_v1`。
- 2103 条既有完整记录原样保留；保留历史 `exportCode` 缺省和原始 YAML 字段写法。其它类别的星璃币、勋章、宝箱未触碰。

## 验证及边界

1. 全量解析三方完整记录；每侧逐 key 比较最终记录内容，双方新增和既有值全部守恒。没有同 key 不同 GUID / objPath 的待裁决项。
2. 2123 个 key 唯一；Path `keys[i] == values[i].key` 逐位成立；Display 加 `DK_` 后与 Path 集合完全一致，无孤儿。
3. 20 条新增 DK 均按固定 SHA 的 Git 对象核对 `Display.guid → Path.objPath → 资源.meta.guid`，全部通过。原 LFS 指针原文和对象 ID / 大小保存在 JSON；未因稀疏工作树本地缺文件判缺资源，未下载或覆盖 LFS 资源。
4. 官方命令：`python .agents/skills/displaykey/scripts/check_dk_integrity.py --client D:/X3Worktrees/bf-slot-df-b776-20261105/client`，cwd 为本 WT，exit **0**，BLOCKING **0**，WARN **2**。警告属于其它类别：Path_Item 五个既有孤儿，以及十二条其它 const 缺失。稀疏检出没有 `tableResInfo.txt`，D 维检查跳过；不把此结果声称为完整仓库全部维度验收。
5. 原始 `git diff --check` 报七行继承自 THEIRS 的 `desc: ` 尾空格；为保留 Unity 原始序列化不作无关格式修改。忽略行尾空白规则的 `git -c core.whitespace=-blank-at-eol diff --check -- <两文件>` 已 exit **0**。独立 `verify_merge_result.py` 对当前 SHA、写前快照 SHA、三方快照、全部成员值、Path 逐位关系和冲突标记作新鲜校验，已 exit **0**。

未运行编译、Unity 实机或全仓提交门禁；其余合并冲突由主线程处理。当前 git index 仍可能显示 U，直到主线程暂存完成。

## 可接管产物

- `merge_result.json`：FINAL；三方 SHA、写前/写后 SHA256、完整 key 原文与字段、逐 key 决策、20 条资源链证据。
- `snapshots/*_write_before.asset`：FINAL；写前含冲突标记的原文件，不覆盖。
- `snapshots/*_{base,ours,theirs}.asset`：FINAL；固定版本完整快照。
- `check_dk_integrity.log`、`verification.json`：FINAL；官方门禁和独立只读复验结果。
- `merge_preview.json`：预检记录；正式结果以 `merge_result.json` 为准。
- `merge_activity_dk.py`：复用三方完整记录解析、冲突拒绝、资源对象核验和安全写前检查工具；默认仅预检，`--apply` 才改两表；本次已执行，禁止重跑 apply 覆盖现场。
- `verify_merge_result.py`：可直接重跑的只读验收；后续主线程若修改任一表，SHA 不匹配会明确失败，需更新验收。

主线程下一步：复核报告后统一 git add 两表，继续解决其余冲突；合并收口时再跑完整暂存快照门禁。不要把本报告解释为已提交或已推送。
