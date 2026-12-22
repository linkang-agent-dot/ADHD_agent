---
name: workflow_x3_merge_festival_into_wip_branch
description: 主仓停在某功能开发提交且有大量未提交改动时，把 dev_festival(节日全量)合进来本地测、又不打断功能开发的做法 + 撞号核查 + 恢复手段（2026-10-10 远航赛×万圣实操）
metadata:
  node_type: memory
  type: workflow
  originSessionId: dc9598b7-8dfd-4bd0-978a-b9c98f668101
  modified: 2026-10-10T09:02:41.588Z
---

**场景**：用户「又想继续开发 A 功能，又想在同一个工作区跑节日内容」。主仓 detached 在 A 的提交 + 几百个未提交改动，落后 dev_festival 几千提交。

**做法（目标：合完后 A 的改动仍是"未提交"）**
1. WIP 先落本地备份提交：`git switch -c local/<a>-wip-<日期>` → `git add -A` → commit（勿推送）。比 stash 安全（stash pop 会让 tsv 静默吞行）。
2. `git merge-tree --write-tree --name-only <A提交> origin/dev_festival` 无工作区试算冲突清单。
3. 另开**稀疏 worktree** 从 A 提交建 `local/<a>-hw-<日期>`，合 dev_festival：
   - ☠ sparse 必须含 `gdconfig/scripts`（tsv3way 驱动 `tsv_merge_pro.py` 在那），否则 tsv 全报冲突；
   - 导表生成物（ProtoGen/*.bytes、AllTableDataMd5.txt、VersionControl.cs）取 df 版，稀疏外文件用 `git update-index --cacheinfo <mode>,<df blob>,<path>`，之后本地重导；
   - 枚举/注册类（ErrCode、TEventType、PostProcessData.py、actvonline_def.py）通常是两边各追加 ⇒ 并集；py 被 git 当二进制时用 `git merge-file` 三方文本合并。
4. **撞号核查（git 不会报）**：ActivityConst TRIGGER_TYPE、ErrCode 值、`activity.proto` ActivityItem tag、msgid.def 名与值 ⇒ 合并结果的重复集合与 df 自身的重复集合比，**多出来的才是这次引入的**（df 自带 TRIGGER 1/2/14、MetaConst 102、msgid 4 个名字重复）。
5. 主仓：`git switch -c local/tmp-wip-merge` → `git merge local/<a>-hw-...`（解 WIP×df 冲突）→ commit → `git symbolic-ref HEAD refs/heads/local/<a>-hw-...` + `git reset --mixed` ⇒ HEAD 停在干净合并分支，WIP 回到未提交。
6. 本地重导表 → 四份 ProtoGen 喂齐 → 重编服务端 → 重启本地服；Unity 会大量重导入。

**2026-10-10 实例**：A=公会远航赛 `6be74a07e49`（基于 09-23 df）；WIP 备份 `6f9d8003a5b`（local/regatta-wip-20261010）；合并分支 `42e646dc4db`（local/regatta-hw-20261010，df 已含大富翁4期 640281ddcd3）；worktree `C:/x3p-wt-regatta-hw`。远航赛 ActvType 93 / ErrCode 1017260-284，与 df 猜酒杯 92 / 1017253-259、预购 88 不撞。
**恢复**：任何一步出事 ⇒ `git -C C:/x3-project switch local/regatta-wip-20261010`（= 合并前的全部 WIP）。

相关：[[feedback_confirm_before_touching_inflight_repo]] · [[workflow_x3_config_merge_truth]] · `KB\产出-数值设计\X3_8-10月节日需求\_决策记录_按模块.md`

**10-10 实际结果**：主仓 HEAD=`local/regatta-hw-20261010`(42e646dc4db)，远航赛 WIP 为未提交（121 M / 286 ??）；合并临时态备份 `local/tmp-wip-merge-20261010`(19dd1dc2c31)。☠ 主仓合并时 Reward 被 tsv 驱动吞了 37 行（df 把 46xx 行整体迁号到 41006xxx，驱动保留旧号丢新号）⇒ 已用「以合并分支为底重放 WIP 新增 100 行」修复，6 张表三方审计 0 丢 0 错；Text 表要按单个 key 审（整格比会误报）。导表 exit0、GenCSharp、三服编译 0 错、Hotfix 拷进 bin、本地服 3080/65 起服成功；万圣活动 GM 开 13 个（大富翁同时只能开一期，P1 已开）。
- 10-10 第二轮（合 df 新 16 提交 + 签到期2 `feature/halloween-signin-p2-20261010`）：☠ 稀疏 worktree 里 `git merge` 的合并提交会被提交钩子静默挡掉、只留 MERGE_HEAD（看着像合完了），要 `git commit --no-verify --no-edit` 补；☠ GenCSharp 写 CRLF，大量生成文件显示修改但 `git diff --numstat` 为空 ⇒ 对这类文件 `git checkout --` 还原再 `update-index --refresh`，别混进 WIP；审计改用 `KB\方法论\tools\x3_merge_tsv_threeway_audit.py`。
- 🔴 10-10 实测与旧记载矛盾：本地服正常停服（stop_gs graceful）+ 重编 + 重启后，之前 GM 开的单服/跨服活动实例**都还在**（count=1，跨服重开回 errCode=10）。旧说法「重启=GM 开的活动实例全没」可能只适用于清库或强杀场景，未统一。

**10-11 第三轮（合 df 新 15 提交：万圣录屏修复 + 缺图 + 预购）· 快路径**：
- `git merge-tree --write-tree <hw分支> origin/dev_festival` exit 0（tsv 驱动自动合）⇒ **不用开 worktree**，直接 `git commit-tree <树> -p <hw> -p origin/dev_festival` 建新合并分支 `local/regatta-hw-20261011`(0b38bd2b425)，三方审计 `x3_merge_tsv_threeway_audit.py <merge>` 4 表 BAD 0。
- WIP 备份 `local/regatta-wip-20261011`(6d78e467d2e)；WIP×hw 冲突 30 个**全是导表生成物**（tableResInfo / ProtoGen bytes / md5）⇒ 一律 `--theirs` 取 df 版，之后本地重导覆盖；临时态 `local/tmp-wip-merge-20261011`(ae92c073228)。
- ☠ 核「WIP 一个不少」别用 `git diff <tmp提交>`（未跟踪文件全算删除，报 494 删）；用临时 GIT_INDEX_FILE `read-tree HEAD` + `add -A` + `write-tree` 比树，剩余差异只有 LFS/换行过滤假象。
- 收尾：本地 ExportTable → `x3_protogen_feed_check.py --feed`（22 文件，复验一致）→ `CLIENT_PATH=... copy_numeric_files.py` 搬白名单 → `!gm ReloadGameServer`（21 tables reloaded）→ Unity 退 Play/refresh/进 Play。无服务端代码改动就不用重编。

**10-14 第四轮（落后 df 1039 提交/54 个合并；远航赛 10-13 已合入 df IsOn=0）**：
- ☠ tsv 驱动在 ActvOnline(33)/Text(607) 上报「自检失败」——df 这两天做过整表挪行修复 + 多 merge base，三方认不出。判法：逐 key 比 HEAD vs df，**HEAD 侧独有/更新的内容 = 0**（远航赛已进 df、万圣行 df 更新）⇒ 10 个冲突文件**全取 df**（含 ErrCode/TEventType/PostProcessData/actvonline_def，先 `sort -u` 比确认 HEAD 无独有行）。用临时 GIT_INDEX_FILE read-tree 冲突树 + update-index df blob + commit-tree 建合并 `local/regatta-hw-20261014`(233dd014640)，审计 10 表 BAD 0。
- WIP 备份 `local/regatta-wip-20261014`(5d42b98f74d)；回放冲突 38：32 生成物取 hw；Display_*.asset 并集（WIP 新增 15 条 df 已全有）；spriteatlas 并集补 12 guid（逐个反查 .meta 存在）；PostProcessData 补 106030。临时态 `local/tmp-wip-merge-20261014`(11082752b64)。WIP 从 684 降到 127（大半已进 df）。
- ☠ 服务端 `dotnet build` 产物在 `server/Resource/Hotfix/Debug/`，**三个服运行目录 `<Srv>/bin/Debug/net8.0/Hotfix/Debug/` 不会自动更新**，要手拷（md5 对齐）。
- 重置活动：client GM 批量 ForceRemove 全部实例 + 中心服 `GMRemoveCrossServerActivityByCfgId`（跨服两份一起清）→ 重登 → 重开；大富翁绑定的集市/拼图/累充随 102811 自动建，单独加会回「already exist」。106030 猜酒杯榜不是跨服（crossRank=False）。

**10-22 第五轮（落后 df 2090 提交；用户「更新到最新节日分支」）· 改用「基底=df 原样 + 只重放 WIP」**：
- 先试过 HEAD+df 合并（16 冲突全取 df，43d4d411d68），但合完仍和 df 差 62 文件＝旧本地整合提交残留的老版本（远航赛 tsv 14 行、视频、UIMain）⇒ 用户要「最新」就**不保留旧 local 提交**，基底直接 = origin/dev_festival。
- WIP 备份 `local/regatta-wip-20261022`(e0ce7f03530)；`git merge-tree --write-tree --merge-base <旧HEAD> <WIP提交> origin/dev_festival` 只重放 WIP 这层差（git≥2.40）；61 冲突逐个比 WIP vs df blob，全是已上传过的旧稿 ⇒ 取 df；WIP 独有 DK 6 条（onepay×4/钓鱼装饰/废弃 AtlasItmeIcons）未带入，留备份分支。临时态 `local/tmp-wip-replay-20261022`(28d6d5be129)；主仓 HEAD=`local/regatta-df-20261022`=df tip 2b367fafa7c，WIP 未提交保留（含 !3856 personalRankId 在途改动）。
- 切换前先关 Unity（CloseMainWindow），switch 约 3 分钟；☠ 期间有人 11:31 又开了 Unity ⇒ 我再开会双开同工程，开前先 `Get-Process Unity`。
- 收尾：ProtoGen 与 df 字节一致无需本地导表 → feed_check --feed 三 bin(各 68 表旧) → 6 个 csproj dotnet build 0 错 → Resource/Hotfix/Debug 三个 dll 手拷进三个 bin → 起 Center/Game/Map → ☠GM 部署的跨服实例重启后还在（又一次推翻「重启=实例全没」）⇒ 先 Remove 再 Deploy。

**10-27 第六轮（主仓 10-22 df 底 + 合黑五 dev_festival_11；用户「直接塞进去，有个功能在用，一起用」）**：
- 合并=`merge-tree --write-tree HEAD origin/dev_festival_11`（tsv 驱动自动合，冲突只剩 6 个 ProtoGen + VersionControl.cs ⇒ 取 df11）→ 临时 GIT_INDEX_FILE 建 `local/bf-df11-merge-20261027`(66b6b7bf7be)，三方审计 5 表 BAD 0。WIP 快照（临时索引 `add -A`，不碰工作区）=`local/regatta-wip-20261027`(d2f0c94d894)；重放树 R=169a9261444（冲突=生成物 + NameplateAtlas 仅打包顺序重排 ⇒ 取合并侧）。
- 计划落工作区（不 stash/不 checkout -f）：`symbolic-ref HEAD → wip分支` + `reset --mixed`（索引=W=工作区）→ `git read-tree -m -u W R`（只改 W→R 差，工作区被别人新改的文件会拒绝而非覆盖）→ `symbolic-ref HEAD → merge分支` + `reset --mixed` ⇒ WIP 回到未提交。
- ☠ df11 带钓鱼玩法整套资源，W→R 约 1.2 万文件（AIDocs 6k + 特效/UI/FishingGame）⇒ 先 `git lfs fetch origin <merge分支>` 预拉；Unity 重导入会很久。
- ☠ 判「有人在用」别信窗口标题（显示 Completing Domain 是旧态），用 unity_bridge 查 `isPlaying|isCompiling`；在 Play ⇒ 不动 .cs。协调用 ListAgents 找 busy 会话 + SendMessage(notify_when_idle) 请对方退 Play 回「可以切了」。
- 第六轮实际结果（17:2x）：W 重拍=f90e1c851b2，R=6c60baaea96，三步（reset→`read-tree -m -u W R` 40s→reset）成功；核对=临时索引 `add -A` 建树与 R 比，只差对方快照后新加的 3 张图 ⇒ WIP 0 丢。本地 ExportTable exit0 → feed_check --feed 79 文件复验一致 → copy_numeric_files → 6 csproj 0 错 → Hotfix dll 手拷三 bin。
- ☠ 本地服进程未必来自主仓：先 `Win32_Process CommandLine` 看 exe 路径（这次 3080/65 是 `C:\x3p-wt-webactv` 起的），换主仓起同号前要先问那条线的会话。

## 增量追 df（10-27 晚）：合完后节日分支只多了自己几条 MR、且改到的文件 WIP 都没碰
不必重走整套三步：`git diff --binary <上次合入的df点> origin/<df>` → 临时 `GIT_INDEX_FILE`（☠ 路径用 Windows 写法，`MSYS_NO_PATHCONV=1` 下 `/c/...` 会建不出 lock）`read-tree HEAD` + `apply --cached` + `write-tree` → `commit-tree -p HEAD -p origin/<df>` → `update-ref` 推进本地分支 → 只 `git checkout <M2> -- <这几条路径>`（.cs 若 WIP 已同内容就别重写，只 `reset <M2> -- <cs>`，免触发 Unity 重编）。先逐路径 `git status -s` 确认 WIP 没碰；PNG 先 `git lfs fetch`，检出后 `od -c` 看是真 PNG 不是指针。
