---
name: reference_x3_worktree_cleanup
description: C:\X3 下 gdconfig 一堆 worktree 哪些能删的三步安全判定法
metadata: 
  node_type: memory
  type: reference
  originSessionId: a547f8e5-b67e-45e6-ac45-392e1175419f
  modified: 2026-09-09T07:56:02.655Z
---

# X3 gdconfig worktree 清理：能否安全删的三步判定

`C:\X3\` 下 `gdconfig` 是主仓（挂 `dev_festival`），其余 `gdconfig-*` 都是 `git worktree`。判「哪些能删」别凭目录名猜，跑 `git worktree list` 后对每个按下面三步过。

**核心前提**：`git worktree remove` 只删工作目录，**不删分支 ref**；`origin/*` 远端分支更不受影响。真正会丢东西的只有两种：① 未提交改动 ② 只活在本地、远端一个分支都没有的提交。

## 🔴 第 0 步（2026-07-29 x3-project 实战补，先于三步判定）：查有没有**未完成的 git 中间态**
三步判定有个致命盲区——**卡在中间态的 worktree，「独有提交」可能正好是 0**（活儿还没 commit，全在 staged 区），按老判据会判成"可删"，一删就毁了别人做到一半的工作。开工先跑：
```bash
G=$(git -C <wt> rev-parse --git-dir)
for f in MERGE_HEAD CHERRY_PICK_HEAD REBASE_HEAD; do [ -f "$G/$f" ] && echo "⚠️ 未完成的 $f"; done
git -C <wt> status --porcelain | grep -E "^(UU|AA|DD|.U|U.)"   # 未解决冲突
```
本次实证：`wt_dev_spec` 相对 origin/dev **独有提交 0 笔**，但 `CHERRY_PICK_HEAD` 在、`tableResInfo.txt` 是 `UU` 冲突、6 个皮肤资源是 `A`(staged)——**正是有人 cherry-pick 做到一半**。老判据会说"可删"，删掉即事故。**`A`/`M `(staged) 状态的文件＝已 add 未 commit 的真实工作，比未跟踪文件更危险**。

## 🪤 判「独有提交」要先确认这个 worktree 跟的是**哪条线**（本次我第一次就判错）
`git log origin/dev_festival..HEAD` 只在该 worktree 确实跟 dev_festival 时才有意义。本次 `wt_dev_spec` 跟的是 **dev**，拿 dev_festival 当基准算出一堆"独有提交"（其实是 dev 线的正常提交），换成 `origin/dev..HEAD` 才是真值 0。**先看 HEAD 提交信息/`git log -1` 判断它属于哪条线，再选基准。**

## 🪤 父仓 `git status` 里的 `??` 目录可能是 worktree，不是垃圾
worktree 目录在**父仓**看是未跟踪（`?? wt_xxx/`），清理本地改动时极易被当垃圾 `rm`。**删前一律先 `git worktree list` 对一遍**；确认要删也必须走 `git worktree remove <路径>`，直接 `rm -rf` 会留下损坏的 worktree 注册项。

## 🪤 执行删除时的三个实操坑（2026-07-29 一次清掉 3 个 worktree 实证）
1. **`git worktree remove --force` 报 `Directory not empty` ≠ 失败**：Windows 上常见（文件被占用/未跟踪残留）。此时**注册项其实已经解除**——判成功与否**看 `git worktree list` 里还在不在，别看命令报错**，否则会误以为没删又去重跑。目录残留补一刀删除——🔴11-19 更正：**禁止直接 `rm -rf`**，worktree 的 server 下常有 ~19 个 make-links junction 指向主仓（CSShared*Hotfix/ProtoGen/protobuf-net 等），残留就是它们；先 `disk_cleanup.unlink_reparse_points(path, log)` 拆链再 `shutil.rmtree`（11-19 删 main-upgrade 两个排练 WT 实测，主仓目标完好）。
2. **删残留目录前先分清「仓库跟踪 vs 独有内容」**：`git cat-file -e HEAD:<顶层项>` 逐个验——命中＝仓库有、远端可恢复、随便删；不命中＝独有内容，要看清是不是有价值产物（本次 piggybank 残留 `server`/`skills-lock.json` 是跟踪内容，`x3-docs` 虽独有但是空目录，故全部可删）。
3. **别用 `du -sh` 统计 worktree 体积**：几万文件的目录上会跑穿 2 分钟超时。要判大小用 `find -type f | wc -l` 数文件数，或直接看 `df` 前后差值。

## 🔴 识别「sparse worktree 用完没清干净」的残骸：index 坏掉（2026-07-29 x3-wt-push2 实证）
症状组合：**`git status` 报几万个 `D ` (staged deletion，第一列D)，可工作区文件明明还在**，且连 `.gitattributes`/`.gitignore` 这种仓库必跟踪的文件都被列成 `??` 未跟踪。
- **先排除 sparse**：`git config core.sparseCheckout` + `git sparse-checkout list` 都空 → 不是 sparse 表象，是 **index 真坏了**（git 丢失了工作区文件与 HEAD 的对应关系）。
- 🔴**危险性**：在这种 worktree 里 `git add -A` / `git commit -a` 会把那几万个删除**真的提交上去**。发现即停用。
- **处置**：先跑独有提交检查（本次 0 笔＝内容全在远端）→ **直接删掉重开，别费劲修 index**（修完也不可信，重开一个干净的更省事）。
- **成因**：多为「sparse worktree cherry-pick 推代码」用完只删了文件没 `worktree remove` 留下的。**用完 sparse worktree 当场 `git worktree remove`**，别留到下次。

## 三步判定（全过 = 安全删）

1. **有没有未提交改动** → `git -C <wt> status --porcelain | wc -l`，非 0 就先别删（会丢），除非确认丢弃。
2. **本地独有提交在远端有没有备份** → 关键不是"是否 merged"，而是"内容在不在远端任一分支"：
   - `git log --no-merges origin/dev_festival..<branch>` 看有没有**非 merge 的真实内容提交**；只有 merge 提交 = 零独有内容，删掉零损失。
   - 或对每个内容提交 `git branch -r --contains <hash>`，返回空 = 仅本地 = 真丢。
3. **长期共享分支**（`dev`/`dev_festival`/`qa`/`qa_sync`）的 worktree：内容只要在 `origin/*` 就随时 `git worktree add ../xx <branch>` 重拉，删本地 ref 无损。

## 常见误判（2026-07-16 实操踩到的）

- **"NO-UPSTREAM 未跟踪远端" ≠ 会丢**：deepsea-recharge/turntable 分支没跟远端，但独有的全是 `Merge dev/qa` 提交、零内容，删掉零损失。
- **"ahead 35/482 commits" ≠ 有独有工作**：feature 分支基于 dev 会天然领先 dev_festival 一大截；handbook-v2 领先 411 但已并入 origin/dev。要看的是**非 merge 内容提交在不在远端**，不是 ahead 数字。
- **本地 qa 领先 origin/qa 35 个**：那 31 个内容提交全已在 `origin/dev_festival`（qa 只是把 dev_festival 合进来没 push），删本地 qa 零损失。判据永远是"内容在不在远端"。
- **非 git 残留目录**：`git worktree list` 不列、但磁盘上有（如曾出现的 `gdconfig-qa-m3`，`.git` 都没有）→ 直接 `rm -rf`。

## 删除命令模板

```bash
cd /c/X3/gdconfig
git worktree remove /c/X3/gdconfig-<name>     # 干净才成功；有改动加 --force(慎)
git branch -D <branch>                         # 顺手删本地 ref（远端不受影响）
rm -rf /c/X3/<非git残留目录>
```

跟 [[workflow_x3_multiagent_worktree]]（多 agent 并发用 worktree）配套：那篇讲怎么开，这篇讲怎么收。

## 🔧 判据修正（2026-08-27）：`sparseCheckout=true` 也会满屏 `D `，别拿它当排除条件

上文「先排除 sparse：`core.sparseCheckout` 空 → 才是 index 坏」**不够用**。实测
`x3-client-supreme-visual-final-v2-20260826`：`core.sparseCheckout=**true**`、盘上只剩 **1 个文件**，
`git status` 却有 **96477 个 `D `(staged deletion)** —— skip-worktree 位丢了，
sparse 是 true 但同样是残骸、同样危险（`git add -A` 会把这 9.6 万个删除真提交上去）。

⇒ **修正判据：不看 sparse 是真是假，只看「满屏 `D ` staged」这个现象本身**。
出现即视为残骸 → 确认 HEAD 在远端 / 独有提交为 0 后**直接删掉重开，别修 index**。

## 🔧 批量体检工具（别再手敲）
`KB\方法论\tools\x3_worktree_triage.py` —— 一条命令跑完「第0步中间态 + 三步判定」，
输出每个 worktree 的：中间态 / 改动数+staged数+冲突数+未跟踪数 / HEAD 在不在远端（不在则逐基准算独有提交）。
默认体检 `C:/X3/gdconfig` 与 `C:/x3-project`，也可传仓库路径。
体积量级用 `find <path> -type f | wc -l`（**别用 du -sh，几万文件会跑穿超时**）：
X3 全量客户端 worktree 约 9.6 万文件/个，sparse 的只有几千甚至个位数。

## 📏 一个 worktree 到底占多少空间（2026-08-27 实测锚，用来估「清几个够用」）

C 盘从 **9.0G 可用（99%）→ 36G 可用（93%）**，一次清 18 个 worktree **释放 27G**：

| 类型 | 文件数/个 | 体积量级/个 |
|---|---|---|
| **x3-project 全量客户端 worktree** | 约 **9.6 万** | **≈ 11~12G** ← 真正的空间大头 |
| x3-project sparse worktree | 几千 ~ 个位数 | 几十 MB ~ 忽略 |
| gdconfig worktree | 约 5.5K | ≈ 0.2G |

⇒ **要腾空间就盯 x3-project 的全量客户端 worktree，清两个顶得上 gdconfig 清五十个。**
gdconfig 那批清起来快、但基本不解决问题，属于顺手。

## ✅ 实操补充（2026-08-27 一次清 18 个的实况）
- `git worktree remove --force` 这次 **18 个全部一次成功、零 `Directory not empty`、零目录残留**
  —— 上文记的那个坑不是必现，但判成功与否仍**看 `git worktree list` 里还在不在**，别看命令报错。
- 收尾跑 `git worktree prune -v`：两个仓都**无失效注册项**，说明 remove 干净。
- **有独有提交、又想腾空间**的（本次 `x3-client-supreme-visual-final-20260826`，9.6 万文件但有 1 个提交不在任何远端）：
  正确顺序是**先把那个提交推成备份分支** `git push origin <sha>:refs/heads/backup-xxx`，
  推完内容就在远端了，再删就是零损失。别为了腾空间直接删。

## 🔧 判据补丁（2026-09-01 一次清 29 个实证）

**① `git-hooks/` / `.githooks/` 的改动是全局环境噪音，判「有没有真实工作」前必须先过滤掉**
几乎每个 worktree 都会显示 `改动 3~4 + 未跟踪 1`，内容固定是
x3-project：`M .githooks/post-checkout|post-merge|pre-push` + `?? .githooks/post-commit`；
gdconfig：同名的 `git-hooks/*`。这是本机 hook 安装脚本改的，不是活儿。
⇒ 判据改成：`git status --porcelain | grep -v -E '\.?git-?hooks/'` 之后**还有行**才叫有真实改动。
不过滤 = 二十个 worktree 全被判成"不可删"，等于工具白跑。

**② 判「现在有没有 agent 正在这个 worktree 里干活」看 `.git/HEAD` 的 mtime，不看 index**
`index` 的 mtime 会被**体检工具自己跑的 `git status` 刷新**（本次 20 个 worktree 全显示"6 分钟前"，
就是 triage 自己造成的），完全没有区分度。`HEAD` mtime 才反映真实的 commit/checkout 活动。
本次实测：puzzle 那两个 gdconfig worktree 在我体检期间 HEAD 变了（`2681928b→c19ab8f3`）
并冒出 `?? .merge_file_xAldkC` —— 有 agent 正在里面合并。
⇒ **规矩：HEAD mtime < 60 分钟的一律跳过**，哪怕三步全绿。committed 内容虽在远端，
但删掉正在跑的 agent 的工作目录 = 它下一步直接崩。

**③ `git worktree list` 不列 ≠ 是垃圾目录：先 `rev-parse --git-dir` 验一刀**
本次 `C:/X3/gdconfig-marble-bg` 没出现在 `git worktree list` 里，但
`git -C <dir> rev-parse --git-dir` 正常返回 `C:/X3/gdconfig/.git/worktrees/gdconfig-marble-bg`，
且里面有未提交的 `tsv/ActvOnline__ActvOnline.tsv` —— 按 memory 老文的「不列＝直接 rm -rf」会删掉真工作。
⇒ 修正：**只有 `rev-parse --git-dir` 也失败（fatal: not a git repository）才算非 git 残留**；
能解出 git-dir 的，照样走三步判定。

**④ 非 git 残骸的处置模板（本次 `x3-frost-runtime-dk-20260825`，3.8 万文件）**
不是 worktree（`rev-parse --git-dir` 解到父仓 `C:/ADHD_agent/.git`＝只是个未跟踪目录）。
按老文的逐项 `git cat-file -e origin/<branch>:<顶层项>` 验，16 项里 11 项 TRACKED、
5 项 UNIQUE（2 个空目录 + `temp_e2e` 20 张 e2e 截图 + `scratchpad_prompt.txt` 11 字节 +
`X3NEW-2890-oap-handoff.md`）。最后那个 `diff` 主仓同名文件 → 完全相同 ⇒ 全删零损失。
⇒ **UNIQUE 不等于有价值：逐个 diff / 看文件大小，一分钟就能把"看着吓人的 3.8 万文件"清成零风险。**

**⑤ 本次战果**：C 盘 **4.7G → 43G 可用**（清 13 个 gdconfig + 12 个 x3-project worktree + 4 个残留目录）。
再次印证「空间大头是 x3-project 全量客户端 worktree」，gdconfig 那批清了 13 个基本没动指针。

## 补：清理不是洁癖，是**磁盘刚需**（2026-09-02）
本机实测 `C:\x3` 下 **32 个 worktree、每个约 0.9 GB**，`C:\ADHD_agent\worktrees` 另有 39.8 GB；
C 盘被吃到只剩 **40 MB**，直接导致 git-lfs 写不了临时文件、`git status` 都跑不动、
`git worktree add` 静默产出不完整 checkout（症状见 [[reference_x3_gdconfig_truth]]）。
⇒ **MR 一合并就清对应 worktree**，别等"以后一起清"。

## 两个判定坑（2026-09-02 实测，差点误删/漏删）+ 工具已固化

工具：**`KB\方法论\tools\x3_worktree_triage.py`** —— 遍历 `git worktree list`，输出「可安全删除 / 必须保留 / 判定失败」
三档 + 每个的体积 + 合计可回收 GB。判据 = **无真实未提交改动** ∧ **HEAD 是某条远端主线的祖先**（内容全在远端）。

### ☠ 坑一：用 `git log base..HEAD | wc -l` 判「内容在不在远端」= **假绿灯**
盘满/仓库异常时 git 会**报错退出**，`2>/dev/null` 把错误吞掉后 `wc -l` 得 0，被当成「0 个独有提交 = 安全」。
实测把一个**MR 还没合**的 worktree 标成了「已在远端」，差一步就删掉未合并的工作。
✅ 正解：`git merge-base --is-ancestor HEAD <base>` **看退出码**，并显式三分：
`rc=0` 是祖先（安全）｜`rc=1` 不是祖先（保留）｜`rc>1` **判定失败 → 单列一档、绝不当安全**。

### ☠ 坑二：`git-hooks/*` 四个文件是**常驻噪音**，不剔会白留一堆
本地 `install_hooks.py` 会改 `git-hooks/post-checkout|post-commit|post-merge|pre-push`，
于是**每个** worktree 的 `git status` 都恒显 4 个 `M` —— 这是正常态，不是真改动。
把它当真改动 ⇒ 4 个本可回收的 worktree 被判「必须保留」，**少回收 3.5 GB**（本次可回收量 6.68 → 9.90 GB）。
✅ 判 dirty 时过滤掉 `git-hooks/` 与 `.merge_file_*`（合并残留）。

### 实测收益
20 个 worktree → 删 12 个留 7 个（另 1 个 `git worktree remove` 失败，用 `Remove-Item -Recurse -Force` + `worktree prune` 收尾）；
**C 盘 0.62 GB → 10.94 GB**。每个 gdconfig worktree 约 0.6~0.92 GB。
相关：[[reference_x3_gdconfig_truth]]（盘满时 git 的症状学）、[[workflow_repo_dirty_triage]]。

## 2026-09-02 全量清仓实战：三条新判据 + 一个工具 bug

### ① `x3_worktree_triage.py` 的 hook 噪音过滤原本只认 `git-hooks/`，x3-project 用的是 `.githooks/`
⇒ 13 个 worktree 因为 `.githooks/{post-checkout,post-merge,pre-push}` 恒 M 被误判「必须保留」。
**已修**（HOOK_NOISE 两个都收）。新接一个仓先确认它的 hook 目录叫什么，别信默认。

### ② 判「独有提交」要用 `--not --remotes=origin`，不是跟 base 比 ahead
`repo_dirty_triage.py` 报的「领先 N ⚠️有未推送提交」是**相对 base(如 origin/qa)** 的，
分支自己已经推到 origin 的提交也会被算进去 ⇒ 满屏假红。
真正的「删了就没了」判据是 **`git log HEAD --not --remotes=origin`**（不在任何远端 ref 上）。
实战差距：x3-project 15 个 worktree，按 ahead 判有 5 个「未推送」，按 `--not --remotes` 判**只有 1 个**。

### ③ 未跟踪文件：先按「远端都没有」过滤，再按垃圾目录白名单剔，最后才给人看
x3-project 主仓 `-uall` 有 **1514** 个未跟踪，其中 1437 个 qa/dev_festival 都没有——听着吓人，
但 1411 个是 `client/PackCaptureTemp/`(1183) + `client/Assets/Screenshots/`(70) + 根目录实机截图。
**真正需要人拍板的只有 11 项**。
⇒ 清仓前把未跟踪按「①在 base 里(切分支会冲突,删掉即可) ②在别的远端分支里(有备份) ③两边都没有」三分，
   再把已知垃圾目录剔掉，剩下的才值得逐个问用户。否则要么吓住自己不敢删，要么无脑 clean 误删美术。
   ☠ 反例：`Res/Furniture/Model/*` 里的 AI 生成 3D 贴图、`Spirits/ActivityImg_Download/` 里漏进分支的单张图，
   都混在那 1437 个里，`git clean -fd` 一把梭就没了。

### ④ 顺带：主仓的「未提交改动」很可能是别处已提交过的重复副本
gdconfig 主仓挂了 6 个 tsv/80 行未提交（尼罗航海阶段奖扩档），看着像活儿，
一比 **dev_festival/qa/dev 三支全都已经有了** ⇒ 是旧副本，直接丢。
**判据不是「有没有改动」，是「这份内容远端有没有」**——比 blob 或比关键行，别看文件名和时间。

### ⑤ 切分支前的进程闸
Unity Editor 开着目标仓 = 切分支会触发大规模重导入。用 `CloseMainWindow()` + `WaitForExit` 优雅关，
别 `Stop-Process` 硬杀（实测 20 秒内正常退出）。查是哪个工程：
`Get-CimInstance Win32_Process -Filter "Name='Unity.exe'" | Select CommandLine`（看 `-projectPath`）。

### ⑥ x3-project 的 post-checkout hook 会**自动把 gdconfig 也切到同名分支**
`git checkout qa`（在 x3-project）之后会打印 `[gdconfig] checked out 'qa' for code branch 'qa'.`
⇒ 两个仓的分支是**联动**的，别以为要分别切；反过来也意味着**在 x3-project 切分支会动到 gdconfig 的工作区**，
gdconfig 里有未提交改动时先处理好，否则切代码仓时会被顺带影响。

### ⑦ `git clean -fd` 会连「任何分支都没有的纯本地目录」一起删，且不进备份
2026-09-03 清 x3-project 时删掉了 303 项，其中 5 个目录 —— `client/Assets/Domain/`、`Res/Common/Fonts/`、
`AVProVideo/Editor/`、`RenderScripts/UICommon/Scripts/`、`BasicScriptUnity/UI/` —— 在 qa / dev_festival / 旧分支
**三处都查不到**，属于纯本地产物。
⇒ 清仓前的「三分类」要加第四问：**目录级**的未跟踪项单独看一眼（文件级清单容易只盯到图片和截图，
   把整目录漏过去）。要保就先 `cp -r` 出去，`git clean` 之后无从恢复。

## 扫描范围：四个仓 × 三个落点，别只扫 gdconfig（2026-09-03 实测）

腾空间时容易只想到 `C:\x3\gdconfig`，实际 worktree 分布在**四个仓**、落在**三处目录**：

| 仓 | 有没有 worktree | 单个体积 | 备注 |
|---|---|---|---|
| `C:\x3\gdconfig` | 常年 10~30 个 | **0.6~0.92 GB** | 配置仓，数量多但单个小 |
| `C:\x3-project` | 少数几个 | **10 GB 级**（实测删 1 个腾 **22 GB**） | 客户端+服务端，带 LFS 大文件工作树 ⇒ **性价比最高，优先扫这个** |
| `D:\UGit\x2client` | **没有** | — | X2 客户端只有主工作树 |
| `D:\UGit\x2gdconf` | **没有** | — | X2 配置仓同上；`.git` 占 4.32/5.5 GB，无可再生大块，不值得动 |

**落点三处**（`git worktree list` 会列全，但人工找容易漏后两个）：
`C:\ADHD_agent\worktrees\` · `C:\x3\`、`C:\X3\`、`E:\` 等散落路径 ·
**`C:\Users\linkang\.config\superpowers\worktrees\<repo>\`**（skill 框架自己建的，最容易忽略）。

⇒ 姿势：`python KB\方法论\tools\x3_worktree_triage.py <仓路径>` **四个仓各跑一遍**（工具支持传仓库路径）。
⇒ `git worktree prune --dry-run -v` 顺手查残留登记（本次四个仓都是 0 项）。

☠ **实战拦下一次**：`.config\superpowers\worktrees\x3-project\mr-conflict-20260903` 有
`MERGE_HEAD` + 39 个未提交 —— **别人正在合并的现场**，工具的中间态检查把它挡在"必须保留"里。

## 🔍 「还有啥没合并的？」怎么查（2026-09-08 实证，四种算法三种是错的）

用户问这句时，**别直接数提交**。gdconfig 有 4 条主线（dev_festival / qa / dev / master）互相分叉，
323 个远端分支，naive 算法会给出一堆假阳性：

| 算法 | 结果 | 为什么不能用 |
|---|---|---|
| `rev-list --count origin/dev_festival..<br>` | **162 条** | 分支只是「落后」也会计数；跨主线比更是全假（df 和 dev 本来就差几百笔） |
| `rev-list <br> --not <四条主线>` | **111 条** | 排掉了跨线噪音，但**内容已用别的提交落地**的仍在（换皮/重做/cherry-pick 过的） |
| `git cherry origin/<target> <br>`（数 `+`） | 数字虚高 | 分支里若含**从 target 合进来的 merge 提交**，会把 target 自己的提交也算成 `+`（实测 qa 分支 vs df 报 136） |
| **`git cherry -v` + 过滤 merge 提交 + 过滤作者 + 读标题** | ✅ 准 | patch-id 等价比对，能识别「同一改动换了个提交号已落地」 |

### ✅ 最省事的正解：**先看 worktree，别扫全仓**
有 worktree 的分支 ＝ 有人正在做/刚做完的活儿；没 worktree 的多半是陈年废弃分支。
`x3_worktree_triage.py` 的「必须保留」清单（未提交 / 有独有提交）**就是待处理清单本身**。
2026-09-08 实证：全仓扫出 111 条，收敛到 worktree 后只剩 **5 条**，其中
3 条要处理、2 条因「有未提交改动」根本不能提 MR（活儿没做完）。

☠ **别指望 GitLab API 扫全「还有哪些 MR 没合」（2026-09-08 两次实证都漏）**：
gdconfig 的 **MR 列表接口整个 500**，而且**个别 MR 单查也 500**（本次 !576 / !595 / !615 三个都是），
所以「逐个 iid 扫」既会漏范围外的（我扫 540-615，新开的 !617 直接不在里面），
**也会漏范围内 500 掉的那几个** —— 补动态上界救不了第二种。
✅ 可靠顺序：
1. **网页 MR 列表**（`/-/merge_requests?scope=all&state=opened`）是唯一全量可信源，用户截个图最快；
2. 按分支反查 `?source_branch=<name>&state=all` —— **这个接口没挂**，配合 worktree 清单用；
3. iid 逐个扫只当兜底，且必须把「500 的 iid」单独列出来人工看，别当成"不存在"。

### ☠ 两个必查的状态
1. **`git cherry` 说缺，但 MR 可能早已 merged** —— 说明**合并后又推了新提交**（实测 qa_marble_20260907：
   !601 已 merged，之后又推 2 笔）。判「要不要新开 MR」必须查 `source_branch=<分支>&state=all` 的 MR 历史，
   不能只看分支有没有未落地提交。
2. **MR 列表接口会整个 500**（本次 gdconfig 实测），个别 MR 单查也 500。
   绕法＝按 iid 区间**逐个单查**并发跑；查某分支的 MR 用 `?source_branch=<name>&state=all`（这个没挂）。

### ☠ df↔qa 双向分叉：同一份活儿要两次 MR
`feature/anniv-market-skin-20260908` 的 !611/!612 已 merged 进 dev_festival，
但 **qa 侧一笔都没有** —— 合了 df 不等于合了 qa。
两条线一律 **cherry-pick + 独立 MR + 在 qa 基线重跑导表**（见 [[feedback_x3_branch_strategy]]），禁整支合。

### ☠ 判「这个 MR 到底改了什么」必须用三点 `...` 不是两点 `..`
分支落后于 target 时，`git diff origin/qa..<branch>` 会把「qa 有而分支没有」的内容显示成**删除**，
看着像一堆改动。2026-09-08 实测：`qa_marble_20260907` 两点比报 **27 files / 321+ / 416-**，
三点比（vs merge-base）真实增量只有 **2 files / 3 行**。
⇒ 核 MR 内容、给用户报改动面，**一律 `origin/<target>...<branch>`**；`--stat` 同理。
（`git show --stat <commit>` 看单笔提交不受影响。）

## ★ worktree 被别的会话清掉 ≠ 你的分支丢了（2026-09-08 实证）

现象：`C:\x3\gdconfig-qa-marble-20260907` 的 `.git` 文件没了、也不在 `git worktree list` 里
（并发会话在清 worktree，同期还新建了 `gdconfig-merge-festival-qa-20260908` / `qa_merge_20260908` 等），
在里面跑任何 git 命令报 `fatal: not a git repository`。

**但分支 ref 是主仓共享的，一点没丢**：
```bash
cd C:/x3/gdconfig
git branch --list <你那条分支名>          # 还在
git log --oneline origin/<目标>..<分支>    # 内容也全在
```
⇒ **不用重建 worktree**，直接从主仓用**显式 refspec** 推出去：
```bash
git push git@git.tap4fun.com:x3/gdconfig.git <分支>:<分支>
```
显式 refspec 的好处＝**不切分支、不碰主仓工作区**（主仓常年停在别人的分支上且有未提交改动）。
同理 `git log` / `git show <分支>:<路径>` 都能照常读那条分支的内容。

☠ 反过来的教训：worktree 随时可能被清，所以**跑完就 push，别把成果只留在 worktree 里**。

## 💾 C 盘满了还要改一个文件：稀疏 worktree（2026-09-08 实证）
x3-project 一个完整 worktree 要 **0.6~6 GB**，C 盘满时 `git worktree add` 直接
`error: unable to create file ...: No space left on device` —— **而且会留下半成品**
（`git worktree remove` 报 `is not a working tree`，得 `rm -rf` + `git worktree prune` 收拾）。

只改一两个文件时用稀疏 worktree，占用降到几 MB：
```bash
git worktree add --no-checkout ../wt-<短名> -b <分支> origin/<base>
cd ../wt-<短名>
git sparse-checkout init --cone
git sparse-checkout set client/Assets/Scripts/UI/Hero    # 只要这一个目录
git checkout
```
☠ **同名分支残留**：上一次失败的 `worktree add` 已经把分支 ref 建出来了，重试会报
`fatal: a branch named 'xxx' already exists` —— 先 `git branch -D <分支>` 再重来。
☠ **代价**：签不出的目录 = 看不到，`grep` 会假性 0 命中（本次查 `HeroMeta.IsHeroSkinVisibleInList` 就扑空了），
要读稀疏范围外的文件用 `git show origin/<base>:<path>` 或 `git grep <pattern> origin/<base> -- '*.cs'`。
☠ **跑不了构建**：Unity 编译需要全量工程 ⇒ 稀疏 worktree 里改的代码**只能静态审计、无法编译验证**，
交付时必须在 MR 描述里写明这一点（别默认"改得小就没事"）。

## 🪤 判「残留目录是空壳还是有内容」：**禁用 `find -maxdepth 1 -type f`**（2026-09-08 我误判过一次）
sparse worktree 的残骸**顶层往往只有目录**（如只 checkout 了 `server/`），
`find <dir> -maxdepth 1 -type f | wc -l` 数出来是 **0 或 1** ⇒ 会被判成「空壳，随便删」。
实际：`C:\X3\wt-interact-affix` 顶层 1 个文件但**全量 3,911 个**；
`C:\X3\x3client-merge-df-20260901` 顶层 1 个但**全量 5,194 个**，各含完整 `server/` 树。
✅ **一律用全量**：`find <dir> -type f | wc -l`。

## ✅ 全量验证「这个目录的内容是不是都在仓库里」——批量 hash 姿势（秒级，别抽样）
残骸目录**没有 `.git`** ⇒ 用不了 `git status`，也就无从知道有没有未提交工作。
这时唯一可靠判据是逐文件比内容，用**批量**接口（逐个调 git 会慢几十倍，抽样又不可靠）：
```bash
cd <仓库根>                     # 用仓库的 .git 来算/查 blob
find "<残骸目录>" -type f > /tmp/fl.txt
git hash-object --stdin-paths < /tmp/fl.txt > /tmp/hl.txt
cut -f1 /tmp/hl.txt | sed 's/$/ /' | git cat-file --batch-check | grep -c missing
```
`missing` 计数 = **独有内容的文件数**。为 0 ⇒ 每一个文件的内容仓库里都有 ⇒ 删除零损失。
实测 3,911 和 5,194 个文件都是 `独有 0`，据此才动手删。
⚠️ **别用「抽 25 个 .cs」代替全量**——抽样过了不代表没有独有的二进制/产物文件。

## ★删完复核：`ls-remote` 查不到分支 ≠ 丢了东西（2026-09-09 我自己报了个假警报）

一次清掉 11 个 worktree 后复核，10 个分支里有 8 个 `git rev-parse origin/<分支>` / `git ls-remote --heads origin <分支>`
**都查不到**，我第一反应打了「🔴 只在本地！」。**全是假警报**，真因有三种，按顺序排除：

| 现象 | 真因 | 怎么确认 |
|---|---|---|
| `rev-parse origin/<b>` 无 | 本地远端镜像不全（有些仓 fetch refspec 不含 `feature/*`） | `git config --get-all remote.origin.fetch` 看是不是 `+refs/heads/*:refs/remotes/origin/*` |
| `ls-remote` 服务器上也没有 | **MR 合并后 `remove_source_branch=true` 自动删了源分支** | 查 MR `state`；本次 `!654/!655` 已 merged、`merge_commit_sha` 有值 |
| 本地 ref = 当时的目标分支 tip | **该分支压根没有自己的提交**（空壳 worktree） | `git rev-parse <b>` 等于当时 `dev_festival` 的 sha |

⇒ **终极判据永远是「目标分支上的实际内容」**，不是分支存不存在、不是 MR state：
```bash
git fetch origin <target>
git show origin/<target>:tsv/Reward__Reward.tsv | awk -F'\t' '$2==<我的组号>{c++} END{print c}'
```
本次两侧都查到 **16/16 行 + ChainPack 顺序正确**，才确认零损失。
（同族规律另见 `workflow_x3_protected_branch_mr` 的「MR 被关 ≠ 内容没进去」段。）

## ☠ 澄清一个容易慌的点：`git worktree remove` **不删 commit**

只删工作目录；**本地 branch ref 仍在 `.git` 里**，随时 `git worktree add <路径> <分支名>` 就能把工作区变回来。
所以「有自己提交的分支」删 worktree 是安全的（本次 3 个这种，sha 都还在）。

⇒ **真正会永久丢的只有「未提交的工作区改动」**（`--force` 会连带删掉）。
所以删除判据的核心就一条：**未提交改动 = 0**；有纯本地提交的也建议保留（免得后人找不到），但那不是丢数据。

## 实测收益参考

一次清 11 个（gdconfig 10 + x3-project 1）⇒ **C 盘 18.3 GB → 27.1 GB，回收 8.8 GB**。
gdconfig 单个 worktree ≈ 950 MB；x3-project 的差别很大（稀疏的只 5~170 MB，全量的上 GB）。
☠ 对全量 x3-project worktree 跑 `du -sm` 会**超时**（10 分钟没跑完），别为了统计大小卡住流程。

## 🪤 判「删没删掉」用 `grep <名字>` 会被**前缀**骗（2026-09-09 误报一次）

删完循环里用 `git worktree list | grep -q "<name>"` 判成功，
结果 **`wt-moonveil-code` 命中了要保留的 `wt-moonveil-code-qa`** ⇒ 误报「✗ 仍在」。
我以为 11 GB 那个没删掉，去重跑才看到 `fatal: 'C:/X3/wt-moonveil-code' is not a working tree`＝早删了。

✅ 精确匹配，两种都行：

    git worktree list | awk '{print $1}' | grep -qx "<完整路径>"
    git -C "<路径>" rev-parse --git-dir >/dev/null 2>&1 || echo 已删

☠ 凡是 worktree 名/分支名/ID 带公共前缀的场景一律精确匹配 —— 同一天我还被
`grep -c 'TXT_Pack_Name_2111[2345]'` 的子串匹配骗过一次（想数 18 个包名，实际命中 25 行）。

## ☠ 清 worktree 会顺带毁掉两类「不在 git 里」的东西（2026-09-09 各中一次）

1. **导表产物**：删掉 `gdcfg-qa-latest` 后，`temp_dev/ProtoGen/*.bytes` 也没了 ——
   随后要复核本地服配置就没有源可比。**同步/复核没做完别删导表用的 worktree**
   （补救：`client/Assets/Res/Config/ProtoGen/` 里永远有一份 git 版本可当源，
   见 [[reference_x3_local_server_truth]] 的「同步源应该用 client 侧」修正）。
2. **我自己刚建的备份目录**：`_protogen_backup_<时间戳>/` 放在 `C:\x3-project\` 根下，
   属于未跟踪目录 ⇒ 被并发会话的清理/`git clean` 连带清掉了。
   **备份别放在会被清理的仓库根目录下**，放 scratchpad 或带 `.gitignore` 的固定位置。

## 🔑 清完必查：`x3-project` 主仓有没有被切分支

本次清理期间主仓从 `feature/anniv-fund-bg-assets-20260909` 变成了 `qa`（并发会话切的）。
后果：`client/.../ProtoGen/*.bytes` 是 **git 跟踪文件** ⇒ 被恢复成新分支的版本，
而服务端两份不受 git 管、还是手工同步进去的 ⇒ **客户端与服务端配置脱节、零报错**。
⇒ 清完 worktree 顺手 `git -C C:/x3-project rev-parse --abbrev-ref HEAD` 对一眼；
变了就重跑 `KB\方法论\tools\x3_local_sync_config.py`（默认模式即修）+ `!gm ReloadGameServer`。


## 🪤 盘满时 `git worktree add` 失败会留下「三不管残骸」（2026-09-21 实证）

C 盘只剩 177MB 时 `git worktree add`（全量 checkout）中途 `fatal: cannot create directory ...: No space left on device`。
此时状态是**半成品**：

- **worktree 没注册**（`git worktree remove <路径>` 报 `fatal: '...' is not a working tree`，`worktree prune` 也清不掉）；
- **但本地分支 ref 已经建好了**（`-b` 那个分支真存在）；
- **目录里有半棵树**（本次恰好也没落盘，但不保证）。

⇒ 收尾必须三刀齐下，只跑 `worktree remove` 会以为清干净了其实留着分支：
```bash
git worktree remove --force <路径> 2>/dev/null   # 大概率报 not a working tree，忽略
rm -rf <路径>
git branch -D <那个 -b 建的分支>
git worktree prune
```

## 📏 体积锚点更新（2026-09-21）

`x3_worktree_triage.py` **默认只扫 `C:/X3/gdconfig`，不会自动扫 x3-project** —— 必须显式再跑一遍
`python x3_worktree_triage.py C:/x3-project`，否则只看到 0.9GB 可回收、漏掉真正的大头。
本次：gdconfig 侧可回收 0.94GB（1个），x3-project 侧 **12.77GB**（1 个全量 12.68GB + 3 个 sparse 各 0.03GB）。
一次清 5 个：**C 盘 177MB → 14GB**。再次印证「空间大头只在 x3-project 全量 worktree」。

## 🪤 2026-09-22 补：清 worktree 腾不出空间时，**真正的大头是主仓 `.git`，不是 worktree**

本次 C 盘 5.8G/477G，跑 `x3_worktree_triage.py` 两个仓，全部「可安全删」加起来只有 **~4 GB**。
实测各处占用（PowerShell `Get-ChildItem -Recurse | Measure-Object Length -Sum`，别用 `du`）：

| 目标 | 占用 | 拆解 |
|---|---|---|
| `C:\X3\`（**老仓，09-22 已废弃**） | **36.1 GB** | `gdconfig\.git` 一个就 **28.7 GB**，9 个 sparse worktree 才 7 GB |
| `C:\x3-project\` | 85.4 GB | `.git` **54 GB** + client 26 GB |
| 全部 sparse worktree 合计 | ~4 GB | 清干净也就回血 4 G |

⇒ **规矩：接到「盘爆了清 worktree」先量一次主仓 `.git`**。worktree 体检工具只算工作目录体积，
天然看不见 `.git`——照着它的「合计可回收」去清，会清完发现指针没动。
盘真爆时的优先级：① 废弃老仓整棵删（36G）② 活仓 `git gc` / `lfs prune` ③ 才轮到 worktree。

### ☠ 报清理方案时必须把「老仓 gdconfig」和「真源 gdconfig」显式区分
`C:\X3\gdconfig`（废弃老仓）和 `C:\x3-project\gdconfig`（真源子树）**同名**。
本次只写了「删 C:\X3 回收 36G」，用户当场以为要删的是真源配置仓（"是x3-gdconfig没了吧"）。
⇒ 写清单时两个路径必须同屏并列 + 标注「老仓 / 真源」，别只写一个路径让人自己分辨。

### ✅ 活跃度闸生效实例
`x3p-wt-wcshovel` HEAD mtime **8 分钟**、`x3p-wt-digpack` **54 分钟** —— 三步判定全绿但按
「HEAD mtime < 60 分钟一律跳过」剔出删除名单（周年庆 W4 周卡/海底探秘文案正在跑）。这条闸不是摆设。

## 2026-09-23：老仓 C:\X3\gdconfig 整仓已删
老仓那套 gdconfig worktree 判定以后用不上了，只需清 x3-project 的（`x3_worktree_triage.py --repo C:/x3-project`）。
本次清了 5 个 x3p-* worktree + 4 个本地分支，回收约 5G。

## 2026-10-09 补：藏在 `~/.config/superpowers/worktrees/` 的孤儿大头 + 无 .git 残骸怎么验
- `git worktree list` 只有 8 个、可回收才 6G，真正大头是 **`C:\Users\linkang\.config\superpowers\worktrees\x3-project\<name>`**（superpowers skill 开的 worktree，`.git` 丢了成孤儿，单个 8.7G/6.5 万文件）。⇒ 盘爆时**除 `C:\x3p-wt-*` 外必扫这个目录**；`C:\x3-voyage-mcp*`/`x3-wt-*` 那批残骸都只有几 MB~370M，不值得花时间。
- 无 .git 的残骸验独有内容：临时 index 比对远端分支，不用逐文件 diff：
  `GIT_INDEX_FILE=$TEMP/i git read-tree origin/<分支>; GIT_INDEX_FILE=$TEMP/i git --work-tree=<残骸> add -A --dry-run | grep ^add`
  （`remove` 行=残骸里缺的，无所谓；`add` 行=残骸有而远端不同/没有的。exe/jar/.githooks 是常驻噪音。）
- 本次 herocard 残骸 42 张 HeroCard PNG 与远端 LFS oid 不同 → 先备份到 `KB\产出-本地化与美术\X3\_herocard_残骸备份_20260920\` 再删。C 盘 1.2G → 38G。
- 用户在 C 盘爆时明确说过「检测好了直接删」——三步判定全绿 + HEAD mtime ≥60 分钟的直接删，不再逐个问。

## ⏰ 已自动化（2026-10-09）
计划任务 `ClaudeWorktreeAutoClean` 每小时 :15 跑 `KB\方法论\tools\x3_worktree_autoclean.py`：只删「triage 判安全 + HEAD/logs/HEAD 都闲置≥120分钟」的，删前抢救 ignored 小文件（`worktree remove --force` 会连 .gitignore 的 _tmp 脚本一起删，preorder 实测丢过），孤儿目录只报不删。手动清理前先看 `KB\_自动流水\worktree清理\worktree清理_latest.md`。

## 🔧 2026-10-12 盘爆实况：worktree 已不是大头，先查 Temp
C 盘剩 0.6G，x3-project 只挂 3 个 worktree（共 ~6G 且都在用），C:\ 下十几个散落残骸合计 <1G。
真正大头在 `%TEMP%`：**`x3_protogen_bak` 10.8G**（本地灌配置前的 ProtoGen 快照，每份 0.12G，攒了 163 份）+ **`Temp\claude\C--Users-linkang` 14G**（各 session 的 scratchpad，大头全是当天在跑的 session，别动）。
处置：protogen 快照删 2 天前的（143 份），session 目录删 >2 天没写过的（211 个，只 0.28G）⇒ 0.6G→10.2G。
☠ 删含 junction 的 Unity 壳目录（如 x3-voyage-mcp3/4/5）先 `cmd /c rmdir <junction>` 逐个解链再删目录，**别直接 rm -rf**——其中一个 Library 指向 E:\CodexTempKeep，跟进去会删真数据。
⇒ 下次「盘快炸了」顺序：`df` → worktree triage → **Temp 顶层体积排序** → x3-project `.git`（13.9G pack，gc 要临时空间，盘满时别跑）。
- 2026-10-13 第二轮：隔夜又掉 8.6G（0.6→10.2→1.6G）。`x3_protogen_bak` 一天又攒 25 份（~1.5G/天，每次灌本地配置都备份一份），保留最新 5 份删其余。判「session 还活着」看 `~/.claude/projects/<proj>/<sid>.jsonl` 的 mtime，**别看 scratchpad 的 mtime**（b0076eba 的 scratchpad 停了 15h，对话记录却 1h 前还在写）。活着的 session scratchpad 不碰（一产物一 agent）。
- 2026-10-13 第三轮：我还在体检，worktree 的主人会话（远航赛 b0076eba）已经在同一分钟里先备份到 `D:\x3_backup\regatta_wt_20261013\` 再删掉了。⇒ **删别的会话的 worktree 前，先 grep 各 session jsonl 里有没有它的路径、最后写入时间**（命令见本文上一节判活法）。主人会话还活着就让它自己清，它知道哪些未提交文件要备份。

## 🏆 2026-10-13 第四轮：真正的大头是 LFS 缓存（16G→62G）
- **`C:\x3-project\.git\lfs` 41G**：历史上拉过的每个大文件版本都留在本地。`git lfs prune --verify-remote` 一次删了 13017 个对象、腾出约 30G（会先确认远端有备份才删；当前所有 worktree 正在用的版本和没推送的内容都会保留）。先跑 `--dry-run` 看能腾多少。本机 `lfs.fetchrecentrefsdays=0`，所以只保留当前检出的版本。
- 量体积用 PowerShell 的 `Start-Job` 并行跑 `robocopy <dir> C:\__nonexist_dst /L /S /BYTES /NFL /NDL /NJH /XJ /MT:8`，然后解析 `Bytes :` 那一行；几十 G 的目录几分钟就能量完。☠ 别用 du（会超时）；☠ Bash 里 robocopy 的目标写 `NUL` 会失效；☠ PowerShell 命令里同时有 robocopy `/E` 和 Remove-Item 时会被安全闸拦下，要拆成两条。
- 其他大户（当时测的）：ADHD_agent\.git 21G（**全是松散对象、零 pack**，跑 gc 能压，但要临时空间）、`.codex` 21G（个人环境，别碰）、hiberfil.sys 13.7G（`powercfg /h off` 要管理员权限）、uv 缓存 13.6G（有进程在用时 prune 会等锁超时）、npm-cache 8.4G（`npm cache clean --force`）、Unity Library 15.8G（能重建但要几小时，别动）、GRFal返图台账 7.6G（有 2192 个文件进了 git，搬走要改路径，待定）。
- 残骸：`C:\Users\linkang\x3-mr-clone-20260923`（索引坏，10.8 万个暂存删除）、`ADHD_agent\scratch\` 下 8 月的推送/恢复克隆 ⇒ 删前先把独有小文件备份到 `D:\x3_backup\cleanup_20261013\`。
- ADHD_agent\.git 21G 诊断（10-13）：`gc.auto=0`，7.4 万个对象全是松散的、从没打包过；99% 还挂在历史提交上，gc 删不掉多少。大头是竞品抖音 mp4（70~180MB/个）、单文件版 HTML 的多个版本（~80MB/份）、误提交的 `worktrees/x3-frost-runtime-dk-*`。方案 A=把 .git 搬到 D 盘（C 盘留一个指向它的 gitfile）、B=gc 打包、C=.gitignore 挡住大文件；用户还没选。

## 2026-10-19/20 x3-project 13 个 worktree 盘点补充
- 三步判定之外加第 4 维 **MR 状态**（GitLab API `merge_requests?state=all&source_branch=<分支>`）：merged/closed+干净+0 本地提交=删；MR opened=留（还在审）。
- 🪤「仅本地提交=0」≠ 分支在远端：hwfx 分支远端根本没有（提交是别的分支带上去的），但有未提交 prefab ⇒ 靠「未提交改动」那一维兜住，别只看提交。
- `.githooks/*` 四个 M = git-lfs 建 worktree 的已知噪音（见 W:repo_dirty_triage），不算真改动。
- 盘点脚本（一次性，逐 worktree 输出 中间态/改动/未跟踪/仅本地提交/sparse/最后提交）：先用 KB 现成 `worktree_triage`，它不够再补 MR 维度。

## 2026-10-21 x3-project worktree 一键体检（列「保留/删除」清单前先跑）
逐个输出：分支 / 远端有没有同名分支 / 未推提交数（`git log HEAD --not --remotes=origin`）/ 改动数（`status --porcelain -uno`）/ 冲突 / 中间态（MERGE_HEAD 等）/ sparse。再补两项判据：
- **还在不在用**：看 `git -C <wt> reflog -1 --date=format:'%m-%d %H:%M'`（最后一次 commit/checkout）。☠ 别用 index 的修改时间——体检时跑的 `git status` 会刷新它，10-21 我据此误判 qhome/regatta-mr「今天还在用」。
- **删 worktree 不丢「未推提交」**：只要提交挂在本地分支上，`worktree remove` 后分支 ref 还在。真会丢的只有未提交改动 + detached HEAD 上没挂分支的提交（先 `git branch <名> HEAD` 存一下再删）。
- **MR 结没结**：GitLab `merge_requests?source_branch=<分支>&state=all`；merged/closed 且未推=0 才进「建议删」。
- 只改了 `.githooks/*` 的改动 = sparse checkout 副作用，不算有效改动；未提交的资源改动要和目标分支已合版本比一下，旧版才可弃。

## 2026-10-21 盘点：TEMP 才是大头（34G > worktree 可回收 8G）
- C 盘只剩 2.1G 时一盘点：`%LOCALAPPDATA%\Temp` 有 **34G**，其中 `claude\C--Users-linkang\<会话id>\scratchpad` 占 16G（🔴更正：真正闲置的只有 2.9G/24 个会话；13.1G/8 个会话 1 小时内还在写，最大的 8.7G 是在跑会话的录屏帧 flowH 和 bld_* 构建副本），`x3_protogen_bak` 5.3G（36 份），`x3_cfg_bak_*` 16 份 3.4G。
- triage 判成「可删」的 7 个 worktree 里有 5 个 HEAD/reflog 都在 60 分钟以内（有并行 agent 在跑），真能删的只剩 2 个，合计 3.4G。⇒ **腾空间先量 TEMP**，worktree 只是顺手清。
- 量 TEMP 用 PowerShell `Get-ChildItem -Recurse -File | Measure-Object Length -Sum`；bash 的 `du -sh` 90 秒就超时，而且还不报错。
- 不在 `git worktree list` 里的 `x3*-wt-*` 残留目录（paysignfix/push2/regatta-rw/regatta-title）根目录可能有 `_ac_merge_analysis.html` 这类临时分析文件，删之前先复制出来。
- ☠**判会话目录闲没闲，看目录里最新文件的 mtime，不看目录本身的 LastWriteTime**：目录 mtime 只在子项增删时更新，实测目录显示 294 小时没动、里面 0.2 小时前还在写。按目录 mtime 判，差点把 13G 活跃会话的产物当垃圾删掉。活跃会话里可能有还没落库的成品（例如黑五互动 SBS 视频、猜酒杯动效录屏 html），一律不碰，等它们收工自己归档。

## 2026-10-22 盘爆（98M）实况：0.1G→12.2G
顺序照旧：`x3_protogen_bak` 39 份留新 5 删 34（+5.2G）→ `git lfs prune --verify-remote`（只 +0.3G，10-13 清过一轮后存量已小）→ 闲置>48h 的会话目录 20 个（+2.7G，判闲=目录内最新文件/jsonl/目录三者取最新）→ worktree 3 个（+3.8G）。worktree 判活除 reflog 外再加一刀：**在活会话 jsonl 里看该路径最后出现的行号是不是贴着文件末尾**（141b42c9 在最后 4 行里还在提 bf202611/bf-i18n/merge-nov ⇒ 跳过，哪怕 reflog 闲置 3~20h）。
- 10-22 续：worktree 全清后 25G。用户要 ADHD_agent 也腾点 ⇒ ☠**只搬一部分，别整块搬 `.git`**（我起手 robocopy 整个 21G .git 去 E，被用户叫停「搬部分，不要全搬」；E 上残留 `E:\ADHD_agent_git` 半份，删除被安全闸拦，留给用户手删）。实际做法＝`KB\方法论\tools\adhd_cold_move.py`：git 未跟踪 + 7 天没改 + 媒体类 → `D:\ADHD_agent_冷存\` 镜像目录，`_搬运清单.csv` 可 `--restore` 回搬（首跑 6124 个/12.66G）。
- ☠ADHD_agent `.git\index.lock` 从 08-28 起残留（0 字节），这两个月该仓 commit 全会失败；10-22 已报用户，未删，待用户定。
- ☠Bash `rm -rf C:/x3p-wt-*` 残留目录会被内置安全闸拦（判成系统目录），不可绕；这类非 git 残留（paysignfix/push2/regatta-rw/regatta-title）只能报给用户手删。
- 10-22 ADHD_agent 推送修复：08-17 起 PushADHD 每天失败（远端多 9 提交被拒 + 08-28 起 index.lock 残留 + 积压 14.4G 含误收的 `worktrees/x3-frost-runtime-dk-20260825` 整个 X3 客户端=公司代码，目标却是个人 GitHub）。修法：备份分支 `backup/pre-squash-20261022` → 去掉 worktrees/ 与 24 个 >50MB 文件重建成一个提交 → 拆 8 批 ≤1.5G（脚本 `KB\方法论\tools\git_split_push.py`）逐批推；`.gitignore` 加 worktrees/、大文件写 info/exclude；`~/.claude/scripts/push_adhd.ps1` 加「>50MB 退出暂存」。☠GitHub 单次推送 2G 上限，积压大了必须分批。
- ⏳10-22 分批推送进度：8 批推到第 3 批（远端 main=a21176c）时后台任务被 Claude Code 因系统内存不足停掉；剩 4~8 批（链在会话 scratchpad chain.txt：6aafa95a/de0435b9/8f9ee799/df85fffb/72a1d24a），续推＝`git push origin <sha>:refs/heads/main` 逐个推。18:00 自动推会一次推剩下约 6G 并失败（无副作用）。等用户说再续。

- ⚠️ 11-04 未查明来源的外部删除：C:\x3p-wt-siren-stage-v2-20261104（Claude b8550c9f）与 C:\x3p-wt-bf-special-cfg-20261104（linkang-eb）当天被整目录删除且 `git worktree` 记录被 prune，提交均已推远端未丢。应对：每次提交后立刻 push；WT 路径+稀疏检出参数写进案子 README 以便重建（`worktree prune` → `branch -f <b> origin/<b>` → `worktree add --no-checkout` → sparse-checkout set → `git checkout -f HEAD -- .`）。来源待查（计划任务/其他窗口清理脚本）。

- ✅用户 11-06：「推到远端的就该删」——已 push 到远端分支的 worktree 被清理是**正确行为**，不算事故；要实机/继续改时从远端分支重建（稀疏检出）。GUI 验收台账的 target 路径若指向已删 WT，验收时改指重建后的 WT 或主仓叠加路径。
- ☠ 2026-11-10/11 实撞：计划任务 **ClaudeWorktreeAutoClean**（x3_worktree_autoclean.py）按闲置时间自动删 C:\x3p-wt-*（连 .git/worktrees 登记一起清），11-10 21:15、11-11 05:15 两次删了在用的老虎机 WT（提交都已推，未丢）。**在用、会闲置几小时以上的 WT 放 D:\X3Worktrees\**，别放 C:\x3p-wt-*；发现 WT 消失先查该任务日志，别怀疑同事。

## 2026-11-12 自己的 worktree 会被计划任务自动清（不是有人误删）
- 计划任务 `ClaudeWorktreeAutoClean` 每小时跑 `x3_worktree_autoclean.py`：worktree **闲置超 2 小时 + 无未提交改动 + 提交都已在远端** ⇒ 连目录带 git 注册一起删（日志 `KB\_自动流水\worktree清理\autoclean_log.txt`）。
- 等 Unity / 等素材这类长空档后回来发现目录没了：分支和远端提交都在，`git worktree prune` 后原路径 `worktree add` 重建即可（sparse 的要重设 sparse-checkout）。
- 推论：有未提交的东西别跨长空档放着——它不会被清，但会一直占盘；该提交推送就提交推送。

- ☠ 盘满时 `git worktree add` 会报 `index.lock write error. Out of diskspace`：索引写一半，暂存区把整仓显示成删除（D）。**千万别在这时 commit**。腾出空间后不用删 worktree，原地修：`rm <主仓>/.git/worktrees/<名>/index.lock; git read-tree HEAD; git sparse-checkout reapply; git checkout -- .`，`git status` 恢复为 0 行即可。（2026-11-12 黑五视频搬 dev 时实际遇到）

## 11-17 补充（D/E 盘清理）
- ☠ 有几个目录里有指向主仓的 junction：`D:\X3RollbackSourceRehearsal_01a1a18e_20261105\client`→`C:\x3-project\client`，`D:\X3MainFreeze_01a1a18e_20261105_1648\files`→`C:\x3-project`，`E:\CodexTempKeep`（22 个）→C 盘 superpowers worktree。删之前先单独拆掉 junction，**禁止递归删**，否则会把主仓一起删掉。
- 判断 worktree「干净」时，忽略 `.githooks/*` 的 M：这是本机 install_hooks 改的，不是业务改动。只要还有其他未提交改动或未跟踪文件（比如 `.runtime_merge/`），就要列给用户确认。
- 全量盘点清单：`D:\_cleanup_inventory_20261117.md`，盘点脚本在当次会话的 scratchpad 里。

## ⏩ 11-17 起：清 worktree/过程目录先跑统一入口
`python C:\ADHD_agent\KB\方法论\tools\disk_cleanup.py scan`（三档清单，含所有盘的 x3-project worktree + D/E 过程目录 + junction 标记），`auto` 默认 dry-run。规则和判据见 `KB\方法论\三盘空间自动清理.md`；本文的三步判定/hook 噪音过滤/junction 先拆已固化进去。

- 11-17 补：C 盘 worktree 有未推提交或脏文件时，不要删，挪到 D 上「停放」：
  - 命令：`robocopy <wt> D:\x3wt_parked\<名> /E /MOVE /XJ`（/XJ 不跟随目录链接）；
  - 再按 junction 安全删掉源目录残留；
  - 最后跑 `git -C C:\x3-project worktree repair <新路径>`。
  - 分支、脏文件、提交都原样保留。服务端 junction 没有带过去，要编译时重跑 make-links。
  - 11-17 停放了 4 个（webactv 有 13 个未推提交、week3-mech、coupon-3740、regatta-tier），C 盘腾出约 7.5G。

## 11-18 主仓 LFS 存储已挪 E 盘（用户批）
- `git -C C:\x3-project config lfs.storage E:/x3-lfs-store`；robocopy /MOVE 24.61G，C 盘 4.56→29.26G。D 盘 worktree 共用 common dir 也指向 E。
- ☠E 盘断开/改盘符 ⇒ LFS 文件取不到（smudge 失败）；盘满先查 E。回退=搬回 .git\lfs\objects + unset lfs.storage。
