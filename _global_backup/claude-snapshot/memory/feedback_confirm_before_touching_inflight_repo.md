---
name: feedback-confirm-before-touching-inflight-repo
description: 仓库里有未推送提交/WIP时，merge/rebase/pull前先把在途清单摊给用户确认处理方式，不要自行开搞
metadata: 
  node_type: memory
  type: feedback
  originSessionId: dd8529f5-e28c-4a9f-b119-d3347299de36
  modified: 2026-07-28T12:16:44.453Z
---

对**有在途工作的仓库**（未推送提交、stash、脏工作区）执行 merge / rebase / pull / reset 前，先列清单（哪些提交、哪些 WIP、各自会怎样）给用户确认处理方案，确认后再动。

**Why:** 2026-06-12 帮用户 pull x3-project client 时，本地有 11 个未推送的世界杯竞猜提交+WIP prefab，我 stash 完直接就 merge，被用户打断："现在已有在推送状态的东西，需要先跟我确认再处理"。在途提交是用户的工作资产，怎么合、何时推由用户决定。

**How to apply:** ① `git log origin/x..x --oneline` + `git stash list` + `git status -s` 三件套摊现状；② 给出方案（合不合/推不推/谁先谁后）等确认；③ 执行时明确承诺"不 push"之类的边界并遵守。授权范围精确对齐，同 [[feedback_ask_before_modifying_user_content]]。

**判 stash/WIP 该留该弃的客观判据（2026-06-18 拉 client 分支清 WIP 实测）**：别凭名字猜，用「内容是否已落地 HEAD」判冗余——① 逐文件比 stash 态 vs HEAD 态：`git diff --quiet "stash@{N}:<file>" "HEAD:<file>"`（无 diff=该文件已在 HEAD，冗余）；② stash 加的内容可能经**别的路径**已进 HEAD（如客户端 DK 经 gdconfig/DK 流程提交），用 `git grep -l "<关键标识>" HEAD -- <dir>` 确认；③ 拉分支前 `git diff --stat HEAD..origin/<br>` 看待拉提交是否覆盖你本地改动文件（覆盖=本地那份要么先弃要么会冲突）。**全部冗余的 stash 仍属用户资产**：报「内容已在 HEAD + reflog 兜底 ~90 天」并**等用户点头再 `git stash drop`**，不擅删（同 [[feedback_ask_before_modifying_user_content]]）。当前活/没落地 HEAD 的（如新加的图标注册 + 实体 PNG 在）→ 判**保留**。

🔴**反向失误：「摊清单」不等于「不敢动」——冲突集要算，不能凭感觉（2026-07-28 用户质疑"为啥不能直接拉，很奇怪啊"）**。当时 x3-project 有 52 个在途改动，我看到 16 个 i18n bytes 是 `MM` 状态、判断"pull 会盖掉别人在途工作"，就退回到「只 checkout 需要的 2 个文件」这种打补丁做法，还连着两轮这么干。用户一句话点破。**实际算一遍才发现：52 个本地改动 ∩ 31 个远端改动 = 只有 2 个文件重叠，而且那 2 个恰恰是我自己手工 checkout 造成的**；那 16 个 i18n bytes 早已变干净、根本不在冲突集里。还原掉自己造的 2 个，`git merge` 零冲突、51 个在途改动一个没伤、本地未推送的提交也保住（merge 不是 rebase）。
- **判据（一条命令，别再凭感觉）**：`comm -12 <(git status --porcelain | awk '{print $NF}' | sort -u) <(git diff --name-only HEAD..origin/<分支> | sort -u)` —— 输出为空=可放心 merge；有输出=只需针对这几个文件决定取舍。配合 `git rev-list --count origin/<br>..HEAD` 看本地是否领先（>0 则是 merge 不是 ff，本地提交会被保留）。
- **教训**：在途改动多 ≠ 不能同步。摊清单的目的是**拿数据做决定**，不是拿"可能有风险"当理由退回低效路径；打补丁式地挑文件同步反而会制造出新的不一致（我 checkout 的那 2 个文件后来就成了唯一的冲突源）。同 [[feedback_known_flaky_path_fallback_first]] 的反面：那条讲"别选已知不稳路径"，这条讲"别把稳妥路径想象成不稳就绕开"。

**反向坑（2026-06-12 同日实测）：并行 Claude 会话会把"我"的未提交改动当无关 WIP 暂存掉**。症状=改完没提交的文件突然"working tree clean"+ 内容回到旧版、自己的 check 全绿（其实跑在被还原的文件上=假干净）。第一反应查 `git stash list`（对方通常起名"WIP-xx(非本次)"），用 `git checkout 'stash@{n}' -- <我的文件>` 只取回自己的文件，别 pop 整个 stash（里面混着对方已另行提交的行，pop 会撞）。预防：同仓多会话并行时，改完尽快 commit（哪怕分两笔），别让改动裸奔在工作区。**2026-06-24 第3次复现**（gdconfig dev_festival 落大富翁成就礼包：Pack/Reward 写完没即提交，被另一 agent 一串 deepsea commit 整段回滚，只有写在其后的 i18n 幸存）→ 升级为硬规则：**X3 共享分支落表，每写完一张表立即 `git add+commit`，不跑完全部表再统一提交**。**2026-06-24 用户给出更强隔离法=独立 worktree 传配置**：主仓(`C:\x3\gdconfig`)被别的 agent 频繁切分支(实测它在`dev`、还有`gdconfig-pengran`他人worktree)，所以**自己开 worktree 改+推**最稳：`git -C C:\x3\gdconfig fetch origin dev_festival` → `git worktree add -b <临时分支> C:\x3\gdconfig-wt origin/dev_festival` → 在 wt 改 tsv+commit → `git push origin <临时分支>:dev_festival`(FF推到目标分支) → `git worktree remove --force` + `rm -rf` 清理(注意worktree会触发后台xlsx重建占目录,remove报"not empty"就手动rm)。我的工作树与他人完全隔离,对方切分支/reset 动不到我的改动。jolt_verify 从远端分支导表,与本地worktree无关。


## ★ 但「摊清单」≠「先不提交」——在途工作区里未提交改动必然丢（2026-08-26 实付代价）

我改完客户端 `.cs` + 跑完 editor 安装器落盘 prefab，因为同工作区混着别人的在途改动
（`UIHeroSkinUnit.cs`、一堆 `ProtoGen/*.bytes`、未跟踪的临时 png），**怕误提交别人的东西 → 就没提交**。
结果用户后来验收「没验收到」。`git reflog` 查出直接凶手：

    6b83e898  21:23  merge origin/dev_festival: Fast-forward
    5d5421d6  19:15  rebase (finish): returning to refs/heads/dev_festival

**`rebase` 和 `fast-forward merge` 都要求干净工作区** ⇒ 别人跑这两个操作时，
我那份未提交改动被清掉，`.cs` 和 prefab 双双回旧值、`git status` 干净得像什么都没发生。

### 判据
- **「怕误提交别人的东西」的正确解法是「只 `git add` 我那几个文件」，不是「整体先不提交」。**
  `git add <我的文件列表>` + `git commit`，别人的改动一个不碰 —— 这是可控的，而"先不提交"是不可控的。
- **改动有多步时（改代码 → 跑生成 → 落盘产物），第一步落地就先提交一次**，别等全部做完。
  本次重做即：改 .cs → **立刻提交** → recompile → 跑安装器 → 核对 → 再提交产物，不给被清掉的窗口。
- 判「这个工作区危不危险」看 `git reflog | grep -E 'rebase|Fast-forward'` 近期有没有 —— 有＝别人在活跃操作，
  未提交的东西随时没。

⇒ 与本篇原有规则并行：**动别人的东西前先摊清单（不变）；自己的东西做完立刻提交（新增）。**

## ★「只为看一眼」把自己的件临时落进别人在途的工作区 —— 按文件分三类处理（2026-09-07 周年表情实操）

**场景**：资源/配置都在自己的稀疏 worktree 里，但 Unity 工程只有一个
（`C:\x3-project\client`，当时在别人的 `feature/flashsale-open-fill-qa` 分支上、**128 个未提交改动 + 5 个 stash**）。
用户要在 Editor 里看效果 ⇒ 只能把件拷进那个工作区。**别整目录 rsync，按文件分三类**：

| 类别 | 判据 | 处理 |
|---|---|---|
| **纯新增** | 工作区里没有这个文件 | 直接拷，零风险（本次 12 个资源+meta）|
| **可安全覆盖** | `git hash-object <工作区文件>` == `git rev-parse <我的基线>:<路径>` **且** `git status --porcelain -- <路径>` 为空 | 拷（本次 2 个 DisplayKey `.asset`：验完才动，覆盖只是加我的条目）|
| **别人在改** | `git status` 显示 M | **禁碰**（本次 `Pack/ChainPack/ActvOnline.bytes` + 16 个 `i18n/*.bytes`）|

**共享清单类文件要外科手术，不要整份覆盖**：`ProtoGen/AllTableDataMd5.txt`（490 行 `<表>.bytes : <md5>`）
是别人也在改的**文本**文件 ⇒ 只把自己那几张表的行换成新 md5，其余原样保留。
二进制共享文件（`i18n/*.bytes`）**做不了手术** ⇒ 只能放弃，并**明确告诉用户这次能验什么、验不了什么**
（本次：图/动图/DK 解析/表里有行 ✅；名字空白、礼包界面 ❌）。

**动手前必做**：把要覆盖的文件先备份到 scratchpad（本次 `dk_backup/`），回退就是拷回去。
**动手后必做**：`git status --porcelain | wc -l` 对一下总数，确认别人的改动条数没少。

**⚠️ 稀疏 worktree 缺目录**：拷之前发现 `Res/Config/ProtoGen` 没 checkout ⇒
`git sparse-checkout add <路径>` 再 `git checkout`（LFS 内容会一并拉，大目录要等）。
不能用 `git show <ref>:<路径>` 取——LFS 文件拿到的是指针不是内容。

### ⚠️ 补：机器人回推过导表产物后，**本地 worktree 的 HEAD 还是旧的** —— checkout 出来是旧内容，不报错
本次实踩：jolt 导表的机器人往我的客户端分支追了一个 commit（`803919ff6c0`，含 ProtoGen + tableResInfo）。
我在本地 worktree `git sparse-checkout add ProtoGen` + `git checkout` 后去读 `Emoticons.bytes`——
**只有 79 条、没有我新增的 3 条**。原因不是导表没生效，而是**本地 HEAD 还停在我自己最后那个 commit**，
checkout 只是把旧树的文件铺出来，**没有任何报错**。
⇒ 从「跑过导表/被机器人回推过」的分支取产物前，**先 `git fetch` + `reset --hard origin/<分支>`**，
再用内容判据验一次（如 `Emoticons.bytes` 的条目数、DK 名出现次数），别只看文件存在。
同族规律：判「提交了没」跟 origin 比，见 [[reference_x3_repo_lfs_and_pipeline_pitfalls]]。
