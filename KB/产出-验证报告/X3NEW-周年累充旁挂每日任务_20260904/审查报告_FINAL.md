# 审查报告 · 26周年庆「每日豪礼」旁挂累充（`af5dfaab`）

**日期**：2026-09-04 ｜ **分支**：`feature/anniv-all-embedded-20260904`（基线 `origin/master` = `bd682304`）
**改动**：`tsv/ActvOnline__ActvEmbeddedTask.tsv` +2 行，无其它文件。

```
2	1	100601	103903	0	1     # 周年累充  <- 每日豪礼(W1-W2)
3	1	100604	103904	0	1     # 罗盘累充  <- 每日豪礼(罗盘)
```
（第 1 行 `100602 <- 103902` 为 master 存量）

## 1. 结论

**机械层面全绿，可以推**；但有 2 个必须回头确认的项（第 3 节），其中第 1 项是**分支名 `all-embedded` 与实际 3/4 覆盖不符**。

## 2. 已验证通过

| 检查 | 结果 |
|---|---|
| 导表终审 `Tools/table_exporter/ExportTable.py` | exit 0，`ActvEmbeddedTask` 读到 3 行，`Utils.depend_checks()` 无报错 |
| 引用存在性 + 类型 | 宿主 100601/100604 = `ActvType=5`（累充）；旁挂 103903/103904 = `ActvType=39`（任务）；与存量第 1 行同型 |
| 主键 / 字段同构 | ID 1/2/3 唯一；新行与存量行逐字段同构（`IsOn=1 / SortOrder=0 / HideChildEntry=1`） |
| 同 hub | 100601+103903 同在 group 148（周年狂欢）；100604+103904 同在 group 147（周年巡航） |
| 窗口对齐（可证的那对） | `ActvGroupSchedule` 10728/10734 均为 `main=102806, start=4d, durType=1, dur=10d` → 100604↔103904 完全同窗 |
| 奖励与宿主主题自洽 | 103903→Reward 15720003→**1226 周年庆典钥匙**（宿主周年累充 TopResource=1226）；103904→15720004→**1057 航海罗盘**（宿主罗盘累充 TopResource=1226\|1057）；任务内容行 `ActvKvkTask` Group 3903/3904 齐全 |

## 3. 未闭环项（交接给下一手）

### 🟡 F1 — 4 条「每日豪礼」只挂了 3 条，`103905`（弹珠）漏挂
根因：它的宿主 **`101039` 弹弹乐累充只存在于 `origin/dev_festival`**，master/dev/qa 都没有。
- **现状**：master 上 103905 是**无宿主的独立「每日豪礼」页签**（group 148，随 `101030` 庆典弹弹乐 开关，schedule `10735 = main=101030 / 0 / type2`）。同 hub 的 103902/103903 这次都被隐藏了，只剩它露着 —— **三隐一露的不对称本身就是漏改信号**。
- **触发条件**：`101039` 一旦从 dev_festival 同步上来，**必须同步补第 4 行** `4	1	101039	103905	0	1`，否则 group 148 会同时出现「弹弹乐累充」和一个独立「每日豪礼」两个入口。
- **佐证**：dev_festival 上 101039（schedule 10729）与 103905（10735）本来就是 `main=101030 / 0 / type2` 的完全同窗对，宿主/旁挂意图明确。
- **待答**：本次是有意只做 3 条（等 101039 同步），还是漏了？

### 🟡 F2 — `100601↔103903`、`100602↔103902` 的窗口只能靠 iGame 提单，配置层查不到
这两对在 `ActvGroupSchedule` 里**都没有行**（对比 100604/103904 有精确对齐的 10728/10734）。
**`HideChildEntry=1` 隐藏独立入口后，宿主页签是旁挂的唯一入口**：
- 旁挂窗口比宿主长 → 宿主关闭后任务永远领不到；
- 比宿主短 → 宿主开着却看不到任务。

备注写的是 103903 = W1-W2 随周年累充、103902 = W3-W4 随寻宝累充。**需回 iGame 把 100601/103903/100602/103902 四张单的起止时间逐一对齐**。（103904 那对无此风险。）

### 🔵 F3 — 分支落位（流程）
改动做在 **master 基线**的 feature 分支上；`origin/dev`、`origin/qa` 目前只有第 1 行，`origin/dev_festival` **连这张表都不存在**。
- 开 MR 按 CLAUDE.md **必须显式指定 `target_branch`**；
- 若走 master hotfix，记得回流 `master→qa→dev`，否则下次从 dev 推版会把这两行盖掉。

## 4. 已排除的误报（别重复查）

| 看着像 bug | 实际 |
|---|---|
| `100604` 的 `ActvName` 中文格写「周年累充」而非「罗盘累充」，`ContentID=603` 而非 604 | 2026-08-28 建这行时的克隆残留，本次未动（详见 memory `x3-config-sibling-row-review` 第 4 条） |
| `103904` 的 `TopResource` 只有 1057，宿主是 `1226\|1057` | TopResource 是展示列，且该旁挂只发 1057，合理 |
| 三条子活动都叫「每日豪礼」（同 hub 同名） | X3 惯例；且 103902/103903 已 `HideChildEntry=1`，不会同屏 |
| `103901 每日航迹` 也是 ActvType=39 却没挂 | 赛季通用日常任务，与周年庆无关（工具里标记为「·弱信号」） |

## 5. 复现命令

```bash
# ① 旁挂四查（配对/同hub/窗口/批次完整性）—— F1、F2 都由它自动报出
python "C:/ADHD_agent/KB/方法论/tools/x3_actv_crosscut.py" embedded-audit

# ② 导表终审（唯一权威闸门；注意 __main__ 里硬编码相对路径，cwd 必须在 exporter 目录）
cd Tools/table_exporter && python ExportTable.py        # exit 0 = 过

# ③ 分支落位矩阵
for br in origin/dev origin/dev_festival origin/qa origin/master HEAD; do
  echo "== $br"; git show $br:tsv/ActvOnline__ActvEmbeddedTask.tsv 2>/dev/null | tail -n +7
  git show $br:tsv/ActvOnline__ActvOnline.tsv 2>/dev/null | awk -F'\t' '$1=="101039"{print "  101039 在"}'
done
```

> ⚠️ 两个坑：
> 1. `python scripts/pre_push_check.py --dry-run` 在**未 push 过的新分支**上报
>    `ERROR dry-run: 解析 ref 失败 local=HEAD remote=origin/<branch>` —— 不是校验失败，是没 upstream。
>    **它吃位置参数**，显式给基线即可跑到真校验：`--dry-run HEAD origin/master`。
> 2. 直跑 `ExportTable.py` 的 **cwd 必须在 `Tools/table_exporter/`**（`__main__` 硬编码 `../../tsv`）；
>    在仓库根跑会打印「源文件夹不存在，退出」**但仍 exit 0**（假绿）。
>    判绿要看日志里有「转换合并…后 有N行数据」+ 末尾 `protoc 编译成功`。
