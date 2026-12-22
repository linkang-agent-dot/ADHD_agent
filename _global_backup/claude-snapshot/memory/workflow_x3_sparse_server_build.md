---
name: workflow_x3_sparse_server_build
description: X3 只改服务端 Hotfix 时用 D 盘 sparse worktree 编译+跑 Tests 的最小配方（不占 C 盘、不碰主仓），11-16 集卡册修复实测
metadata:
  node_type: memory
  type: workflow
  originSessionId: 314be278-eba8-4373-a1de-a61b5c653c3c
  modified: 2026-11-30T01:57:50.706Z
---

只改 `server/` 代码时，不必开全量 worktree（约 9.6 万文件，C 盘会爆）。11-16 集卡册 !5629 实测，sparse 版本约 140M：
1. `git worktree add --no-checkout -b <br> D:/X3Worktrees/<name> origin/<分支>`，然后 `sparse-checkout init --cone` + `set server client/Assets/Scripts/CSShared client/Assets/Scripts/CSSharedHotfix client/Assets/Scripts/Protos client/Assets/TFWCore/Script/Common client/Assets/TFWConfig/FrameworkProtos "client/Packages/com.tfw.protobuf@1.0.1"`。
2. ☠ `server/MakeLink.py` 建的是 symlink，非管理员会报 WinError 1314 ⇒ 改用 PowerShell `cmd /c mklink /J`，照 MakeLink.py 的 link_config 手工建 GameServer 那 8 条 junction。
3. `dotnet build server/GameServer.Hotfix/GameServer.Hotfix.csproj` 编过即可。要跑 `server/Tests` 时，再把 Tests.csproj 里 `Include="..\..\client\..."` 引到的目录 sparse add 进来（比如 TFWCore/Localization、CSShared/Game/*）。
4. ☠ 用 Bash heredoc 写 python 时反斜杠会被吃掉 ⇒ 用 `chr(92)` 代替。checkout 时 .githooks 会被 hook 改脏，提交前 `git checkout -- .githooks`，别把它提交上去。
**Why**：C 盘只剩 3.6G，主仓是共享的；纯 Hotfix 改动用 sparse worktree 就能做到编译和测试两道证据。
**How to apply**：纯服务端改动默认走这个配方；要改客户端或要实机验证，仍按 x3-local-server / 全量 worktree。相关 [[reference_x3_worktree_cleanup]]。
5. ☠（11-27 赛米拉 dev !6331）在 Git Bash 里跑 `git sparse-checkout set/add`，只在这一条命令前面临时加：`MSYS_NO_PATHCONV=1 git sparse-checkout set ...`。🔴**禁止 export**。不加的话，`/.agents/` 会被改写成 `C:/Program Files/Git/.agents/`，看着像设好了，其实没检出，DK 闸静默放行（验法：`ls -a`）。
   🔴11-27 事故：export 之后，新建 worktree 的路径 `/c/xxx` 被建成了 `C:/c/xxx`，`cd` 失败后 `;` 继续往下跑，sparse-checkout 落在共享主仓 C:\x3-project 上，约 14 万个文件被移出（当时 Unity 和本地服都开着）。用 `git sparse-checkout disable` 还原。
   **铁律**：①worktree 路径一律写 `C:/xxx` 形式；②`sparse-checkout`、`checkout`、`reset` 之前必须先跑 `git rev-parse --show-toplevel`，结果是 `C:/x3-project` 就中止；③多步命令用 `&&` 串，禁止用 `;`；建 worktree 的命令不能接 `| tail`，管道会吞掉失败的退出码。**误伤主仓怎么还原（实测 18.5 分钟，14 万个文件）**：①先 TaskStop 停掉原命令；②在没有 `GIT_LFS_SKIP_SMUDGE` 的 shell 里跑 `git sparse-checkout disable`；③核四项：`ls-files -t` 全是 H、`ls-files -d`=0、改动清单和事故前一致（事故前先导出 `status` 备份）、`info/sparse-checkout` 挪走；④当初在 sparse 列表里、带 SKIP_SMUDGE 检出过的目录，LFS 会留成指针，用 `git lfs checkout <逐个文件>` 补回（传目录不生效）；⑤Unity 别切焦点，交用户决定。另有两点：x3-config-export 的 `tsv_edit.py` 默认 repo 是**主仓** `C:\x3-project\gdconfig\tsv`，在 worktree 里改时每条都要把 `--repo` 放在子命令前面；`--no-checkout` 建的空 worktree，`git worktree remove` 要加 `--force`（工作区被当成全部删除）。⚠ rule_gate 的 x3-full-worktree 提示里写着「Git Bash 要先 export MSYS_NO_PATHCONV=1」，正是这次的诱因，待用户改。
6. ☠ LFS 检出（就算设了 `GIT_LFS_SKIP_SMUDGE=1`）也会把 `.githooks/post-checkout|post-commit|post-merge|pre-push` 改写成精简版。提交和推送前先 `git restore .githooks/`，否则推送走的是被删掉内容的 pre-push。新建分支基于 origin/xx 时会自动跟踪上游，记得 `git branch --unset-upstream`，防止误推目标分支。
7. ☠（12-01 异族配置支线）`--no-checkout` 建的 WT 设完 sparse 后，**禁用 `git checkout -f HEAD -- .`**：带 pathspec 的 checkout 无视 sparse，会把整个仓库往下写（当场把只剩 0.8G 的 D 盘写满到 0 字节）。正确做法是 sparse set 之后跑 `GIT_LFS_SKIP_SMUDGE=1 git reset --hard HEAD`（会遵守 sparse，实测只检出 4533 个文件）。开工前先 `df -h` 看盘；D 盘 12-01 只剩不到 1G，这次的 WT 改放到 `E:\X3Worktrees\`。
8. 🔴（12-01 leader 定）**所有子代理/执行窗口建 X3 WT 一律放 E 盘（`E:\X3Worktrees\`），且必须 sparse 检出**；派单模板的约束节必须写这一条。D 盘只留给已有 WT 和录屏过程稿。
9. ☠（12-01）x3-project 仓上**禁 `git log --all -S` / 不限路径范围的 `-S`/`-G`**：两条并行各吃约10G内存，全机只剩1.1G、所有窗口卡死。已知提交用 `git show <sha> --stat` / `git grep <词> <sha> -- <目录>`；必须 -S 时限定 `<base>..<tip> -- <路径>`；重型 git 不并行。派单模板约束节必写。
