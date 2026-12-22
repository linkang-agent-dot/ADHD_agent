---
name: workflow-x3-client-rebase-dirty-worktree
description: X3 client 仓在「有别人/别会话未提交改动 + Unity 编辑器开着」的工作区里 rebase 推分支的四个坑（autostash 与导表 bytes 冲突、Unity 改写 meta 卡 rebase --continue、编译报错是 stash 造成、jolt --help 会真触发构建）
metadata:
  type: feedback
---

X3 client 仓（C:\x3-project）工作区常年脏：别的案子/别的 agent 的在途改动（.cs / ProtoGen *.bytes / png）都没提交，Unity 编辑器还开着。在这种工作区里 `git pull --rebase --autostash` 推 dev_festival，2026-09-14 踩了四个坑：

1. **`git rebase --continue` 报「You must edit all merge conflicts and then mark them as resolved using git add」但 `git ls-files -u` 为空** → 真因是 rebase.c 的 `has_unstaged_changes` 检查：**Unity 在 rebase 中途重写了上游新加图片的 .meta（补 spriteID）**，产生未暂存改动。处置：把这几个 meta `git stash push -- <paths>` 挪走再 continue（事后 Unity 会再改回来，直接 drop 那个 stash）。
2. **autostash 回填失败卡成 `stash@{0}: autostash`** → 在途本地脏 `ProtoGen/*.bytes`（本地导表产物）与刚被 jolt 推上来的新 bytes 二进制冲突（UU）。处置：bytes 是生成物，一律 `git checkout HEAD -- <UU 文件>` 取导表产物为准，然后 **`git reset -q` 把 stash 回填时被 staged 的在途文件恢复成未暂存**（还原别人原来的工作区状态），旧 bytes 留在 stash 里不 drop、写进汇报让主人自己决定。
3. **Unity 突然满屏 CS0117/CS0103 别慌**：autostash 把在途 .cs（如 BubbleTipsConst.cs 新常量）暂存走了、而配套的 untracked 文件（ActivityMeta.FlashSaleBubble.cs）还在 → 编译必红。stash 回填后回焦 Unity 重编译即恢复；判据看 Editor.log 报错时间是否落在 rebase 时间窗内。
4. **`jolt_verify.py --help` 会把 `--help` 当分支名真的触发一次 Jenkins X3导配置**（已给脚本加了 `-` 开头首参直接打印用法的护栏）。另：导表 job 对 feature 配置分支 × code_branch=dev_festival 会**直接把 bytes 推到 client dev_festival**，所以配置 MR 还没合、client 分支就先有了新 bytes——推客户端前要再 fetch 一次 rebase。

**Why:** 这种工作区里每一步 git 的"报错文案"都不指向真因，按文案字面去找冲突会空转；先看 `git status -uno` 全量 + 判定谁改了（Unity/别 agent/自己）。
**How to apply:** 推 client 前先 `git status --short | grep -v "^??"` 把在途脏文件摊清单；rebase 全程别让 Unity 抢焦点（或先关掉）；bytes 冲突永远取导表产物；结束后 `git reset -q` 还原 staged 状态并把留下的 stash 写进汇报。相关：[[workflow_x3_protected_branch_mr]]、[[reference_x3_repo_lfs_and_pipeline_pitfalls]]、[[workflow_x3_auto_jolt_export]]。

5. **远端一下子领先上千提交（如 dev→dev_festival 大合并）且用户正开着 Unity/Play 时，禁止在主工作区 pull/rebase**——3000+ 文件换出去会触发大重导+域重载，极易复现情形 F 挂死。做法=「侧工作树推送」：
   `GIT_LFS_SKIP_SMUDGE=1 git worktree add --detach C:/x3-wt-push origin/dev_festival`（跳过 LFS smudge，几分钟）→ `git cherry-pick <本地提交>` → `git push origin HEAD:dev_festival` → `git worktree remove --force`。主工作区分毫不动；本地分支留着的同内容提交等用户空了再 `pull --rebase`，patch-id 相同会自动去重。（2026-09-15 挖孔 cb11275de3d 实测）
6. **`error: could not detach HEAD` 的真因 = 本地未跟踪文件会被上游新文件覆盖**（本次是 Unity 自动生成的两个文件夹 `.meta`，上游同名新增）。git 把「Please move or remove them」那段打在前面、`could not detach HEAD` 打在最后，只看尾行会以为是别的。排查命令：`git diff --name-only --diff-filter=A HEAD origin/<分支> | grep -Fxf <(git ls-files --others)`——注意用 **`--others` 不带 `--exclude-standard`**，文件夹 meta 可能在 .gitignore 里、带了就漏。处置=挪到 scratchpad 备份再拉（是 Unity 生成物，不是用户内容）。
7. 大拉取后从桥发 `AssetDatabase.Refresh` 会返 `ok:false`（编辑器忙、请求超时），但重导照样跑；判「跑完没」看 Editor.log 里 Refresh 之后的 `Start importing` 计数 + 最后一条 `Tundra build success` 之后 0 个 `error CS`。**编译完桥端口 21891 消失 + 进程 Responding=True = 域重载在等编辑器获得焦点**，不是挂死，让用户点一下 Unity 窗口即可（2026-09-15 拉 1561 提交实测：重导 2019 项约 8 分钟）。

8. **autostash 冲突 = 整包没还回去，不只是冲突那一个文件（2026-09-16）**：`Applying autostash resulted in conflicts` 后工作区只落了部分文件，其余（如同事在途的 Protos/social.cs）全留在 stash@{0}；而同事的**未跟踪新文件**（UIShareHeroSkinUnit.cs）不受 stash 影响仍在工作区，引用的类型却在没还回去的 stash 里 → Unity 报 `CS0246 type not found`，看着像"卡编译"。处置：`git stash apply stash@{N}`（先把挡路的本地改动 `stash push -- <files>` 挪开，apply 完再 `checkout stash -- <file>` 逐个取回），别 drop 任何 autostash。判据：`git stash show -p stash@{0} | grep <缺的类型>` 命中即是。

## 索引钩子搬来的要点（2026-09-18）
- bytes 冲突取导表产物。
- Unity 改 meta 会卡 `--continue`。
- `jolt --help` 会真触发一次导表。

9. **sparse worktree 里 `git checkout -B` 会被 `.githooks` 挡下，而且报错藏在中间（2026-09-22 实证）**：
   sparse-checkout 会把 cone 外的 `.githooks/post-commit|post-merge|pre-push` 显示成"被改"（副作用，不是你改的）。
   此时 `git checkout -B <新分支> origin/<目标>` 会 **`Aborting`**，但如果你把 checkout/cherry-pick/push 串在一条命令里，
   `Aborting` 会被夹在中间输出里 ——**cherry-pick 于是落到了旧分支上**，最后只看到 push 被拒的
   `non-fast-forward` 提示，极易误判成"远端又往前走了"。
   ⇒ **切分支前先 `git checkout -- .githooks`**；串命令时把 `git branch --show-current` 打出来核对落点。
   判据：push 被拒后跑 `git rev-list --left-right --count HEAD...origin/<目标>`，右边是个大数（几百）＝你根本没切过去。

## 不 rebase 也能提交：plumbing 直建提交（2026-09-23 实证，主仓 67 个脏文件 + 落后远端 314）
只提几个文件时根本不用碰工作区：`GIT_INDEX_FILE=<临时> git read-tree origin/<b>` → 每个文件 `git hash-object -w --path=F F` + `git update-index --cacheinfo 100644,<blob>,F` → `git commit-tree $(git write-tree) -p origin/<b>` → `git push origin <sha>:refs/heads/<b>`。前置：先验这些文件 `HEAD:F == origin/<b>:F`（否则会覆盖上游改动）。push 被拒=远端又动了，重 fetch 重建即可。pre-push 的 GUID 闸冷缓存 ~125s，看着像卡死其实在跑，别杀。
