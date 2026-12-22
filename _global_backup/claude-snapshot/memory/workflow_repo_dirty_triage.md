---
name: workflow_repo_dirty_triage
description: 盘点脏仓库(X3配置仓/客户端仓)时,判断本地改动该留该丢的三条判据
metadata:
  type: feedback
---

多 worktree 的仓库(X3 gdconfig / x3-project)盘点「本地有什么、远端有没有」时，**别看脏文件数量**，按这三条判：

1. **提交层**：`git rev-list --left-right --count origin/<base>...<branch>` 逐 worktree 跑。ahead=0 就是没有未推送提交，不管分支名在不在远端（很多本地分支名没推，但内容已通过 merge 进 dev_festival）。
2. **工作区层**：对每个 `git diff --name-only` 的文件，比 `git hash-object -- <f>` 和 `git rev-parse origin/<base>:<f>`。相等=远端已有同内容(可直接丢)；不等再看 `git log -1 origin/<base> -- <f>` 的日期——远端更新=本地是旧快照(丢)，远端更旧=本地是真活(留)。
3. **未跟踪层**：`git ls-tree -r --name-only origin/<base>` 出清单，untracked 文件在里面的 → pull 会报 "untracked working tree file would be overwritten"，是真正的 pull 阻塞项，必须先删/移。

## ☠☠ 盘点结论有**保质期**：动手前必重新 fetch 复核一遍（2026-09-22 实证，结论直接翻转）

`dev_festival` 一天推 3-4 次（[[feedback_check_live_status_before_reporting]]）。本次：
- 02:32 的远端 tip 跑 triage → 判定 `AIDocs/alliance/mobilization/*` 是「本地独有、未提交的活」（当时此判定**是对的**）
- 拿报告给用户 → 用户拍板「联盟总动员推一下，其他全丢」
- 真要推时重 fetch：远端已前进 **81 个提交**，其中 10:51 那笔 `cbcd30c4499`
  「X3NEW-联盟总动员: 补回 UI 交互稿与原型素材（40 文件）」**刚好把这批推上去了**
  ⇒ 结论从「要推」翻成「不用推，直接丢」，而且同名路径反过来成了 **L3 pull 硬阻塞项**（18 个）。

**铁律**：盘点报告只是快照。在「推/丢/建 MR」真动手那一刻，对每个判为「本地独有」的文件
重跑一次 `git fetch` + `git hash-object -- <f>` vs `git rev-parse origin/<base>:<f>`。一条命令的事，省一次重复提交/重复 MR。

## ⚠ 报「有多少未提交」用 `git diff` 的数，别用 `git status` 的数

同一时刻实测：`git status --porcelain` 报 **243** 个 ` M`，而 `git diff --name-only` 只有 **96** 个。
差的 147 个全是 CRLF 幻影（status 看 stat 不同就报，diff 走完行尾过滤后为空）。
拿 243 去跟用户说「有 243 处改动」是 **2.5 倍虚高**。本工具 L2 用的就是 `git diff`，数是对的；
L1 那行的「N 处改动」走的是 status，**带 CRLF 幻影，只能当上界**。

## ☠ L2 对 **tsv 配置表**必须再下钻一层：行级三态（2026-09-22 实证）

L2 只比 blob，对 tsv 只能告诉你「不一样」，**告诉不了你是不是新活**。
实例：`gdconfig/tsv/Reward__Reward.tsv` 本地 `git diff` 报 **8961+/8962-**，看着像一大块没提的活；
按 ID 做行级三态后真相是：本地「独有」的 343 行，内容和远端**重编号后**的行逐字相同
（本地 `15904163` == 远端 `16100601`，DisplayOrder 还留着旧号），而远端另有 **351 行本地没有**
⇒ 本地是**旧快照**，不是活，可直接 checkout 丢。光看 diff 行数会得出相反结论。

**工具（别再手搭）**：`C:\ADHD_agent\KB\方法论\tools\x3_tsv_rowdiff.py`
```
python x3_tsv_rowdiff.py C:\x3-project gdconfig/tsv/Reward__Reward.tsv origin/dev_festival
```
按第一列 ID 分「本地独有 / 远端独有 / 同ID内容不同」三档。
**判读**：远端独有 ≫ 0 ⇒ 本地是旧快照；本地独有的行拿业务字段（RewardID+道具ID+数量）去远端 grep，
能搜到 = 只是被重编号，不是新增。配套：[[reference_x3_gdconfig_truth]]（两仓 ID 号段已分叉）。

## ✅ x3-project 的 `git push` 要几分钟，**慢≠卡死**（2026-09-22）

仓里 `.githooks/pre-push` 挂了 `check_guid_integrity.py --range`，它要建 **4.4 万个 `.meta` 的全量 GUID 索引**
（热缓存 3.3s、冷缓存数十秒～数分钟），推两个小文件也要等。**判活法**（别急着 Ctrl-C）：
```powershell
Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ? { $_.CommandLine -match 'check_guid_integrity' } |
  Select ProcessId,CommandLine
```
能看到 `--range <remote>..<local>` 且 git/ssh 进程还在 = 正常在跑。它拦的是从 P2/X2 连 .meta 拷资源造成的 GUID 撞号/悬空引用。
⚠ 它**拦不住服务端合并的 MR**（脚本自己写了这条诚实声明）。

**CRLF 幻影**：`git status` 报几百个 ` M`，但 `git diff --name-only` 返回空 = 纯行尾差异，不是真改动，`git status` 刷一下就没了。别当成"有大量未提交工作"。

**别再手搓 bash**：这三层已固化成 `C:\ADHD_agent\KB\方法论\tools\repo_dirty_triage.py`
```
python repo_dirty_triage.py C:\x3-project --base origin/dev_festival [--fetch] [--full]
```
一条命令出 L1/L2/L3 三段报告（含 CRLF 幻影标注、pull 阻塞清单、真·本地独有清单）。配置仓同样能跑，改 `--base` 即可。

## 判「这个分支合了没」——`git cherry` 会误报，必须按内容行级核

`git cherry -v <base> <branch>` 用 patch-id 判等价补丁，但**合并时改过一个字、或换条路径重做，patch-id 就对不上，一律报 🔴未合**。
实测 2026-08-26：gdconfig `feature/anniversary-blockB-20260824` 的 6 个提交 git cherry 全报未合，
逐行核下来分支新增的行在 dev_festival **一条不缺**（部分是同 ID 更新版）= 早就进去了，分支只是过时。

正确判据（三态，别只看有没有）：
- 取 `git diff <base>...<branch>` 的新增行，逐行 `grep -qxF` 到 base 的同名文件里
- **完全缺失 > 0** → 真未合，要处理
- **同 ID 内容不同** → base 更新，分支是旧版，别合（合了是倒退）
- **完全一致** → 已进去，分支可删

配套判据：ID 被别人复用是「分支必须废弃」的硬信号——`feature/memorial-card-85-content`(08-12) 的
Dialogue 850101-850110 在 dev_festival 已经被「回响对话 CG1103」占满，硬合就是撞车。

另：非节日线的活可能是奔 `origin/dev` 去的，判未合要**两个 base 都比**，只比 dev_festival 会错判。

配套：[[feedback_fix_regression_on_all_branches]]、[[workflow_x3_multiagent_worktree]]、[[reference_x3_worktree_cleanup]]

## ★ 「工作区脏成一片、还要往里合别人的分支」怎么办（2026-08-26 x3-project dev→dev_festival 回合实证）

场景：`C:\x3-project` 有 **101 个脏文件**（23 个是 ProtoGen 测试产物，78 个是别的会话在途的 .cs/prefab/美术），
本地分支还带着**别人 5 个未推提交**，而我要把 `dev` 合进 `dev_festival`。

### 姿势一：分支合并**不进工作区**，用 plumbing 直接在远端做
`git merge-tree --write-tree origin/<目标> origin/<来源>` → 退出码 0 就是**零冲突**并直接吐出合并树；
再 `git commit-tree <tree> -p origin/<目标> -p origin/<来源> -m "..."` → `git push origin <sha>:refs/heads/<目标>`。
**好处**：不碰任何人的脏文件、不夹带本地未推提交、不需要干净工作区。（本次 x3-project `84489538ca3..e4b02a24ff5`）

### 姿势二：真要让本地/Unity 也用上，再在工作区合一次 —— 但先分清「真冲突」和「假冲突」
`git merge` 会因两类脏文件罢工，**它们大多是假冲突**：
1. `error: untracked working tree files would be overwritten` —— 未跟踪文件与来源侧同名。
   **判据**：`git hash-object <文件>` vs `git rev-parse origin/<来源>:<路径>`，一致＝同一份东西，
   **移到工程外备份**（别删）→ 合并 → 比 md5 确认一致 → 删备份。（本次 4 个 AvatarFrame png/meta 全是这种）
2. `error: local changes ... would be overwritten` —— 已跟踪文件有未提交改动。
   **判据同上比 blob**：一致＝对方已经把同样的活提交上去了，本地这份是"白干"，`git checkout --` 丢掉零损失。
   （本次 `Display_Item.asset` / `Path_Item.asset` 的未提交改动 = dev 上那两条同样的 DK 注册）
   ⚠️ 不一致才是真在途改动 —— 那就 `git stash push <指定文件>`（可恢复），别 checkout。
3. ProtoGen/*.bytes 这类**可再生的测试产物**：直接 `git checkout --` 丢，合完用
   `x3_protogen_feed_check.py --feed` 重喂一遍即可（见 [[reference_x3_local_server_truth]]）。

### 姿势四：脏工作区里只把一个修复单独提成 MR（2026-09-22 实战，x3-project）

场景：主仓 371 个脏文件（大多是旧快照/导表产物/备份），只想把其中 2 个文件的修复发出去。
把姿势三的嵁接直接推成**新分支**即可，全程不切分支、不 stash、不碰工作区：
```bash
# 0) 先验：这几个文件在 origin/<target> 上的 blob 跟本地 HEAD 一致 = 没人动过，嵁接不会覆盖别人
git rev-parse HEAD:<f>  /  origin/<target>:<f>  /  git hash-object -- <f>
# 1) 嵁接（同姿势三）-> 2) git diff --stat origin/<target> $TREE 必看，只应含你那几个文件
# 3) git push origin $C:refs/heads/<新分支名>
python C:\ADHD_agent\KB\方法论\tools\gitlab_mr.py create --project x3 \
  --source <新分支> --target dev_festival --title "..." --desc-file d.md --remove-source
# 4) 建完用 API 回读 `/merge_requests/<iid>/changes` 复核只含预期文件
```
实例：MR !2631（挖孔挂机页道具格被拉扁），工作区 371 脏文件一个没带进去。
☠ **建 MR 用 `gitlab_mr.py`不要裸 curl**（中文标题/描述走 curl 会 500，已绕过很多次）。

### 顺带两条
- 合并前先算**重叠面**：`git diff --name-only origin/A...origin/B` 与 `git status --porcelain` 取交集，
  交集为 0 就可以带着脏工作区直接 merge，不用 stash 全仓。
- 别人的**未推提交**不要顺手推上去 —— 用姿势一（父提交指 `origin/<目标>`）就天然不会夹带。

### 姿势三：只推自己那一笔（本地分支上还压着别人未推提交时）—— 单笔 blob 嫁接
情形（2026-08-27 x3-project 实战）：我的提交 `A` 的父链上还有另一条会话的 2 个未推提交，
直接 `git push` 会**替别人发版**；而且远端又前进了一截，push 还是 non-ff。
做法（不切分支、不碰工作区、不带别人的提交）：
```bash
export GIT_INDEX_FILE=/tmp/graft.index && rm -f $GIT_INDEX_FILE
git read-tree origin/<目标>                      # 以最新远端为底
for f in <我改的文件...>; do
  git update-index --cacheinfo 100644,$(git rev-parse "A:$f"),$f   # 只把我的 blob 嫁接上去
done
T=$(git write-tree); C=$(git commit-tree $T -p origin/<目标> -m "...")
git diff --stat origin/<目标> $C                  # 必看：只应含我那几个文件
git push origin $C:refs/heads/<目标>
```
**前置必查**：`git diff --name-only <我的基线> origin/<目标> -- <我改的文件...>` 为空
—— 否则整blob覆盖会把远端在这些文件上的新改动抹掉。
副作用：本地那笔与远端这笔内容相同、父不同；等对方 merge origin 时因两侧内容一致不会冲突。

### `index.lock` 是活锁还是残锁：三条一起看，别急着删
别的会话在同一个大仓里跑 merge/checkout 时会长时间持锁，**删锁会毁掉他们的操作**。判残锁：
1. `HEAD` 已经推进到对方那笔（说明他们的操作**已完成**）；
2. `git rev-parse -q --verify MERGE_HEAD` 失败（不在 merge 中态）；
3. `Get-CimInstance Win32_Process -Filter "Name='git.exe'"` 看 **CommandLine**——
   在跑的 git 是不是**在本仓**（本次实测 3 个 git.exe 全是另一条会话在 fetch **gdconfig**，与 x3-project 无关）。
三条都成立 + 锁是 0 字节且已存在十几分钟 ⇒ 残锁，可 `rm -f .git/index.lock`。
🪤 只数进程个数会误判成"活锁"——必须看命令行落在哪个仓。

## ★★ 「把我的改动传到 dev / qa」先选姿势：判据 = **目标分支落后几个提交 + 那些提交是谁的**（2026-08-27 双仓实战）

同一个需求（"我这些改动 MR 到 dev 和 qa"），两个仓走了三种姿势 —— 差别不在仓，在**分支距离**：

| 实测情形 | 姿势 | 为什么 |
|---|---|---|
| 源分支只领先目标 **1 个提交、且就是我那笔** | 真 3-way **`git merge --no-ff`** 后直推 | 合过去只带我的改动，既满足官方 skill「禁 ff、留 merge 记录」，又不夹带别人 |
| 目标是 **qa**，而上游 dev 还压着别人 **N 笔在途** | **cherry-pick 我那一笔** | 整分支合＝替所有人发版。见 gdconfig 单改动传播配方 |
| 源分支领先目标 **21 个提交、全是别人的** + 目标受保护 | **单笔 blob 嫁接**成 feature 分支 → **提 MR** | 既不能整合、又不能直推；嫁接后 MR diff 天然只含我那几个文件 |

**开工第一条命令**（别凭印象猜，两个仓的数字可能差 20 倍）：
```bash
git rev-list --count origin/<目标>..origin/<源>     # 领先几个
git log --oneline origin/<目标>..origin/<源>        # 这些提交是谁的
```
**嫁接前必查**：`git diff --name-only <我的基线> origin/<目标> -- <我改的文件...>` 为空，否则整 blob 覆盖会抹掉目标分支上别人对这些文件的新改动。
**收口三件**：双向丢行审计（merge 才需要）+ 目标树上本地 `ExportTable.py` exit 0 + 目标分支上抽查改动值（我在 qa 上复核了 14 档=7 / 6 档=5）。
🪤 别忘了先查「我这笔是不是早就在目标分支里了」—— 本次第一笔配置早被别人反向回流带进 dev/qa 了，只需传第二笔：
`git merge-base --is-ancestor <我的提交> origin/<目标>`。


---

## ☠2026-09-18 x3-project：拉不动的第四类脏 —— LFS attribute 与历史内容不一致

前三层判据（按 blob 比远端 / M但diff空=CRLF幻影 / 真差异）**判不出这一类**：`git status` 报 M、`git diff --numstat` 也报真差异，但 `git checkout --` 修不掉、`pull --rebase` 一律 `cannot rebase: You have unstaged changes`、`--autostash` 连 stash 回放都冲突。

**根因**：`.gitattributes` 标了 `filter=lfs`，但这些文件在仓库历史里存的是**裸二进制**（早于 LFS 规则加入时提交）。git 拿 LFS filter 去过一个非指针 blob，结果永远对不上。x3-project 上共 9 个，全在 `client/Tools/` + `other/`：rsync.exe、TFWAutoSyncDLC.exe(bin+obj)、TFWConfGen.exe/.vshost.exe、7za.exe(×2)、bundletool-all-1.10.0.jar、python-3.7.7-amd64.rar。报错原文 `Encountered 9 files that should have been pointers, but weren't`。

**判据**（别拿 numstat 判，二进制一律 `-/-`）：
```bash
git check-attr filter -- <文件>                    # → filter: lfs
git cat-file -p HEAD:<文件> | head -c 40 | cat -v  # 不是 "version https://git-lfs" = 裸二进制 = 命中
# 内容有没有真差异：md5 对比，别信 status
[ "$(git cat-file -p HEAD:$f | md5sum)" = "$(md5sum $f)" ] && echo SAME
```

**解法** = 确认字节相同后让 git 别再盯它们，一次性永久解决：
```bash
git update-index --assume-unchanged <这9个文件>
```

**☠ 千万别用 `git add --renormalize .` 去"顺手清 CRLF 幻影"**：它对二进制/exe 也做行尾处理，会把 `Tools/` 下 82 个无关文件卷进暂存区，且把原本被 stat 缓存掩盖的这 9 个 LFS 问题炸出来。本次踩完得 `git reset` + `git checkout --` 双重回退才收拾干净。清 CRLF 幻影用 `git update-index --refresh`，不用 renormalize。

**☠ `--autostash` 在这种仓库是陷阱**：它先造 stash（本次 `d680ba0730d`）、rebase 照样启动不了、回放又冲突，最后 stash 里躺着一堆与 HEAD 字节相同的垃圾。判空后 `git stash drop` 掉——这仓 stash 已经堆到 60 层，别再加。

## 脏工作区里「能不能 pull/merge」的判据（2026-09-22）

push 被拒（`behind N`）时别条件反射 `git pull`。工作区有别人未提交的改动时，
merge 会把**他们没提交的活**一起卷进冲突。一条命令给判据：

```bash
comm -12 <(git diff --name-only HEAD...origin/<分支> | sort -u) \
         <(git status --porcelain | awk '{print $2}' | sort -u)
```

**交集非空 = 别碰 merge**，改走「推独立分支 + MR」，把冲突留给 MR 侧（配置表还有 tsv 合并驱动兜）。
2026-09-22 实证：远端 ahead 8 个提交动 230 个文件，与本地 400 个脏文件交集 9 个
（含 `gdconfig/tsv/i18n/Text__Text.tsv`），当场改走 `feature/xxx` 分支。

推之前还要确认 **ahead 的提交都是自己的**：`git log origin/<分支>..HEAD --format="%h %an %s"` ——
推独立分支会把本地所有未推提交一起带上，里面混了别人的就会误推。

☠ **`C:\x3-project\gdconfig` 是嵌套 git 仓，但父仓 x3-project 同时跟踪 `gdconfig/tsv/**`**
（配置真源并进子树后的遗留）。在 gdconfig 目录里 `git status` 看到的是**独立仓视角**，
和父仓的分支/暂存区完全是两套。改 tsv 后要在**父仓**提交，别在 gdconfig 里提了就以为完事。

---

## 第五类脏：git-lfs 在建 worktree 时**覆盖受版本控制的 `.githooks/*`**

2026-09-22 x3-project 实摔。`git worktree add` 之后 `git status` 冒出：

```
 M .githooks/post-commit     (-28 行)
 M .githooks/post-merge      (-53 行)
 M .githooks/pre-push        (-408 行)
?? .githooks/post-checkout
```

**不是 CRLF 幻影**（`git diff --ignore-cr-at-eol` 照样一堆删除），也不是别人改的。
根因：这个仓 `core.hooksPath` 指向受版本控制的 `.githooks/`，而 git-lfs 在
checkout 时会往 hooksPath 里**安装自己的标准 hook**，直接把仓库版覆盖成 3 行：

```sh
#!/bin/sh
command -v git-lfs >/dev/null 2>&1 || { ...; exit 2; }
git lfs pre-push "$@"
```

判据：① 这几个文件的 mtime **等于你建 worktree / checkout 那一刻**；
② 新内容只剩 `git lfs <hookname> "$@"` 一行实体。

☠ **危险点**：谁随手 `git add -A` 就会把公司 409 行的 pre-push 闸门削成 3 行推上去。
☠ **每次 rebase / checkout 都会再犯一次**，恢复一次不够。

处置：
- `git checkout -- .githooks/ && rm -f .githooks/post-checkout`，**rebase 前后各做一次**，
  push 之前再做一次（否则 pre-push 跑的是 LFS 那 3 行版，公司的配置审查闸被静默绕过）。
- 只 `git add <你自己的路径>`，**永远不要在这个仓用 `git add -A`**。

☠ 顺带一个自己犯的核对错误：`git diff origin/<分支> --name-only` 比的是**工作区**，
会把上面这些被 LFS 改脏的文件算成"我的越界改动"。核对提交内容必须带 HEAD：
`git diff origin/<分支> HEAD --name-only`。本次差点因此误判提交不干净。



## ✅ 带脏工作区拉最新：只用处理**交集**，其余脏文件会原样穿过（2026-09-22 第二次走通，已成套路）

别一看到「28 个脏文件」就想整仓 stash。**挡住 ff merge 的只有交集**：

```bash
git fetch origin <br>
git diff --name-only HEAD..origin/<br> > incoming.txt        # 来件改了哪些
git status --porcelain | grep -E '^ ?M' | sed 's/^...//' > dirty.txt
comm -12 <(sort incoming.txt) <(sort dirty.txt)              # 交集 = 唯一要处理的
```
本次：来件 17 个 ∩ 脏 28 个 = **交集只有 5 个**，其余 23 个脏文件 merge 完原封不动。

交集逐个比 blob（`git hash-object -- <f>` vs `git rev-parse origin/<br>:<f>`）：
- **与来件字节相同** ⇒ `git checkout -- <f>` 直接丢，零损失（本次 5 个里 4 个属此：别的会话已经喂过同一份导表产物）
- **三方都不同** ⇒ `git stash push -- <单个文件>`（可恢复，别整份 checkout），再 ff merge

## 💡 导表产物类脏文件：**不用折腾，重新导就完事**（用户 2026-09-22 明确表态）

`client/Assets/Res/Config/ProtoGen/*.bytes` 和 `AllTableDataMd5.txt` 这类是**可再生产物**。
碰到它们冲突时：直接丢 / 让来件覆盖即可，**不要为它们做逐行 manifest 合并、不要反复请示用户**——我本次就做重了（备份+比 md5+准备单行回写），用户一句「这种导表产物不用管的，到时候重新导就完事了」直接剥掉。
✅ **真要保的是配置源**（`gdconfig/tsv/*.tsv`）和代码/美术，不是它们的产物。
☠ 例外：要是现场正在用本地服验证、且重导一次成本很高，才值得保，否则一律丢（重导链路见 [[reference_x3_local_server_truth]]）。

## ★ 脏主仓要切到别的分支（如 Unity 测功能分支）：先三分类重叠文件（2026-10-08 万圣预购实证）
- `comm -12 <(git status --porcelain|awk '{print $2}'|sort) <(git diff --name-only HEAD <目标>|sort)` 取「本地脏 ∩ 切换会改」；不重叠的 git 切分支自动带走。
- 重叠文件逐个比 `git hash-object <f>` vs `git rev-parse <目标>:<f>` vs `HEAD:<f>`：**==目标=已合进上游的旧残留，覆盖零损失**；==HEAD=仅换行幻影；都不等=**真本地改动**，只有这类要备份补丁+问用户。
- 实测 114 个脏文件、32 个重叠，30 个是「已同最新」残留，真冲突只剩 2 个（UIGetSkin.cs / UIHeroClub.prefab）⇒ 别一上来就跟用户说「要暂存 114 个改动」，先分类再报。
