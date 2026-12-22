---
name: x3-config-merge
description: >-
  X3 配置仓（C:\x3-project\gdconfig\tsv\）分支互合 / 发版合并 / tsv 冲突处理 / 合后丢行审计的唯一入口。
  触发词：X3配置合并、合并配置仓、dev↔dev_festival 互合、dev合到节日、节日合回dev、发版合并、
  回流、反向合并、合 qa/master、解决 tsv 冲突、.merge_conflicts_pending.json、bulk_row_delete、
  合并把配置冲了吗、丢行审计、值级审计、串列、撞号、合并后 Reward 报 ID 不连续 / DisplayOrder 重复、
  合完 i18n key 没了、合并后导表挂了。
  边界：从「要合两个分支」开始，到「审计全绿 + 本地 ExportTable exit0 + 合并提交在本地就绪」结束，
  之后推分支 / 开 MR / jolt 交给 x3-config-mr；改单个字段、导表走 x3-config-export。
---

# X3 配置合并（x3-config-merge）

**起点**：要把分支 SRC 合进 TGT（回合、发版、或 MR 冲突需要把 target 合进 source）。
**终点**：本地有一个 2-parent 合并提交，四层审计全绿，本地导表 exit0，然后交给 `x3-config-mr`。

> 流程正文以官方文档为准：`C:\x3-project\gdconfig\scripts\x3_skill_merge.md`（合并流程）+
> `x3_skill_conflict.md`（冲突裁决，**有冲突就从文件开头整份读，从 §0 读起**）。本 skill 只补
> 本机实操路径、审计工具、踩过的坑，不复制正文。
> ⛔ 老仓 `C:\x3\gdconfig` 和 `gdcfg-*` worktree 禁读禁写。☠ `C:\x3-project\gdconfig\` 下有老仓嵌套的
> `.git` 文件（指向 `.git/modules/gdconfig`）⇒ **任何 git 命令都不能 `git -C …\gdconfig`**，一律在
> `C:\x3-project` 或它根下建的 worktree 里跑，路径带 `gdconfig/` 前缀。

## 适用 / 不适用

| 场景 | 归属 |
|---|---|
| dev ↔ dev_festival / qa / master 整支互合（回合、发版） | ✅ 本 skill |
| 合并中 tsv 冲突、pending 裁决、Reward 整组重写 | ✅ 本 skill |
| 「这次合并把我的配置冲了吗」事后审计（给出合并提交号即可） | ✅ 本 skill 步骤 4 |
| MR 报 `cannot_be_merged`，要「把 target 合进 source」 | ✅ 本 skill 做合并 → 推送/改 MR 交 `x3-config-mr` |
| 开 MR、推分支、单条改动搬到另一支（`x3_row_sync_branch.py`）、jolt | ❌ `x3-config-mr` |
| 改某字段 / 屏蔽礼包 / 导表触发 | ❌ `x3-config-export` |
| 客户端代码 / prefab / `.bytes` 冲突 | ❌ x3-project 仓内 `git-smart-merge`（场景 A）；本 skill 只记它们该怎么「不碰」 |

## 变量约定（Git Bash）

```bash
R=/c/x3-project                          # 主仓 = 真源
WT=/c/x3p-wt-merge-<短名>                # 本次合并用的 sparse worktree（步骤 2 建）
T=/c/ADHD_agent/KB/方法论/tools            # KB 工具目录
SK=/c/Users/linkang/.claude/skills/x3-config-merge
SRC=<被合入分支>  TGT=<目标分支>
export PYTHONIOENCODING=utf-8            # 本机控制台 GBK，工具打 emoji 会崩
```

## 开工前三道门（任何一道不过 = 不开合）

**门① merge driver 已注册且对 tsv 生效**（没有它 git 会按行合并，同行不同 cell 的改动会被悄悄丢掉）
```bash
git -C $R config --get merge.tsv3way.driver
#   期望: python gdconfig/scripts/tsv_merge_pro.py %O %A %B %A %P    （必须带 gdconfig/ 前缀）
git -C $R check-attr merge -- gdconfig/tsv/Reward__Reward.tsv       # 期望: merge: tsv3way
```
- 空 → CLAUDE.md 让你跑 `python scripts\install_hooks.py`（x3-project 里是 `gdconfig/scripts/install_hooks.py`）。
  ☠ **先查 `test -e $R/gdconfig/.git`**：存在时脚本把 gdconfig 当成独立仓，driver 会写进老仓的 config（不带前缀），
  主仓仍为空。这时别跑，改用脚本 monorepo 分支里等价的三条命令写主仓，写完复验上面两条：
  `git -C $R config merge.tsv3way.name "X3 tsv 3-way merge driver (cell level)"`、
  `git -C $R config merge.tsv3way.driver "python gdconfig/scripts/tsv_merge_pro.py %O %A %B %A %P"`、
  `git -C $R config merge.tsv3way.recursive binary`。（worktree 与主仓共享 config，主仓配好就够）

**门② 禁止成批选一侧** —— 下面这些在 tsv 上一律不用：`git checkout --ours/--theirs <tsv>`、`git merge -X ours/theirs`、
`-s ours`、「保留 festival 侧 / dev 侧」这类批量脚本，以及把 `git checkout <分支> -- <tsv>` 当最终结果。
driver 返回冲突时文件里**没有 `<<<<<<<`**，工作区里的版本已经带着对侧所有没冲突的改动，整文件覆盖会把这些一起丢掉。
唯一例外 = 「取一侧为底 + 把对侧 delta 逐条套回 + 审计证明零丢」（官方五.3 损坏修复、memory ⑨/⑱ 的做法），不是选边。

**门③ 发版方向（→ dev / qa / master）只走真合并**：`git merge --no-ff`，出 2-parent 合并提交。
禁 fast-forward、rebase、cherry-pick、squash 把节日线性历史推进 dev（会绕过 driver 和审计，把 dev 上的修复悄悄冲回旧值，§⑮）。
审计（步骤 4 的 L1）+ 本地 `ExportTable.py` exit0 做完**再 commit**。

**门⓪ 仓对不对**：`git -C $WT remote -v | head -1` 必须是 `x3/x3-project`，出现 `x3/gdconfig` = 建错仓，停。

## 步骤

### 1. 判方向（先 fetch，再算分叉）
```bash
git -C $R fetch origin
git -C $R rev-list --left-right --count origin/$TGT...origin/$SRC      # 左=TGT 独有，右=SRC 独有
git -C $R merge-base --is-ancestor origin/$TGT origin/$SRC && echo "TGT 已全在 SRC 里，反向回流可跳过"
```
| 用户说 | 判为 | 做法（官方一节「X3 标准链路」表） |
|---|---|---|
| dev → dev_festival、master → dev（往下游） | 回合 | 直接一次 SRC→TGT，不经中间分支 |
| dev_festival → dev、→ qa、→ master（往上游） | 发版 | 先反向 TGT→SRC 一次、审计全绿，再正向 SRC→TGT；`is-ancestor` 已真或用户说「不用回流」才跳过 |
| 一句话列了多个目标 | 多条独立合并 | 逐条做，禁折叠成一条链；用户说「依次」才逐级 |
| MR `cannot_be_merged` | target 合进 source | SRC=目标分支、TGT=MR 的 source 分支 |

判据：数字必须是 fetch 之后的（09-15 用 pull 前的 344 判方向，白合一轮）。用户说「dev」时确认是字面 dev 还是当期节日线。

### 2. 起合并（在 sparse worktree 里，不动主仓工作区）
```bash
cd $R && git worktree add --no-checkout -b merge/$SRC-into-$TGT-$(date +%m%d) $WT origin/$TGT
cd $WT && git sparse-checkout init --cone
git sparse-checkout set .githooks gdconfig/tsv gdconfig/Tools gdconfig/data gdconfig/scripts && git checkout
git checkout -- .githooks 2>/dev/null; git clean -fdq .githooks   # git-lfs 建 worktree 会覆盖受版控 hook，先还原
test -f gdconfig/scripts/tsv_merge_pro.py && git check-attr merge -- gdconfig/tsv/Reward__Reward.tsv
git merge --no-ff --no-commit origin/$SRC 2>&1 | tee <scratchpad>/merge.log    # 用 run_in_background，前台必超时
BASE=$(git merge-base HEAD MERGE_HEAD)
```
- ☠ sparse **必须含 `.githooks`**：没有它 post-commit 丢改动告警和 pre-push 硬拦全部静默不跑（2026-10-08 回合分支就这样把 dev 上游缺失引用推上去了，事后 `pre_push_check.py --dry-run` 才发现会被拦）。
- ☠ **用 `--no-cone`（非 cone）稀疏时，`/.gitattributes` 和 `/gdconfig/.gitattributes` 不会自动检出** ⇒ git 读不到 `merge=tsv3way`，driver 一次不调、tsv 里出现 `<<<<<<<`（`check-attr` 照样显示 tsv3way，是假绿）。2026-10-09 实撞。判据=合并日志里有 `[tsv_merge_pro]` 行；补救=`merge --abort` → 往 `info/sparse-checkout` 写这两行 → `sparse-checkout reapply` → 重合。Git Bash 下 `sparse-checkout add /.gitattributes` 会被路径转换成 `C:/Program Files/Git/...`，要 `MSYS_NO_PATHCONV=1` 或直接改文件。cone 模式自动含这两份。
- 判据：sparse 集合**必须含 `gdconfig/scripts`**（driver 脚本要在盘上，缺了 driver 执行失败，文件保持我方版本）；
  要跑导表还必须含 `Tools` + `data`（缺 `data` 报 `未知字段类型 'CExpression'`，别去改表头）。
- 看 `merge.log`：每张表一行 `[tsv_merge_pro] …`。出现 `SyntaxError` 指向 `tsv_merge_pro.py` = driver 脚本自身有冲突 →
  `git merge --abort`，按官方一节「Merge Driver 自身冲突的处理」先修 driver 再重合。
- `git diff --name-only --diff-filter=U | grep -v '^gdconfig/'` 非空 = 有客户端侧冲突：导表产物
  （`ProtoGen/*.bytes`、`AllTableDataMd5.txt`、`CfgProtos/*.cs`、`VersionControl.cs`）不手合，取目标侧占位、合入后由 CI 重导；
  `Display_*.asset`/`Path_*.asset` 取并集；其余代码冲突交 `git-smart-merge`。

### 3. 冲突分类与处理
```bash
git diff --name-only --diff-filter=U -- gdconfig/tsv
cat gdconfig/scripts/.merge_conflicts_pending.json
```
先整份读 `x3_skill_conflict.md`，对每条冲突先做 **§0 意图正交性判决**（两边改的是不是同一个维度的同一个成员）：
不同维度 / 不同成员 → 合并两边的改动；真互斥才进 8 优先级；**禁止开口就问用户「保留哪套」**。
改之前先按官方五节格式输出决策表（位置 / base·local·remote / 决策 / 规则）。

| 表 / 冲突 | 做法 | 判据 |
|---|---|---|
| `Reward__Reward.tsv`（**有没有冲突都跑**） | 先报告：`python $T/x3_merge_reward_group_resolve.py --repo $WT --file gdconfig/tsv/Reward__Reward.tsv --base $BASE --ours HEAD --theirs MERGE_HEAD`，看完再加 `--apply` | 按 RewardID 整组裁决；「需人工」组=两边都改，逐组过 §0。☠ `--apply` 按三个 rev 重写整张表，**先跑它，再做其它手工改动** |
| `Text__Text.tsv` 的 `i18n_*` 4 类 | 官方三.0.a；col0 按 `\|` 拆成单 key 再比；`i18n_bulk_key_delete` 多是打包行被拆开的假阳性，逐 key 查三方在不在 | `python gdconfig/scripts/i18n_check.py override` 空覆盖 = 0 |
| `cell_conflict` | 三.1.0 前置①：拉 BASE 三方比，一侧==BASE 就取另一侧；两侧都变了才进 8 优先级 | 走到优先级 8 才问人，并写明为什么不能合并两边 |
| `row_add_conflict` | 四.0 让号：两侧业务主键不同 + 撞号 ID 在其它表 `git grep` 零引用 + 新号在 dev/dev_festival/qa/master 四支都空 | 旧号行与新号行除 col0 外逐字节一致 |
| 删行 vs 改行 | 先比两侧 col2 名字，确认是不是同一个业务对象（⑪：同一 ID 两条线常是两个活动），线上在用的那侧不删 | 能说出删除意图来自谁、哪个 commit |
| `column_*` / `metadata_cell_conflict` | 零.5 / 三.2 / 三.3：新列按 ID 从 MERGE_HEAD 回填；跟随删列会丢非空数据时**必须用户确认**；表头改动单侧也写进合并总结 | 每列非空数 ≥ max(两父) |
| `content_loss/excess_detected`、`reward_col0_drift_blocked` | 零.4：先补齐/去重到守恒，再谈取舍 | 同 RewardID 行数 == 目标行集 |
| `ConstConfig__ConstCfg.tsv` | 相对目标分支新增的 key 全挪到末尾，只调行序不改 cell；跑官方「硬约束」节两条验收 | 编号被改动 0、丢失字段 0 |
| ActvOnline 累充白名单等「ID 列表」列 | 不能取并集：`结果 = (对侧列表 − 本侧相对 BASE 删掉的) + 本侧相对 BASE 新增的` | ExportTable 不报 `depend_keys … not existed` |

落盘：直接改工作区 tsv（跨行 cell 用 csv-aware 解析、回写原始字节，别经 `csv.writer` 整表重写）→ `git add <具体文件>`；
**禁 `git add -A`**（sparse 会把 `.githooks/*` 显示成已改，还会把临时 message 文件带进去）。

### 4. 四层审计（每层：一条命令 + 判据 + 绿灯）
准备：无。KB 原工具 2026-09-23 已默认切 x3-project（`--repo` 认仓根/worktree 根，表路径 `gdconfig/tsv/`，拒绝老仓），直接用 `$T/` 下原件。
lossaudit 找不到 `gdconfig/tsv/` 改动会**非零退出**（2=两侧没改配置，3=路径前缀不匹配），不再假绿。明细见 `references/tools.md`。

| 层 | 何时 | 命令（cwd=$WT） | 绿灯 | 红了怎么判 |
|---|---|---|---|---|
| L1 丢行 | commit **前**（审工作区） | `python $T/x3_merge_lossaudit.py $BASE HEAD MERGE_HEAD --repo $WT` | 末行「通过，零丢行（N 张表）」且 N = 两侧改过的 tsv 数 | 让号 / 对侧有意删 / 跨行 cell 续行是三类假阳性（references/tools.md）；「没落进结果但整组没消失」= 缝合怪组，回步骤 3 跑 reward_group_resolve |
| L2 值级 | commit 后，`MC=$(git rev-parse HEAD)` | `python $T/x3_merge_valueaudit.py $MC --repo $WT` | 「✅ 值级审计通过」，且回显的 `表数=` > 0、提交日期/作者是你这笔 | 结果 == 某一侧 = 正常选边，核作者和 commit 意图；「变成第三值」→ 去 L3 |
| L3 串列 | commit 后 | `python $T/x3_merge_serial_scan.py $MC^1 $MC^2 $MC --repo $WT --table gdconfig/tsv/Reward__Reward.tsv`（其它表换 `--table`/`--key-cols`） | 「串列…: 0 处」+「✅ 零串列」 | 手工改回 + 单独提交；**禁用重新合并修**（合并基点已前移，再合会把错值当有意改动扩散到对侧） |
| L4 撞号 | commit 后 | `python $T/x3_merge_id_collide.py $(date +%F) HEAD --repo $WT`，再在输出里找 `$MC` 前 8 位 | 输出没有以你这笔 sha 开头的 🔴 行 | 默认只扫 Pack 家族（`--family Reward` 等换表族）；撞号 = 两侧各建同 ID 不同内容，按四.0 让号 |

补充检查（L1 的盲区，缺了会漏真事故；cwd 同为 $WT）：
- **i18n key**：`python $T/x3_i18n_key_diff.py $MC^1 $MC --repo $WT` 与 `… $MC^2 $MC …`：「$MC^1 有而 $MC 缺」必须能一条条解释成对侧有意删除。
- **Reward 组内行数**：任何 `merged[组] < 我方[组]` 的组要人工过（overwrite_audit「第二个盲区」，6 行砍到 1 行 L1 不报）。
- **官方静态校验**：`python gdconfig/scripts/pre_push_check.py --dry-run $MC origin/$TGT`（cwd=$WT）。硬拦截 = 0；
  `schema_change`/`column_value_loss`/`tsv_structure_damage` 软告警逐条做三方对照解释。
- **相对目标分支对账**：`git diff --numstat origin/$TGT $MC -- gdconfig/tsv` 每个文件都要认得；行号平移造成的大 diff 用
  `python $T/x3_tsv_content_diff.py gdconfig/tsv/<表> origin/$TGT $MC` 看真内容差。
- **目标侧未改行逐字节终检**：`python $T/x3_merge_untouched_rows_check.py --repo $WT --base $BASE --ours <我方合并前提交> --target origin/$TGT --rev HEAD` → 「真变 0」；`PAD-ONLY`=driver 给短行补了尾部空列（10-09 RuleTips 实证），`--fix-pad` 还原后单独提交。`git diff origin/$TGT $MC` 里成片 -/+ 多是行序挪动，以本工具为准。
- **客户端侧**（x3-project 合并连代码一起合）：`python $T/x3_merge_asset_loss_check.py $MC` →「✅ 没有被吞的内容」且无「零内容合并」。

### 5. 本地导表（commit 前）
```bash
cd $WT && git status --porcelain > <scratchpad>/pre_export.txt
cd $WT/gdconfig/Tools/table_exporter && python ExportTable.py > <scratchpad>/export.log 2>&1; echo "exit=$?"
grep -E "protoc 编译成功|generate localization bytes success|MD5 values generated" <scratchpad>/export.log || true
```
- 绿灯 = `exit=0` + 三行签名都在 + 日志零 `Exception`/`Traceback`。别写成 `| tail; echo $?`（取到的是 tail 的退出码），也别让裸 `grep -c` 收尾（没匹配返回 1，看着像导表失败）。
- 常见挂法：`rewardID:X ID不连续`（组被拆散/缝合）、`DisplayOrder 重复`、`depend_keys … not existed`（白名单取了并集或引用没跟上换号）。
- 导表后再 `git status --porcelain` 与 `pre_export.txt` 比，**新冒出来的生成文件全部还原，不进合并提交**。

### 6. 提交 → 跑 L2~L4 → 交接
```bash
git commit -F <scratchpad>/merge_msg.txt     # UTF-8 文件，格式按官方六节（冲突清单 + 每条决策依据）；Windows 禁 -m 中文
```
L2~L4 和补充检查在这个本地提交上跑；要修就再改、重跑 L1 + 导表 + 全部审计（没推送前 `--amend` 可以）。
全绿后把「分支名 + 合并 sha + 审计摘要」交给 `x3-config-mr`。交接要求：
MR 合入方式必须保留合并提交（禁 squash / fast-forward）；合入后核 `git -C $R log --first-parent origin/$TGT -3 --format='%h %p %s'`，该条应有两个父。
**用完别留 worktree**：`git -C $R worktree remove $WT`（分支和提交保留）。

- **稀疏 worktree 的 DK 提交闸静默跳过（2026-11-10 钓鱼合 !5194 实证）**：sparse 不含 `.agents/` 时 commit 钩子只打「本闸未运行：check_dk_integrity.py 缺失」照样提交 ⇒ 用主仓脚本补跑：`cd C:/x3-project && python .agents/skills/displaykey/scripts/check_dk_integrity.py --ref <合并sha> --base origin/<目标分支>`，看「BLOCKING(增量)」=0。
- **稀疏 worktree 两个假失败（2026-10-22 黑五回合实证）**：①本地导表纪念卡校验要 `client/Assets/Editor/Config/DisplayKey/` 下 Display_Memory **和** Display_Video 同时在盘，缺一个就回退读主仓 client，报「MemorialCard N … 不存在于 Display_Memory.asset」→ `sparse-checkout add client/Assets/Editor/Config/DisplayKey` + `X3_CLIENT_ROOT=<wt>/client`；②sparse 不含 `scripts/` 时 pre-commit 报「未找到 scripts/check_video_assets.py」，合并 commit 静默不落（HEAD 不动）→ 加 `scripts client/scripts` 再提交。

## ☠ 会静默丢数据的坑（每条一行，细节看指向的段落）
- **☠ 终检/审计的 `--target` 必须写合并时的固定 SHA，别写 `origin/<分支>`（2026-11-04 3735 实证）**：合完又 fetch 过，`origin/dev_festival_11` 前进了，`x3_merge_untouched_rows_check` 把目标分支**后来的新改动**报成「真变=合并回滚」，差点把别人的新提交手搬进来（已撤，改为正式再合并）。合并提交的第二父 `HEAD^2` 就是正确的 target。另：该工具不覆盖 i18n，Text 值级要另查。
- **Reward 改行/加行：`DisplayOrder` 列（表头定位）要跟着新行号走**（3735 例 DisplayOrder=ID），复制模板行会把它一起复制，导表报「DisplayOrder 重复」。
- **撞号裁决 = 谁后建谁改号，禁挪对侧的行**（哪怕 driver 提示换号）：先 `git log -S<ID>` 看两行首次提交时间/作者，后建的一方换号并改自己全部引用（BP/白名单/i18n/ItemObtain），提交信息写清「撞号：<ID> 属 <作者> 保留；本侧 旧→新」。2026-09-08 我把对侧船只战令 A 组 130070/71 挪到 130074/75，后续合并又把 BP 2272 引用回滚成旧号，A 组直接指向我的巡游礼包 → F:id_collision_yield_to_earlier

- **导表报「protoc 编译失败」但日志里没有任何 `.proto:行号` 报错 = 内存不足 protoc 被系统杀掉**（GenProto 用 os.system 起 protoc，报错直出控制台不进日志；2026-11-09 钓鱼回合实撞），别去改表/查 proto：空闲内存 ≥6G 再单独重跑，导表和 dotnet build 串行、build 加 `-m:1 -p:UseSharedCompilation=false`。
- **缝合怪组**：对侧整组重写并重编号，driver 不报冲突也会把两边的行拼进同一组 → Reward 无条件跑 reward_group_resolve（conflict_audit「⑯补二 坑1」）。
- **串列（第三值）**：一侧组头多/少一行占位，同号行在两边是不同业务行，driver 逐列各取一边，拼出三方都没有的值；L1 全绿（conflict_audit「⑰-b」）。
- **只审业务列会漏一半串列**：DropType/DropPara 被串成 `2/0` = 奖励永远发不出去；serial_scan 保持默认全列比（同上）。
- **串列/被吞 key 再合并修不了**：合并基点已前移，错值会被当成有意改动反向覆盖对侧 → 先手工改回单独提交（同上）。
- **`git stash pop` / cherry-pick / rebase 也走 driver**：报成功但吃掉 tsv 行（i18n 纯追加 45 行只进 1 行）→ 在途 tsv 先临时 commit 或另开 worktree；非走不可就 pop 后逐表 grep 自己的行 + numstat 对账（branch_strategy「stash pop」「i18n 纯新增行」两段）。
- **只撤一份副本**：同一个错提交常提了多份（dev + dev_festival），只修一支 = 下次合并重演 → 修回归先 `git log --all | grep <subject>` 找全副本（fix_regression_on_all_branches）。
- **lossaudit 全绿但组内少行 / cell 串值**：它只判「组在不在」，还豁免了对侧删除 → 补查组行数 + L2/L3（overwrite_audit「第二个盲区」）。
- **审计工具在 x3-project 假绿**（已修）：旧版 lossaudit 打印「两侧都没改 tsv/」exit0；2026-09-23 起原件改为非零退出。若再看到这句 = 工具被回退，先读源码。
- **旧同名分支回退目标分支新值**：合一条基线比目标旧的分支，没改过的表也被取成旧值，git 不报冲突 → 看 `diff --numstat origin/$TGT`（overwrite_audit「第四层 坑1」）。
- **driver「col0 漂移修复」撤掉你的整组重排**：合完组内 ID 又不连续 → 动过 Reward 行 ID 必重跑导表（overwrite_audit「col0 漂移修复」）。
- **换号后引用方被合回旧值**：Pack 换了号、BattlePassScore 引用又合回旧 ID，买到别人的礼包、导表不报（overwrite_audit「第四层：撞号自动换号之后」）。
- **i18n 旧基线快照**：MR 分支中途合过一次旧 Text 表，三点 diff 看着只改 7 行，真合会丢几百个 key → 补充检查的 i18n key diff（conflict_audit「⑱」）。
- **客户端零内容合并**：结果树 == 某个父的树，300 个文件一声不响没合进来（client_merge_asset_loss ①）。

## 收工汇报（给用户）
一次性报：合并方向与步骤（发版含反向那一步）→ 每步合并 sha（`git log -1 --format='%h %p'` 两个父）→ 冲突裁决摘要
（N 条：融合 a / 取某侧 b / 让号 c / 待用户确认 d）→ L1~L4 + 补充检查每项一句结论（附工具末行原文）→
ExportTable `exit=0` + 三签名 → 交接给 x3-config-mr 的分支名。遗留项单列（如待确认的删列、未修的历史串列）。

## 关联
- 官方：`C:\x3-project\gdconfig\scripts\x3_skill_merge.md` · `x3_skill_conflict.md` · 仓内 skill `C:\x3-project\.claude\skills\git-smart-merge\`（客户端冲突 + HTML 审计报告，可作补充）
- 本 skill：`references/tools.md`（工具签名 / 布局兼容 / 假阳性）· `references/doc-conflicts.md`（memory 与官方说法冲突清单）
- memory（`C:\Users\linkang\.claude\projects\C--Users-linkang\memory\`）：`workflow_x3_config_merge_truth.md`（§⑮ 发版铁律）·
  `workflow_x3_config_merge_truth.md` · `feedback_x3_branch_strategy.md` · `workflow_x3_client_merge_asset_loss.md` ·
  `reference_x3_kb_tools_catalog.md` · `feedback_fix_regression_on_all_branches.md` · `reference_x3_gdconfig_truth.md`
