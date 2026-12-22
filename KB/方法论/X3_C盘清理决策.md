# X3 C 盘空间清理决策

应急触发线：**C 盘空闲低于 5 GiB 才启动专项清理**，目标清到至少 20 GiB。未触发时，5 GiB 以上只盘点；一旦触发，本轮持续到达到目标或安全候选耗尽，不因中途回到 5 GiB 就退出。现有按过期时间运行的定时任务继续遵守它们已有的授权规则。每次新增删除范围前列出「保留 / 删除」路径和预计空间，按用户确认范围执行。默认不碰 `C:\x3-project\client\Library`、活动产物、活会话 scratchpad、正在使用的 worktree、`.codex` 和任何仓库的 `.git` 文件。

**2026-11-16现役入口已升级**：用户授权三个盘自动清理，已安装`CodexThreeDriveSpaceGuard`。当前策略与接管步骤统一见[三盘空间自动清理](三盘空间自动清理.md)：C低于10GiB、D/E低于15GiB时回收固定缓存/72小时旧导表输出/24小时闲置且真合入的干净工作树，目标C20、D/E30GiB；安全候选耗尽就停止。旧两套worktree任务已停用，日常拆帧任务保持启用。上面的5GiB线及下文“尚未自动化”的调度设计仅保留作历史人工应急背景，不再代表现役自动任务。全部恢复快照、主仓Git/Library及有改动工作树仍受保护。

## 历史上空间从哪里回来

| 时间 | 实际动作与结果 | 可复用结论 |
|---|---|---|
| 2026-10-13 | X3 Git LFS 约 41 GiB，`git lfs prune --verify-remote` 清 13017 个对象，约 +30 GiB | LFS 体积不等于可回收量，先 dry-run，再核远端；不可强删本地独有对象。 |
| 2026-10-22 | ProtoGen 快照留新 5、闲置会话目录、经体检的 worktree：C 空闲约 0.1→12.2 GiB | 当时 TEMP 和闲置 worktree 才是大头；活会话按文件与 jsonl 最新写入判定。 |
| 2026-10-27/28 | 经体检的 worktree 约 15 GiB，闲置会话与备份约 6.7 GiB：C 空闲约 4.2→26 GiB | 自动任务 `ClaudeWorktreeAutoClean` 与 `ClaudeDiskAutoPurge` 已覆盖这两类，先看最新报告。 |
| 2026-10-29 | 过期过程稿脚本报告 0.21 GiB，实际回收未单独核定；LFS dry-run 899 个/3.3 GiB，普通 `--verify-remote` 因 32 个远端缺失中止；改用 `--verify-remote --verify-unreachable --when-unverified=continue` 后安全删除 595 个、保留 305 个远端未确认对象，执行期间 C 空闲净增约 2.32 GiB。uv 缓存约 23.7 GiB、ADHD_agent `.git` 松散对象约 33.3 GiB，均未清。 | 先按**今天的可回收量**排序；遇远端缺对象可只清已核实部分，不能强删或照搬上次「清 20G」结果。 |

历史证据：`reference_x3_worktree_cleanup.md`、`reference_disk_migration_20260713.md`（共享 Claude memory）；本轮命令与容量快照见 `C:\ADHD_agent\KB\_自动流水\磁盘清理\空间诊断_20261029.md`；自动任务报告位于同目录与 `...\worktree清理\`。

## 每次先做只读盘点

1. `Get-PSDrive C,D` 记真实空闲；读取两份 `*_latest.md`。旧报告的收益不能算进本轮。
2. `python C:\ADHD_agent\KB\方法论\tools\disk_auto_purge.py --dry-run` 和 `python C:\ADHD_agent\KB\方法论\tools\x3_worktree_triage.py --repo C:/x3-project --json`。自动任务刚运行过且候选少时，不重复空跑。
3. `uv cache dir` 定位真缓存；量缓存体积并查 `uv.exe` / `uvx` 进程。当前 Unity MCP 由 3 个 `uvx` 进程提供服务。
4. 首次评估 LFS 删除范围时，`git -C C:\x3-project lfs prune --dry-run` 只给**候选值**；同一清理轮次内、24 小时内、仓库/远端/候选保护参数未改变且已有用户授权时，可复用该候选估计，直接执行带完整远端校验的命令。实际 prune 每次仍重新计算引用与候选并核验远端，不按旧对象清单删除。仓库或参数改变、跨轮次或估计过期时重做预览。`git -C C:\ADHD_agent count-objects -vH` 区分松散 Git 历史与普通缓存。仓库 `.git` 不进入自动删除名单。
5. `git worktree list` 与磁盘上的 `C:\x3p-wt-*` 比对；不在登记里的目录单列为残留，不按名字直接删。`~\.config\superpowers\worktrees\x3-project` 也要看。

## 避免重复扫描与反复失败

- 每轮只允许一个执行实例；调度器、手动运行和现有清理任务共享互斥约定。任务仍在跑时只显示进度，不再启动第二份；不自动抢删锁文件。
- 轻量检查只读空闲空间和已有报告，不递归扫描全盘。大目录容量快照复用最多 24 小时，并标注采样时间；只对拟执行的候选补测。执行前的路径、在用进程、worktree 改动与引用保护必须重新检查，不能复用昨天的安全结论。
- 失败按原因等条件变化：uv 在用则等服务退出；远端不可用则延后重试；本地独有对象继续保留；策略拒绝的路径记为人工处理，不换工具重试同一个删除动作。相同原因 6 小时内不重复重扫和弹同一条提醒。
- 每个阶段执行后复测空闲，达到 20 GiB 就停止。顺序可按“预计可回收量、执行耗时、是否打断工作”调整；先做短且安全的步骤，LFS 全引用扫描等长任务后置。安全候选耗尽则进入待处理状态，不无限循环凑目标。

## 按收益与风险执行

| 顺位 | 条件 | 动作 | 停止条件 |
|---|---|---|---|
| 1. 已授权过期过程稿 | dry-run 有候选 | 运行现有 `disk_auto_purge.py`；它只清旧录屏帧、闲置会话、旧 ProtoGen/配置备份 | 活会话仍在写、目录不是脚本白名单 |
| 2. uv 包缓存 | 缓存大于 5 GiB、确认允许重新下载依赖，执行前没有在用 uv/uvx 服务 | `uv cache prune` 先清无用项；仍缺空间且已授权全清时用 `uv cache clean`。**不用 `--force`**，让 uv 的在用检查生效；不为腾空间自动停 Unity MCP | uv 提示缓存正在使用、检测到 uv/uvx 服务、命令执行期间出现锁冲突 |
| 3. X3 Git LFS | dry-run 有候选 | `git lfs prune --verify-remote --verify-unreachable --when-unverified=continue`：只删远端验证存在的对象；缺失的留本地。记录实际 exit 与前后空闲 | 远端校验不可用；禁 `--force` 或 `--no-verify-remote` 来换空间 |
| 4. worktree | `x3_worktree_triage.py` 全绿、MR 已结、HEAD/logs 闲置至少 120 分钟且活会话不在用 | 交给现有 `x3_worktree_autoclean.py`，先抢救被忽略的小文件；残留目录另验独有文件 | 未提交改动、中间态、仅本地提交、活会话、删除策略拦截 |
| 5. npm 下载缓存 | 仍未达到空间目标、确认无 npm 安装进程 | 用 npm 自身缓存清理命令；后续需要时重下 | 正在安装或用户未确认该新增路径 |
| 6. ADHD_agent Git 历史 | 不是日常自动清理项 | 先测 `count-objects`、确认备份/临时空间，再单独评估 `git gc` 或冷热分层 | C 盘空闲不足以容纳打包临时文件、仓库有锁或有在途推送；绝不直接删 `.git/objects` |

低空间补充：`git count-objects -vH` 的 `prune-packable` 非零时，可先预览 `git prune-packed --dry-run`；确认无 gc/repack 并发，使用 [Git 官方 prune-packed](https://git-scm.com/docs/git-prune-packed) 只删除**已经存在于 pack 的重复松散副本**，不重打包、不回收独有对象、不直接手删对象文件。2026-10-30 实测清 8535 个副本，prune-packable 归零，阶段空闲净增约 1.00 GiB；详情见 `C:\ADHD_agent\KB\_自动流水\磁盘清理\空间诊断_20261030.md`。

uv 官方说明：缓存可由 [`uv cache prune` / `uv cache clean`](https://docs.astral.sh/uv/concepts/cache/) 管理，`uvx` 的可弃环境也在缓存中，后续会重建。Git LFS 官方 [`prune` 文档](https://github.com/git-lfs/git-lfs/blob/main/docs/man/git-lfs-prune.adoc) 说明 `--when-unverified=continue` 只继续删除已核实有远端副本的对象；加 `--verify-unreachable` 才会核验孤立对象。

## 收口口径

- 每项分别记录「目录逻辑大小、预计可回收量、命令报告删除量、执行前后磁盘空闲」。四项不得混用；uv 缓存可能通过硬链接与环境共享数据，23.7 GiB 的文件大小不代表保证释放 23.7 GiB。Windows 上以清理后的实际空闲为准。
- 有别的任务同时写盘时，空闲差值叫“本轮期间净变化”，不能全归因于本次清理；已删除对象/文件数量另列。脚本尝试删除但文件仍存在时，不计成功；非零 exit 的操作如有部分成功，逐项核验后记“部分完成”，不直接归零或报全成。
- `--dry-run`、命令排队和未经复核的非零退出不能当作已回收。uv 在用、LFS 远端缺对象或系统策略拒绝删除时，保留对应对象并报告具体路径与下一次可做条件；LFS 可继续清已验证部分。
- 低于目标但安全候选已经耗尽时，列出需要人决定的路径；不要为了凑 20 GiB 动 Unity Library、活工作区或 Git 独有数据。

## 减少后续增长（独立维护，不在盘满时临时改配置）

- Unity MCP 的已验证版本和依赖可评估固定版本，按维护窗口升级，减少反复缓存预发布版本；本轮发现 21 份 mcpforunityserver 版本，只能证明存在多版本积累，不能据此把全部缓存增长归因于它。改版本前必须验证 Unity 连接和工具调用，本轮未改。
- ADHD_agent 的 `.gitignore` / 暂存检查继续挡住 worktree 副本和大媒体误入 Git；这只能抑制新增，不能消除已有历史。33.3 GiB 松散对象单独安排维护窗口评估压缩，不能预先承诺能省多少，也不在低空间应急时跑 `git gc --aggressive` 或 `--prune=now`。
- 每次报告保留按日期的容量快照，比较 uv、TEMP、worktree、Git 历史四类的增长；使用历史记录找增长源，而不是每次从全盘重扫开始。
- 仅改配置/代码的 worktree 使用 `add --no-checkout → sparse-checkout set → checkout`。历史会话 `1dbe1122-3690-45c8-8ffd-b26a129977b8` 10-28 明确记录：先 reset 再设置 sparse 两次触发全仓 LFS 检出，22 GiB 空闲被吃满。防止无关全量检出比事后反复清理更有效。

## 接入自动执行前的实现检查

- 2026-10-30 已修既有两脚本的预览和报告：dry-run 使用独立 `*_preview_latest.md` / `*_preview_log.txt`，不覆盖正式执行报告；worktree 预览不复制 ignored 备份、不执行 `worktree prune`。实际 worktree 解除注册后如有目录残留，仅报告，不另行删除。
- `disk_auto_purge.py` 旧版忽略目录删除错误后累计全量预扫描体积的问题已修：完整删除后才计成功体积，失败/部分完成路径单列。历史 0.21 GiB 仍只作旧版脚本报告值，不追认实际收益。目录逻辑大小仍不等于物理回收量。
- 验证：`python C:\ADHD_agent\KB\方法论\tools\test_cleanup_reporting.py` 的4项回归通过；两脚本各真实预览一次 exit0，正式报告与执行日志SHA-256均保持不变。改动前脚本保留在 `tools\backups\cleanup_reporting_20261030\`。
- 未新增应急调度器或扩大删除白名单。应急入口仍需持久化 `idle/running/waiting/completed` 状态、触发时间、互斥标记、阶段结果及重试条件；<5 GiB触发、20 GiB目标及失败冷却不能冒充已自动实现。
- Git 维护遵循 [Git 官方 gc 文档](https://git-scm.com/docs/git-gc) 的并发与对象保护要求；自动应急流程不执行激进回收。新增删除类别仍须先确认清单，已有授权不重复询问。

## 每日无人值守 worktree 清理补充（2026-11-05）

每日任务以当轮用户口径为准：24小时内任意子项写入即保留，只用普通 `git worktree remove`，远端完整SHA一致后才移除；ignored文件先逐字节备份并核SHA。进程占用复核应运行落盘脚本，避免here-string工具shell把自己的检查代码中的候选路径误报为占用，不得笼统忽略其他进程。固定日报入口为 `CodexMemory/logs/daily_worktree_cleanup_YYYYMMDD.md`；11-05实例保留3776个ignored文件、移除1个WT，完整恢复映射见当日日报及其manifest。备份仍受保留规则保护，不自动再清。

2026-11-07：现役只读盘点器为 `CodexMemory/scripts/worktree_safety_inventory.py`，路径缺失先记跳过；D盘注册项仅登记、不递归扫描。`C:\X3\gdconfig` 已不存在，`C:\x3-project\gdconfig` 为主仓子目录，不另清理。近期会话尾部命中只表示使用归属待核，不能直接断言有运行中进程；本轮保守保留的具体候选及证据见固定日报。

2026-11-10：精确 `ls-remote --exit-code` 的 exit2 表示目标分支不存在，须与 exit128 认证失败分开；先成功 fetch 再判断承接。本轮将旧 feature 精确 HEAD 推回同名远端分支，正常钩子与远端 SHA 验证通过，备份并复核3786个ignored文件后用普通remove移除1个WT。固定日报 `CodexMemory/logs/daily_worktree_cleanup_20261110.md` 附完整SHA、恢复manifest及初末注册差集；fix/干净分支不在本轮自动推送白名单，保留待人工处理。

2026-11-13：稀疏WT保全前，hook依赖须包含完整`.githooks/`（不能只有LFS安装的四个hook）及`scripts/`，并先核验`pre-commit`实体存在；cone模式`git sparse-checkout add`传目录名，non-cone使用对应模式，不混用前导斜线参数。首次配置保全commit缺少pre-commit运行记录时如实注明，正常pre-push和远端SHA一致不能替代业务验收。当前实例及恢复证据见`CodexMemory/logs/daily_worktree_cleanup_20261113.md`；该轮恢复hook/补齐依赖产生新写入，按用户24小时保护保留，未移除目录。

2026-11-14：安全移除执行器已固化为`CodexMemory/scripts/worktree_verified_remove.py`：读取本轮inventory及removal-plan（path/root/head/branch/remote_branch），默认只读，显式`--execute`才复制并逐文件核SHA的ignored备份、重复年龄/进程/身份/状态/远端检查，最后普通remove；不提交、不push、不restore、不强删，失败保留。命令行只传证据目录，避免把待删路径误匹配为本次检查进程占用。远端承接分支名可与本地分支名不同，但必须实取完整SHA一致；本轮d1-5490由既有feature分支承接，无需额外push，保全3862个ignored文件后移除。收口工具`worktree_cleanup_closeout.py <证据目录>`执行prune/末盘列表/固定日报；每次仅记录本轮一个removal-plan，多个候选应分别留证，禁止当批量盲清工具。报告及恢复映射入口=`CodexMemory/logs/daily_worktree_cleanup_20261114.md`。
