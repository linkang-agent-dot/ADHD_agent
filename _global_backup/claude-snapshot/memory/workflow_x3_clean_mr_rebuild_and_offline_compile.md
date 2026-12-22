---
name: workflow_x3_clean_mr_rebuild_and_offline_compile
description: X3 功能 MR 带了导表产物/协议号被占时的干净重提流程 + 不占共享 Unity 的客户端离线 csc 全量编译 + 手改 i18n bytes 的坑（2026-11-11 多倍券 3740 实证）
metadata:
  node_type: memory
  type: workflow
  originSessionId: c054217e-131b-4aa3-8e4e-8f13780c658d
  modified: 2026-11-11T20:00:28.215Z
---

**干净重提（替代冲突 MR）**：在原 WT 里 `git switch -c <新分支> origin/<目标>`（C 盘紧时别新开 WT），按「原分支相对合并基点」的改动分类搬：
- 导表产物（ProtoGen/*.bytes、AllTableDataMd5、i18n bytes、tableResInfo、旧 VersionControl）一律不带。
- 目标侧没动过的文件：`git checkout <原tip> -- <paths>`（走 smudge，LFS 正常，且已自动暂存）。
- 两边都动过的代码：`git merge-file -p ours base theirs`；DK 的 Display/Path 和 DisplayKeyConfig 用 `--union`，合完校验 keys/values 下标对齐、0 重复。
- tsv：`x3_row_sync_branch.py`。⚠ 它**不处理新建的表**（会报 path not in base），新表直接 checkout；Text 打包行追加 key 会显示成「删 N + 新增」，先核目标侧这 N 行和基点逐字节一致才安全。
- 收口对账：新分支改动文件集 == 原改动减去导表产物（加上重新生成的 VersionControl）；每表 numstat 相等。
- 新分支默认跟踪 origin/<目标>，推送必须写 `git push origin <新>:<新>`。

**协议号被占**：目标分支 proto 里可能有别的分支合入时留下的 `reserved N`（3740 实例：3791 老虎机合入时撤掉旧版多倍券，保留了 16 号）。改用下一个空号要 leader/协议负责人批；改完跑 `server/Tools/ProtogenCli`（`dotnet run --project server/Tools/ProtogenCli/ProtogenCli.csproj -- <client>`，纯 .NET、不用关 Unity、重跑结果不变），MESSAGE_VERSION 会自动 +1，MR 描述写明「服务端部署 + 客户端新包」。

**客户端离线全量编译（不占共享 Unity）**：`KB\方法论\tools\x3_client_offline_compile.py`。沿用一份 Unity 生成的 GameMainLogic .rsp（编译选项 + 343 个引用），源文件清单按 WT 重建；用 Unity 自带的 `NetCoreRuntime/dotnet.exe DotNetSdkRoslyn/csc.dll`。
四个坑：①排除 `*~`、`.*` 目录和 Editor 目录（旧 rsp 里两类都是 0，按 Unity 规则不收）；②排除其他 asmdef 子树；③PackageCache 包版本升级后旧引用路径会失效，要按包名匹配现有版本；④**要读仓库自己的 `client/Assets/csc.rsp`**（主仓 07-02 起是 `-langversion:10`，Unity 会追加它）。旧 rsp 写死 9.0，在主仓基线上会误报 C#10 扩展属性模式错误。
11-11 补两条（俱乐部 QTE 播放器实证）：①有编译错误时工具打印错误行会因 GBK 编码自己崩（看着像工具坏了、后台任务还显示 exit 0），前面加 `PYTHONIOENCODING=utf-8` 再跑；②只改客户端代码时 worktree 用 sparse：`git worktree add --no-checkout` + `git sparse-checkout set --cone client/Assets/Scripts .githooks scripts client/scripts .claude/skills/displaykey client/.claude/skills/ui-prefab-headless` + `GIT_LFS_SKIP_SMUDGE=1`，只占约 110M，够跑这个离线编译；cone 外的 LFS 图要回退版本用 `git update-index --cacheinfo`，提交后 `git sparse-checkout reapply`。纯逻辑类（不碰 Unity 对象）可另建 net8 控制台工程引用 `UnityEngine.CoreModule.dll` 直接 `dotnet run` 测。
11-12 加 `--add <新增.cs绝对路径>`（可重复）：叠加预检里有主仓还没有的新文件时用（`--overlay` 只能替换已有文件，新文件会被 assert 拦）。范例＝「主仓当前工作区 + 某分支全部改动」实机前预检：改过的用 `--overlay`、新增的用 `--add`，主仓零改动。注意它只编 GameMainLogic，编辑器程序集（GameMainLogicEditor 下的打包代码等）覆盖不到。
用法（11-11 改成带参数）：`--root <仓> --out <D盘目录> [--overlay 相对Scripts路径=替换文件]`。`--overlay` 可以做「主仓基线 + 某 MR 的几个文件」的叠加预检，主仓不动。

**服务端编译输出放 D 盘**：`dotnet build/test --artifacts-path D:/...`。但测试如果按 `AppContext.BaseDirectory` 往上找仓库根目录，换输出目录就会全挂。测试里定位仓根应先用 `[CallerFilePath]` 的源码位置。

**手改 i18n/*.bytes 灌本地客户端**（为了不重跑导表时）：顶层是 repeated field 1，每条 = `0x0A + len + (0x0A klen key 0x12 vlen value)`。⚠ 替换某条时漏写外层 `0x0A+len` 包装，客户端会报 `SkipLastField called on an end-group tag`、LocalizationMgr not init，**登录卡死**。改完必须从头扫一遍，确认每条 tag 都是 10、末尾刚好对齐，并同步更新 AllTableDataMd5 里的 MD5。

关联：[[feedback_compile_after_last_edit_before_mr]] · [[reference_x3_local_server_truth]] · [[workflow_x3_protected_branch_mr]]

## 多个已审 MR 合成一个 master 合集 MR（2026-11-16 黑五 master 合集实证）
- 从 `origin/master` tip 开一个稀疏 WT 分支。每个源 MR 先跑 `x3_row_sync_baseline_check.py --base <源mb> --head <源tip> --dst <合集当前提交>`；dst 可以填本地还没推的提交（同仓共享对象库）。全部 0 冲突后，依次用 `x3_row_sync_branch.py` 搬 tsv。最终判据：每张表的 numstat 等于各源 MR 之和（例如 Text 75/75 = 73/73 + 2/2）。
- 搬之前还要确认源 MR 之间没有改到同一行：`git diff <mb> <tip> -- <表> | grep "^[-+]<key>"`，逐对求交集。
- 非 tsv 文件（.cs、DK asset、png/mp4 的 LFS 指针）：先 `git sparse-checkout add`，再 `git checkout <源tip> -- <files>`，然后逐个比 `git rev-parse <源tip>:f` 和 `git rev-parse :f`，要求 0 不一致。设了 `GIT_LFS_SKIP_SMUDGE=1` 时，索引里本来就是 LFS 指针，这是正确的。
- 四项验证都在合集 WT 里跑：ExportTable、`x3_client_offline_compile.py --root <WT>`（WT 要稀疏检出整个 `client/Assets/Scripts` + `client/Assets/csc.rsp`，这样才是真正的 master 基线，不用叠加到主仓上）、`dotnet build GameServer.Hotfix`、`dotnet test Tests/Tests.csproj --filter`。☠ Tests.csproj 还会编进 `client/Assets/TFWCore/Localization/LocalizationInnerDictMessage.cs`，稀疏检出要加这个目录，否则报 CS2001。
- 只有最后合集发 MR；旧的单 MR 由 leader 在下面留「已并入 !新号」后再关，合集作者不去关别人的 MR。
- ☠ 不要在同一个 shell 里 `export MSYS_NO_PATHCONV=1` 之后，再给 python 或 git 传 `/c/...` 形式的路径（11-16 合集实证）。这个变量只该加在 `git sparse-checkout set /path` 那一条命令前面。export 之后，`python /c/ADHD_agent/...x3_row_sync_branch.py` 会因为路径没被转换而找不到脚本，`git apply /c/...patch` 也一样。报错再被 `| grep 合计` 过滤掉，就成了「什么都没输出、什么都没落盘」的静默失败。要么写成 `C:/...`，要么 sparse-checkout 那条单独写成 `MSYS_NO_PATHCONV=1 git sparse-checkout ...`。另外每次 `sparse-checkout set/add` 之后都要 `git checkout -- .githooks`（会被 lfs 改成默认 hook）。
- 跨分支只搬 DK asset（Display_*/Path_*）的单笔增量时，别 `git checkout <df提交> -- <asset>`，那样会带进 df 独有的其他条目。正确做法是 `git diff <父> <提交> -- <asset> > p.patch && git apply --3way --index p.patch`，然后核 mp4/png.meta 的 guid 等于 Display 条目里的 guid，并且 Path 的 key 列表和条目都登记了。
- 合集里只要带了新的图集小图（铭牌 NP_*、ItemIcons 等），推送后要看 MR 下 `mr_compat_gate`（图集分页闸）的 note（11-16 !5643 实证：!5637 的 12 张 NP 图只进了 NameplateAtlas 主图集，没进 `_P*` 分页，出包会挂；df 源提交本身就这样）。这类问题要用 Unity 跑分页工具，属于内容作者的事，退回给作者在源分支修，合集只按 commit 追加，不自己手编 spriteatlas。另外 AI 审查只在开 MR 时跑一次，后续 push 不会重审，要重审得关掉再重开。
- ☠ 稀疏 WT 用 `sparse-checkout set --no-cone <列表>` 时，列表里必须带 `/.githooks/` 和 `/scripts/`（11-16 合集实证）。漏了 .githooks，本地 pre-commit/pre-push 会静默不跑，合集前 3 个提交就是这样没过本地闸的；补 `.githooks` 的命令报错又被 `2>/dev/null` 吞掉了。漏了 scripts，pre-commit 会报「未找到 scripts/check_video_assets.py」，提交被中止、HEAD 不动。补救：补上两个目录后，对整个范围手跑一遍——`echo "refs/heads/x <HEAD> refs/heads/x <origin/master>" | python gdconfig/scripts/pre_push_check.py`（非硬拦截项只发钉钉不打印，要看明细就 import 模块，把 send_dingtalk_batch_alert 换成 print）＋ `python .githooks/check_guid_integrity.py --range origin/master..HEAD`。Text 表「字段数超表头」是存量形状（2 万多行都这样），新增行照模板 28 列只会触发软告警。
- ☠ `x3_row_sync_baseline_check.py --dst HEAD` 解析的是**主仓** C:\x3-project 的 HEAD，不是你所在 WT 的 HEAD（11-16 钓鱼合集实证：主仓挂着 Codex 分支、已含源提交，结果误报「目标已同」）。dst 一律传提交号。另外，sparse WT 用了 `GIT_LFS_SKIP_SMUDGE` 时，pre-commit 视频闸读到的是 LFS 指针，会报「moov atom not found」。处理：先 `git cat-file -p :<f> | git lfs smudge` 取出真文件，用 ffprobe 核码率，再决定要不要 `SKIP_VIDEO_CHECK=1`。作者原素材超码率时，在 MR 里写明，退回作者处理。

## 11-18 df 一天自动合两次 dev ⇒ 配置 MR 反复假冲突，一键重建（黑五 !5795 → !5806 实证）
- 现象：df 合 dev（`X3NEW-自动合并 dev 后重新导表`）后，GitLab 没有 tsv 驱动，同表相邻行被判冲突（cannot_be_merged_recheck）。本地 `git -c merge.tsv3way.driver= merge-tree --write-tree --name-only origin/dev_festival <分支>` 能复现 GitLab 的判断，比 x3_mr_conflict_check 准（后者带本机驱动，会报无冲突）。
- 一键重建：`WT=<wt> bash KB/方法论/tools/x3_rebuild_branch_on_tip.sh <新分支> <源merge-base> <源tip>`。tsv 用 row_sync，Text 用 `text_key_replay.py` 按 key 重放（目标侧只有引号差异时放行），.cs 用 3-way merge-file，最后逐文件比 numstat。☠ 别整文件 `git checkout <源tip> -- x.cs`：df 同期改过的代码会被冲掉（GiftMeta.cs 差点 +46 行丢失）。
- df 的 dev 自动合并会把 Text 单元格改成 CSV 引号形式（`"..."` 加双写引号），内容不变；row_sync 的基线校验会把这种情况报成冲突，要先去引号再比。
- 离线编译：df 改了 TFWCore（`OrderFor` / `TypeManager.HasOrderTable`），工具里的 TFWCore DLL 旧，要 `--add` 对应源文件（`git show --name-only <提交> | grep TFWCore`），不然报假错。
- 多单漏译扫描：`KB/方法论/tools/mr_i18n_scan.py <refs: iid base head merge> origin/dev_festival`，逐 key 查空缺 / 中文泄漏 / 照抄英文 / 中文改了外语没跟。

## 12-01 离线编译「主仓 Library 落后」修法（异族主线 E 盘 WT 实证）
- 现象：模板 rsp 的引用都指向主仓 `C:\x3-project\client\Library`。主仓挂在旧 df 分支时，WT 会报一批与本分支无关的错，例如 `TgsGamesServices`、`SDKPayV3.ClaimReward`、`GameTime.IsPermanentTimestamp`、`GameQuality.CheckWindowResize`、`UIWideScreenCover`。这时用 `--add` 加 GameQuality.cs 会引出类型身份冲突（CS1503），不能用。
- 修法分两步。①TGS 包：看 WT 的 `Packages/manifest.json` 版本，从内网 npm 取 tgz（registry 元数据 `https://npm.tap4fun.com/com.tgs.sdk.allinone` 里有 dist.tarball 和 shasum），解压后把 rsp 里的 `PackageCache\com.tgs.sdk.allinone@旧版` 换成解压目录。②Framework.dll：用 WT 的 `client/Assets/TFWCore/Script` 源码重编。规则是排除 Editor 目录、排除 `~` 结尾和 `.` 开头的目录、排除子 asmdef 子树；引用沿用模板 rsp，去掉 Framework.dll 和 GameMainLogic；`-target:library`；langversion 取 csc.rsp 的值。编出来 609 源、0 错，再替换 rsp 里的 Framework.dll。两步做完，全量 7870 源 0 错。产物和脚本在 `E:\X3Worktrees\_logs\mm-mainline-20261201_client_compile\`。
- 异族测试脚本（Progress、ProgressIntegration、ClientState 的 run.ps1）写死了证据必须放 D 盘。D 盘紧张时，按脚本里同样的参数直接 `dotnet build -p:OutputPath=E:/... && dotnet <dll>`。Config 测试另需 `-p:FrameworkAssemblyPath` 和 `-p:TfwCommonAssemblyPath`。
