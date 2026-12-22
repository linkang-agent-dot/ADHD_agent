# 审查报告 · 26周年庆 弹弹乐累计奖励插入 80000 档、黑帆航迹挪档（`9314c581`）

**日期**：2026-09-07 ｜ **分支**：`feature/anniv-marble-rank-20260907`（基线 `origin/dev_festival` = `656d8fd1`，上一条弹珠 commit 已在基线内，不重审）
**改动**：2 个 tsv、4 行。

```
ActvMarble 8501.TaskTargets  11 档 → 12 档：在 60000 与 100000 之间插入 80000
ActvMarbleReward 85014：
  - 8501413  idx7  15170 黑帆航迹 x1  Order 7      （删）
  + 8501414  idx9  15170 黑帆航迹 x1  Order 11     （新，落在 80000 档）
  ~ 8501411  idx9→idx10  52003 万能传奇信物 x15  Order 11→12
  ~ 8501412  idx10→idx11 52003 万能传奇信物 x19  Order 12→13
```

## 1. 结论

**配置自洽、导表与静态校验全绿。** 审查进行中（15:08）另一会话已把 `9314c581` 连同后续 `d0a389f1`（Item 1231 宝箱图标改指周年专属 DK）推进到 `origin/dev_festival`，本报告结论对已合入状态仍成立。唯一实质风险是**条件性 P0**：这条改动不能热更到已开且有玩家进度的 `101030` 活动实例上（第 3 节 F1）。另有 1 个数值确认项（F2）。

## 2. 已验证通过

| 检查 | 结果 |
|---|---|
| 数据自洽 | TaskTargets 12 档严格递增；85014 组 idx0~11 每档都有奖励行；主键唯一；Order 1~13 唯一（顺手修掉了上一条 commit 里 8501413 与 8501409 撞 Order=7） |
| 导表终审 `ExportTable.py`（对 HEAD 重跑） | exit 0、零 Exception、471 个 .bytes、`AllTableDataMd5.txt` 生成；`ActvMarbleData.py` 已是 12 档，`8501414` 在 idx9 |
| `pre_push_check.py --dry-run HEAD origin/dev_festival` | 本地 2 tsv 改动、无配置冲突、i18n 增量通过（默认不带基线会因分支未 push 解析失败，是脚本行为） |
| 客户端 UI 容量 | `UIActvMarble.RefreshTaskRewardItems` 按 tierCount 动态克隆刻度项，无固定上限；每档展示件取该 Index 第一行，idx9 只有一行 → 展示航迹无歧义 |
| 跨分支 | dev / qa / master 该表仍是 11 档且 `ServerRank=2009` 未清空 → 整条弹珠改动只在节日线；TaskTargets 这一格两侧不双改，tsv3way 可直接取本侧 |
| i18n | Text 表无写死档数的文案 |

## 3. 未闭环项（交接给下一手）

### 🔴 F1（条件性）— 中插一档 = 下标漂移，已开活动实例上不能热更
服务端 `ActivityMeta.Marble.cs SettleMarbleTask` 用 `marbleData.taskRewardIdx` **下标指针** while 推进（`Idx++`），进度不按已领阈值判重；客户端也按 `taskRewardIdx` 画已领标记。
- 已到 idx10（原 100000 档）的玩家：**永远拿不到航迹**，且新 idx10 仍是 100000 → **再发一次 52003×15**
- 已到 idx11 的玩家：140000 档的 52003×19 **再发一次**
- 活动未部署 / 新实例：无风险。线上已开：只能末尾追加档，或换奖不动阈值。
- **待答**：`101030` 现在是否已在任何非测试环境部署并有进度？（tsv 层查不到排期，要看 iGame 提单）

### 🟡 F2 — 航迹确定性获取门槛翻倍（数值确认）
按上一条 commit 自己的口径（82.3 币/颗、2.51 颗/$）：41000 币 ≈ $198 → 80000 币 ≈ $387。确认是有意为之。

## 4. 已排除的误报（别重复查）

- `temp_review_gate/` 里的现成导表证据是**假绿**：导表 14:31、commit 14:56，产物仍是旧 11 档 → 对 HEAD 重跑后才拿到真证据（第 2 节）。
- `40000/41000` 相邻两档（差 1000）是 `ce02d583` 存量，不是本次引入；本次只是把 41000 档退回纯宝箱 ×2。
- 审查期间 `tsv/Item__Item.tsv` 一度出现别会话写入的未提交改动（1231 宝箱图标 DK 换名 `DK_icon_global_marble_chest`），与本 commit 无关，未触碰，后已自行消失。

## 5. 复现命令

```bash
# ① 下标漂移表（F1 由它自动报出）。基线/目标给 SHA：dev_festival 已含本 commit，再拿它当 base 会显示"未改动"
PYTHONUTF8=1 python "C:/ADHD_agent/KB/方法论/tools/x3_actv_crosscut.py" tier-insert-audit tsv/ActvMarble__ActvMarble.tsv 8501 TaskTargets 656d8fd1 9314c581 tsv/ActvMarble__ActvMarbleReward.tsv 85014
# ② 导表证据新鲜度（判 temp_review_gate 假绿；产物 mtime 早于 commit 时间 = STALE）
PYTHONUTF8=1 python "C:/ADHD_agent/KB/方法论/tools/x3_actv_crosscut.py" export-fresh temp_dev 9314c581
# ③ 导表终审（cwd 必须在 exporter 目录）
cd Tools/table_exporter && python ExportTable.py; grep -o "'TaskTargets': \[[^]]*\]" ../../temp_dev/data/ActvMarbleData.py
# ④ 静态自检（未 push 分支要显式给基线）
python scripts/pre_push_check.py --dry-run HEAD origin/dev_festival
# ⑤ 服务端进度存法（判 F1 是否成立）
grep -n "taskRewardIdx" <server>/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.Marble.cs
```
