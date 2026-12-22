---
name: x3-config-mr
description: >-
  X3 配置改动的「分支与 MR」入口：tsv 已在工作区/功能分支改好（或合并提交已就绪）之后，
  开功能分支 → 逐字节搬行 → 开 MR → MR 卡住/冲突重做 → 合后复核 → 触发 jolt 验证导表。
  触发词：提MR、开MR、建MR、配置提到dev、提到dev_festival、提到master、各提一份、搬行到新分支、
  同步到另一条分支、MR冲突、MR合不上、cannot_be_merged、MR打不开500、MR卡死、重做MR、关掉重开MR、
  合并后验证、MR合了没、配置进没进去、push卡住、push挂死、推不上去。
  边界：怎么改 tsv/改哪个字段/jolt 本身 → x3-config-export；两分支整支互合+丢行审计 → x3-config-merge；
  客户端仓改动可直推节日分支，不归本 skill。
---

# X3 配置 MR（x3-config-mr）

**起点**：tsv 已改好（工作区 / sparse worktree / 功能分支上），或合并提交已在本地就绪。
**终点**：MR 合入 + `jolt_verify.py` SUCCESS 且 `FLOW=new` + `git -C C:\x3-project show origin/<b>:gdconfig/tsv/<表>.tsv` 复核到自己的行。

> 真源＝`x3/x3-project`（GitLab id **2859**）的 `gdconfig/tsv/`。
> ⛔ 老仓 `C:\x3\gdconfig`、`gdcfg-*` worktree、GitLab `x3/gdconfig`(4454) **禁读禁写**。
> ☠ `C:\x3-project\gdconfig` 目录里有老仓的嵌套 `.git`（`git -C 它 rev-parse --git-dir` → `.git/modules/gdconfig`），
> **所有 git 命令一律 `git -C C:\x3-project`，路径带 `gdconfig/` 前缀**；worktree 也只从 `C:\x3-project` 根建。
> 详见 memory `reference_x3_gdconfig_truth.md` 末两节。

## 适用 / 不适用

| 场景 | 归属 |
|---|---|
| 配置 tsv → dev_festival / master / dev / qa（都走 MR，含 df） | ✅ 本 skill |
| 一笔改动要「master + dev_festival 各提一份」 | ✅ 路径 A×2 或 A+B |
| 一支落好的行搬到另一支 | ✅ 路径 B |
| MR 500 / 冲突 / 合不上 / 要重做 | ✅ 路径 C |
| 改哪个字段、安全改 tsv、导表脚本本身 | ❌ `x3-config-export` |
| dev↔dev_festival 整支互合、发版合并、丢行审计 | ❌ `x3-config-merge` |
| 客户端代码/资源（x3-project 非 gdconfig 部分）→ 节日分支 | ❌ 用户 09-08 授权**直推**，不走 MR（只限客户端→节日分支；qa/配置仍 MR） |

## 0. 前置（每次开工，缺一不动手）

```bash
git -C C:\x3-project branch --show-current                 # F:x3_branch_check；主仓常年挂几百个别人的在途改动
git -C C:\x3-project remote -v | head -1                    # 必须 x3/x3-project.git
git -C C:\x3-project ls-files -s gdconfig/tsv | head -1     # mode 100644 = 真源子树
git -C C:\x3-project config --get merge.tsv3way.driver      # 非空；空=先装 hooks（见 x3-config-merge）
git -C C:\x3-project fetch origin <目标分支>                 # 目标分支一天前进 3~5 次，每步前都 fetch
```
- **真源比对只认远端**：`git -C C:\x3-project show origin/<b>:gdconfig/tsv/<表>.tsv`；本地 HEAD/工作区只是你手里的版本。
- **工作区脏不脏**：`git -C C:\x3-project status --porcelain | wc -l`。脏（常态）⇒ **不切分支、不 stash、不 pull**，走 sparse worktree 或 plumbing（`references/recipes.md` §1/§2）。
- 手里的 tsv 是不是最新版：`python C:\ADHD_agent\KB\方法论\tools\x3_tsv_rowdiff.py <仓或wt> gdconfig/tsv/<表>.tsv origin/<b>`（纯位置参数：仓 路径 [ref]，默认 ref=origin/dev_festival）。「远端独有行」>0 = 本地是旧快照，别拿它提。
- 目标分支：配置默认 **master + dev_festival 各一份**（用户 09-21）；dev/qa 按用户指定。保护状态用 `GET /projects/2859/repository/branches/<b>` 的 `protected`/`can_push` 现查，别记死。
- 权限：我是 Developer(30) ⇒ dev/qa/master **只能做到 `can_be_merged`，合并报给用户找 Maintainer 点**（PUT /merge 回 401 不是 token 坏）。dev_festival 技术上能自合，**默认也交用户点**，除非用户明说让我合。

## 路径 A：正常提 MR（一支一份）

1. **建分支**（基于**目标分支最新 tip**；一个分支只服务一个 MR）
   - 盘够：sparse worktree，`git sparse-checkout set .githooks gdconfig/tsv gdconfig/Tools gdconfig/data scripts`（scripts 缺了 pre-commit 找不到 check_video_assets.py，commit 静默中止、HEAD 不动，10-08 实证；.githooks 缺了钩子静默不跑；三目录缺一，本地导表报 `未知字段类型 'CExpression'` 之类假错）。配方 `references/recipes.md` §1。
   - 盘紧/不想落盘：plumbing（§2），或 GitLab API 提交 `C:\ADHD_agent\KB\方法论\tools\x3_config_api_commit.py`（当库 import，`commit_actions()` 支持 create/update/delete/move）。
   - 命名：`feature/<名>-<目标分支>-<日期>`。长线功能开发分支才用 `dev_<功能>`。
2. **改/落表**（x3-config-export 的事）→ **在该 worktree 里本地导表**：
   `cd <wt>\gdconfig\Tools\table_exporter && python ExportTable.py`（不接管道、不用 `export_table.bat`，它会自动 git pull）。
   判据：`InputPath` 指向本 worktree 的 tsv + 三签名 `protoc 编译成功` / `generate localization bytes success.` / `MD5 values generated` + 零 Exception/Traceback。
3. **提交只 add 自己的 tsv**：`git add <gdconfig/tsv/...>` → `git diff --cached --numstat` 只剩你那几张表。
   ☠ `.githooks/*`（sparse/checkout 副作用）、`temp_dev/`、`client/Assets/Res/Config/ProtoGen/*.bytes`、`AllTableDataMd5.txt`、`VersionControl.cs` **一律不 add**。
   message 必须 `X3NEW-<描述>` 或 `X3-<单号><描述>`（`X3FIX-`/`fix:` 被 hook 拒；commit-tree 绕过 hook，要自觉合规）。
4. **push**（`run_in_background`，**不套 timeout**）：`git push origin <分支>`（别裸 `git push`，常 track dev 会被拒）。
   - 正常 1~2 分钟（GUID 闸单项 ~68s）。>5 分钟无进度 + 进程 CPU≈0 ⇒ `ai_config_review.py` 的 `claude -p` 死锁：顺 ParentProcessId 单杀那一串，再 `X3_SKIP_AI_CONFIG_REVIEW=1 git push origin <分支>`（只跳第三道闸）。
   - 基于 master 的新分支被 GUID 闸撑到超时：先 `python -u -X utf8 .githooks/check_guid_integrity.py --range origin/master..<sha>` 手跑，过了再 `SKIP_GUID_CHECK=1 git push ...`。
   - ⛔ 不加 `--no-verify`；判成败只看 `git -C C:\x3-project ls-remote --heads origin <分支>` 的 sha，不看退出码/stdout。
5. **建 MR 前收口**：`git -C C:\x3-project diff --stat origin/<目标> <分支tip>` = 只有你改的表（带 tip，别看工作区）。
   本地实算可合性：`python C:\ADHD_agent\KB\方法论\tools\x3_mr_conflict_check.py --repo C:/x3-project --project x3 --source <分支> --target <目标>`
   （2026-09-23 已修：`--repo/--project` 默认即 `C:/x3-project` / `x3`，显式传只是保险；老仓路径会被拒 exit2）。
6. **建 MR**（先 `export PYTHONIOENCODING=utf-8`；描述写进 UTF-8 文件）：
   ```bash
   python C:\ADHD_agent\KB\方法论\tools\gitlab_mr.py create --project x3 --source <分支> --target <目标> --title "X3NEW-..." --desc-file <d.md> --remove-source
   ```
   描述写：改了哪几行 + 为什么 + 被否决方案 + 本地 ExportTable 结论 +（成对 MR 时）对侧 MR 号。
   MR 带协议 / 客户端代码 / 服务端主程序改动时，再写「发布方式」三行：服务端 Hotfix 还是部署重启｜客户端 DLC 还是整包（`x3_dlc_eligibility_check.py`）｜MESSAGE_VERSION 升号挡不挡老包；没查证的写「未核」（`feedback_release_impact_server_vs_client.md`，10-26 !4350 写错过「要跟整包发」）。
   **建完必回读**：`gitlab_mr.py show --project x3 --iid <N>`；title 乱码/问号 ⇒ `gitlab_mr.py update --project x3 --iid <N> --title ... --desc-file ...` 改正（09-22 实测中文可能被写坏）。
   - 返回 500 ⇒ **先查建没建出来**：`gitlab_mr.py list --project x3 --source <分支> --state all`（☠ 不带 `--source` 的 list 会 500）；没建出来再只带 source/target/title 重试，描述用 update 补。
   - 返回 409 = 上次其实建成功了，按它给的 iid 查。
7. **等合**：隔一阵 `show` 一次。merge 状态 None/unchecked 且从没更新过 = 没算过，别信，用第 5 步本地实算。
   ☠ MR 开着时**别再往该分支推**（合并按那一刻 tip，后推的进不去）；要追加就等合完另开分支另开 MR。
8. **合后复核**（全绿才算完）：
   ```bash
   python C:\ADHD_agent\KB\方法论\tools\gitlab_mr.py show --project x3 --iid <N>    # state=merged（closed≠merged）
   git -C C:\x3-project fetch origin <目标>
   git -C C:\x3-project merge-base --is-ancestor <你的提交> origin/<目标> && echo 在     # hash 可能变，下一行才是最终判据
   git -C C:\x3-project show origin/<目标>:gdconfig/tsv/<表>.tsv | awk -F'\t' '$1=="<行ID>"'
   ```
9. **jolt**：只对**目标分支**跑，不对 feature 分支跑（会把未过审产物推进 client 分支）：
   ```bash
   python C:\Users\linkang\.claude\skills\x3-config-export\scripts\jolt_verify.py <目标分支>
   ```
   参数：`<branch> [--code-branch <客户端分支>] [--trigger-only] [key=value ...]`；脚本已默认补 `config_source=new`。退出码 0=SUCCESS / 2=FAILURE / 3=超时 / 1=触发异常。
   - dev_festival **没有 webhook，必须手动触发**；dev/master/qa 合并会自动排一个，手动触发报 `触发失败: 任务正在/已在执行` 不算错，原样转告。
   - 信 SUCCESS 前核三样：console 有 `FLOW=new` / `GDCONFIG_DIR=.../client_master/gdconfig`；build 的 `branch` 参数=目标分支且时间戳晚于 MR `merged_at`；输出里没有 `登录失败/连接服务端失败`（那是回落报上一次的 SUCCESS）。
   - 被外层超时 kill ≠ 没跑，别重触发；用 `--trigger-only` 拿 queue id 自己轮询。细节见 `workflow_x3_auto_jolt_export.md`。

## 路径 B：搬行重提（一支已落好 → 另一支）

用于「df 已合，master 也要一份」「qa 同步」「旧 MR 重做成新分支」。**tsv 禁 cherry-pick、禁 stash pop**（tsv3way 驱动吃行还报成功：i18n 纯追加 +45 被吃成 1/1，Reward 迁组 -36/+45 只落 +9）。

1. **同基线前置**（工具只验一半，这半你自己验）：
   `git -C C:\x3-project diff <源base> origin/<目标分支> -- gdconfig/tsv/<表>.tsv` 在相关行上应无差异（目标 = 源改动前）。
   有行号 col0 的表（Reward 等）先对 ID，两支各跑一次：
   `git -C C:\x3-project show origin/<b>:gdconfig/tsv/Reward__Reward.tsv | awk -F'\t' '$2=="<组>"{print $1}' | head -3`
   一条命令版（2026-10-27）：`python C:\ADHD_agent\KB\方法论\tools\x3_row_sync_baseline_check.py --base <源base> --head <源tip> --dst origin/<目标>`，逐表报「目标=基线 / 已同步 / 冲突」，exit1=有冲突。
   **不一致 ⇒ 别用 row_sync**（它按 col0 搬，会顶掉别人的行），改按业务键（RewardID+ItemID 等）在目标基线重做，message 写明「非 cherry-pick，对应源分支哪几笔」。
2. 目标分支开 sparse worktree（§1），然后：
   ```bash
   python C:\ADHD_agent\KB\方法论\tools\x3_row_sync_branch.py --src-repo C:/x3-project --base <落表前基点> --head <落表提交> --dst-repo <目标wt> --files gdconfig/tsv/<表1>.tsv gdconfig/tsv/<表2>.tsv --dry-run
   ```
   参数全集：`--src-repo --base --head --dst-repo --files [...] [--key-col N] [--dry-run]`。`--src-repo` 只做 `git show`，可以是 `C:\x3-project`；`--dst-repo` 会被改写，**只能是目标 worktree**。
   dry-run 出「删 a 改 b 新增 c / 逐字节校验 不一致 0 处 [OK]」再去掉 `--dry-run` 落盘；exit 1 = 别提交。
3. **numstat 对账（零丢行判据）**：
   ```bash
   git -C C:\x3-project diff --numstat <base> <head> -- <表...>     # 源
   git -C <目标wt> diff --numstat -- <表...>                          # 目标（落盘后、commit 前）
   ```
   每张表 `+/-` 必须相等。i18n 表另比 key 集合（首列拆 `|`，脚本见 `references/recipes.md` §4），源新增的 key 目标侧一个不少。
4. 在**目标基线**上重跑本地导表（df 过了不代表 master 过）→ 回到路径 A 第 3 步继续。
5. 跨仓（老仓快照→新仓）搬 Reward 用 `x3_reward_group_transplant.py`（按 RewardID 整组）；**同仓两支之间才用 row_sync**。

## 路径 C：MR 卡死 / 冲突 / 重做

**先分诊，别一律关掉重开**：

| 症状 | 判法 | 处置 |
|---|---|---|
| MR 详情/列表 GET 500 | `gitlab_mr.py show` 报 HTTP 500 | `gitlab_mr.py close` → `reopen`（写操作不受影响，常能刷出真实 `has_conflicts`）；500 期间看状态走 GraphQL（`references/recipes.md` §3） |
| 网页打不开但 show 正常 | `GET .../merge_requests/<N>` 200、`/commits` `/versions` 200，只有 `/changes` 卡 ~55s 后 500（2026-11-02 !4852：整合 MR 改了 `Text__Text.tsv`，diff 基线是建单时旧 master，服务端重算大表 diff 超时；同内容的原单 !4845/4846/4848 `/changes` 0.2s 200） | 内容先本地自证：`git diff --numstat <base_sha> <head_sha>` 只含本单文件 + `git merge-tree --write-tree origin/<目标> <head>` 无冲突 ⇒ 不是整合问题；再 close→reopen 刷 diff，仍 500 再新分支新 MR。☠实测 !4852 close 请求本身回 500、reopen 成功，之后网页能开但 REST 详情/`/changes` 仍 500 ⇒ 网页能开≠修好，判合并性仍走本地 merge-tree |
| 写操作（update/close/create）回 500 | 2026-11-05 !5083/!5113/!5122 实测：update、close 回 500 但**实际已生效**；create 回 500 后再调一次得 409「already exists: !N」 | 先回读（单条 GET 也可能持续 500，换时段重试）再决定要不要重做，别直接新建第二份 |
| PUT /merge 406「Branch cannot be merged」，本地 merge-tree 却干净 | `git merge-tree --write-tree <目标tip> <head>` 打出 `[tsv_merge_pro] ... 自动完成` = 本机 tsv 驱动合开的，**GitLab 没有该驱动 ⇒ 网页必报冲突**（11-05 !5113：仅 `Text__Text.tsv`） | 新分支从目标 tip 起：目标侧没动过的文件按原提交取文件；冲突的 tsv 按 key 脚本重放（断言 tip 行==基线行再替换、新键按锚点插入，范例 `D:\X3_regatta_rankgroup_live_20261104\replay_text_v3.py`）→ 本地 ExportTable + 编译 → 新 MR，旧 MR 标题写「已由 !新号 合入」再关 |
| 冲突是因为目标已经含同一改动（df 小单 → df→dev 整合 MR 已带进 dev） | 逐行比 `origin/<目标>` 和 MR head 的改动行（11-18 !5825：dev 经 !5824→!5833 已有，只差 Text 表升级多出的一列空列）；`GET /repository/commits/<df提交>/merge_requests` 能看到整合 MR | **别重提**（新 MR diff=0），旧 MR 留 note 写去向后关闭 |
| `state=merged/closed` | show / GraphQL | merged：去做 A-8 复核；closed≠没进去，先按内容查目标分支再决定重不重提 |
| 审查机器人没出 / `AI 未产出报告` | GraphQL notes 最新一条 | close→reopen 重触发（merged 的 MR 无效，只能新 MR） |
| `cannot_be_merged` | `x3_mr_conflict_check.py --repo C:/x3-project --project x3 --mr <N>`（判据=输出>1行/有 CONFLICT，**不是 exit code**） | 见下 |

`cannot_be_merged` 再分三类：
1. **冲突只落在导表产物**（`ProtoGen/*.bytes`/`AllTableDataMd5.txt`/`VersionControl.cs`）= 分支误带了别人的 merge 提交 ⇒ 不解，**重建分支**。
2. **假冲突**（GitLab 服务端没有 tsv3way 驱动，同表不同行也判冲突；`merge_error="Rebase failed..."`）⇒ 重建分支，关旧开新。
3. **真冲突**（目标分支动了同一行）⇒ 逐字段比 base/我方/目标三值；目标已用别的方式修了同一问题 = 本 MR 该 close 不该合；否则在目标新基线上重做。

**重做 = 新分支 + 新 MR，永远不 force push**（远端 hook 拒 `Found force push`，`--force-with-lease` 也拦；rebase 后强推还会因大 tsv 全量重传卡死）：
1. `git -C C:\x3-project fetch origin <目标>`，确认 `git -C C:\x3-project diff origin/<目标> <旧分支> -- <你的表>` 的净差**只有你的改动**。
2. 基于最新目标 tip 造新提交：
   - 净差只有你的 ⇒ blob 复制法（`read-tree origin/<目标>` → `update-index --cacheinfo 100644,$(git rev-parse <旧分支>:<路径>),<路径>` → write-tree → commit-tree，`references/recipes.md` §2）；
   - 目标侧同表另有别人的新改动 ⇒ 走路径 B（row_sync 逐字节搬行）。
3. 判据：`git diff --stat origin/<目标> <新提交>` = 只你的表；净差只有你时 `git diff --quiet <旧分支> <新提交> -- <你的表>` 应为真。
4. push 新分支 → `gitlab_mr.py create`（新 MR）→ 旧 MR 留 note（去向 / 为什么卡 / 有无特殊处理）→ `gitlab_mr.py close --project x3 --iid <旧>`。
   note 用 JSON body 发（`curl --data-urlencode` 发长 note 恒 500），见 `references/recipes.md` §3。

## ☠ 坑（一行一条，细节看 memory）

- **稀疏 worktree 本地导表报「DK_xxx 不在 Display_*.asset」= 假错（2026-11-12 实证）**：sparse 里没有 client，导表回落去读主仓 `C:\x3-project\client`，那份常是旧分支，新 DK 一个都找不到。修法：`git sparse-checkout add client/Assets/Res/Config/DisplayKey client/Assets/Editor/Config/DisplayKey`，再 `X3_CLIENT_ROOT=<wt>/client python ExportTable.py`。

- **Git Bash 里 `git sparse-checkout set /gdconfig/tsv/ ...` 会被 MSYS 改写成 `C:/Program Files/Git/gdconfig/tsv/`，检出为空目录且不报错（2026-11-12 实证）**：先 `export MSYS_NO_PATHCONV=1`，设完用 `git sparse-checkout list` 看一眼再 `reset --hard`。
- **「提交号不在目标分支」≠「内容不在」（2026-11-12 062bd533aae 实证）**：合集类 MR 常按内容同步、不保留原提交，`merge-base --is-ancestor` 报不在时，先跑 `x3_row_sync_baseline_check.py`；它报「冲突」的行要逐行比 目标 vs 源分支现状（df）——目标已等于 df 最新版 = 已同步过，别再搬（搬了会把旧版行覆盖回去）。
- **稀疏 worktree 推送被 GUID 闸拦 = 多半假阳性**：闸只认盘上 .meta，稀疏检出缺别人的 meta（报 df 原有 prefab 引用悬空），在主仓跑又缺你新加的 meta。判法=被点名文件 `git diff --quiet origin/<目标> HEAD -- <它>` 为真（不是你改的）+ 你新增的每个 guid 都能 `git grep -l "guid: <g>" HEAD -- '*.meta'` 到 ⇒ `SKIP_GUID_CHECK=1 git push`（10-09 福箱 !3127 实证）
- **jolt 服务(172.20.110.33:8901)连不上 ⇒ jolt_verify 回落报 lastBuild，不是你的构建**：改直触 Jenkins `X3导配置`（`test-env-prepare-x3/scripts/jenkins_api.py` 的 `trigger_build`，参数 branch/code_branch/config_source=new），queue 常排在别人构建后，轮询 `queue/item/<id>/api/json` 的 executable.number（10-09 实证）
- **手动触发的 X3导配置 会被自动构建饿死**：dev/qa/master 合并自动排的导表持续插到前面（10-09 dev_festival queue 22143 从 10:26 排到 12:30+ 仍 Blocked，#454~#461 全是 auto）。别重复触发（多一个队列项无用），轮询 `queue/item/<id>/api/json` 的 `executable.number` 耐心等；急用就本地 ExportTable + 本地服验，远端导表只影响 beta/打包。
- **「把 !N 再提一份到 X/Y」先逐支查是否已含**：`git merge-base --is-ancestor <MR的sha> origin/<b>` + grep 改动行；master→qa 常自动回流（10-29 !4631 qa 已含 fffe8441，只需提 dev=!4634）。客户端单文件小改可直接 GitLab API 建分支+commit（`x3_config_api_commit.py` 或 `/repository/commits`），不必落 worktree
- **合并无冲突≠没问题：MR 挂着期间目标分支进了「修同一 BUG 的平行提交」**（11-02 !4852 vs master fc3f4fe3fbb X3NEW-3949，同在 `MarbleManager.ResetGameData` 加销毁球的 foreach，merge-tree 干净但合出两段重复 Destroy）⇒ 合前对 MR 每个代码文件跑 `git log --oneline <MR base_sha>..origin/<目标> -- <文件>`，有提交就读它的 diff 判是否同一问题；重复就新分支在目标 tip 上只留一份
- **禁 force push**：远端 hook 拒；重做只能新分支新 MR —— `feedback_x3_branch_strategy.md`「2026-09-09 月影华裳」②
- **功能分支 `git merge origin/<目标>` 同样会被 tsv3way 驱动吃改动**（10-19 猜酒杯卡 110：df 当天把 `TXT_PlayerTitle_ObtainDesc_114~119` 从打包行拆成 6 行，merge 后被还原成我分支的旧打包行，等于撤掉别人的修复；判据=合完 `git diff --numstat origin/<目标> HEAD` 出现非自己的 -N 行）⇒ 不合目标分支，改为 `checkout -B <新分支> origin/<目标>` + `x3_row_sync_branch.py` 搬自己的行，再算「我改的 key ∩ 目标改的 key」为空
- **tsv 禁 cherry-pick / 禁 stash pop**：tsv3way 驱动静默吃行还报成功；一律 row_sync + numstat 对账 —— 同文件「i18n 纯新增行」「stash pop 静默吞行」两节
- **DK 资产（`Display_*`/`Path_*`）跨分支冲突一律并集**，以目标为底追加我方块，反查目标侧零丢失 —— 同文件 ④
- **导表产物禁进 MR**：`ProtoGen/*.bytes`、`AllTableDataMd5.txt`、`VersionControl.cs`、`temp_dev/` 只由 CI 出；已混进就 `git checkout <merge-base> -- <路径>`（MR diff 跟 merge base 比，不跟当前 target 比）—— `reference_x3_gdconfig_truth.md` 顶节 + `workflow_x3_protected_branch_mr.md`「MR 里混进了无关改动」
- **push 卡死根因 = pre-push `ai_config_review.py` 的 `claude -p` 死锁**，不是网络；`X3_SKIP_AI_CONFIG_REVIEW=1` 重推 —— `reference_x3_gdconfig_truth.md`「pre-push 第三道卡点」
- **PNG 与 `ProtoGen/*.bytes` 走 LFS**：`git show` 只给 ~130 字节指针，grep 恒 0；看内容用 `git cat-file -p <ref>:<path> | git lfs smudge` —— `reference_x3_repo_lfs_and_pipeline_pitfalls.md` ① + 「ProtoGen/*.bytes 也走 LFS」
- **jolt 回落假 SUCCESS**：连不上 Jenkins 时报上一次构建并 exit 0；手动触发缺 `config_source=new` 读老仓 —— 同文件 ③ + `workflow_x3_auto_jolt_export.md` 09-22 节
- **判提交跟 origin 比，不跟本地比**：plumbing 推送不移动本地指针；搬行/cherry-pick 后 hash 变，按内容判 —— `reference_x3_repo_lfs_and_pipeline_pitfalls.md` ② + `reference_x3_project_repo.md` 首节
- **plumbing 在 worktree 里写 `GIT_INDEX_FILE=$PWD/.git/...` 会得空 SHA，`git push origin ":refs/heads/x"` = 删远端分支**；index 用 `$(git rev-parse --absolute-git-dir)`，每步断言非空 —— `reference_x3_repo_lfs_and_pipeline_pitfalls.md`「plumbing 推送在 worktree」
- **MR 合了再往同分支推 → 那笔进不去**；一个分支只服务一个 MR —— `workflow_x3_protected_branch_mr.md` 09-17 / 09-22 两节
- **`x3_i18n_key_diff.py` 已修（2026-09-23）**：默认读 x3-project 的 `gdconfig/tsv/i18n/Text__Text.tsv`，`--repo` 指 gdconfig 子目录会自动回退仓根；实测 origin/dev 88816 key vs origin/dev_festival 88702 key。`references/recipes.md` §4 留作备用
- **pf-robot 审查只看 diff**，推断后果常凭想象：采信方向、核实细节，别照建议改回去 —— `workflow_x3_protected_branch_mr.md`「机审四次报警的账」
- **重触发机审 = close→reopen；等结果别找新 note**：机器人先发一条「⏳ AI 代码审查进行中」占位 note，约 5 分钟后**原地编辑同一条**为报告 ⇒ 记下占位 note id，轮询 `GET /merge_requests/<iid>/notes/<id>` 直到 body 不含「进行中」（10-27 !4403 实测 10:56 占位→11:00 出报告）；报告写「仅 diff（仓库体积超限）」= 没看连带影响，共用行/撞号要自己查

**合完要说清「怎么生效」**（服务器热更/部署 × 客户端 DLC/整包 + 导表/活动开关/版本号）→ 调 skill `x3-mr-effect-check`（`python C:\ADHD_agent\KB\方法论\tools\x3_mr_effect_check.py --mr <iid>`）。

- **pre-push 的引用校验不对称（2026-11-10 钓鱼 !5327 实证）**：ActvExchange.ChangeItem→Item.ID 缺号 = 硬拦（missing_value），但 Reward.ItemID→Item 不拦、照样推上去、导表才报。依赖别人未落库的道具号时：交换/礼包等被硬拦的行先摘出来存 KB 待补（别 `--no-verify`），Reward 里的引用在 MR 说明写明「合并前置」。另：本机 Git Bash 的 `grep -P` 报 unibyte locale 不可用，抽行用 `awk -F'	' '$1==ID'`。

- **往已有 Reward 组追加一行会被 pre-push 硬拦（2026-11-10 钓鱼 !5327 两次实证）**：同一 RewardID 组的行号必须连续（「ID不连续」）、DisplayOrder 不能重复（「DisplayOrder=1 重复」）。追加行接不上原号段时，把整组（原行 + 新行，内容顺序不变）重排到新的连续号段；新行 DisplayOrder 填组内最大值 + 1。组号不变、不用改引用；重排后把新旧行号映射发给出数值的窗口同步。

## 收工汇报（给用户就这四项）

1. **MR**：`!<iid>` + 链接 + 源→目标 + state（受保护分支未合就写「待 Maintainer 点合并」，不说「已合入」）
2. **合入 commit**：`git -C C:\x3-project log -1 --format=%h origin/<目标> -- gdconfig/tsv/<表>.tsv`
3. **jolt**：build 号 + SUCCESS/FAILURE + 是否确认 `FLOW=new`（未触发/回落要明说）
4. **复核行**：`git -C C:\x3-project show origin/<b>:gdconfig/tsv/<表>.tsv | grep -P '^<ID>\t'` 的实际输出（多分支各一行）

## 关联

- 主真源 memory：`workflow_x3_protected_branch_mr.md` · `feedback_x3_branch_strategy.md` · `reference_x3_project_repo.md`（「GitLab API 访问」节的 MR 500 / GraphQL）
- 真源与老仓：`reference_x3_gdconfig_truth.md` · `reference_x3_gdconfig_truth.md`
- 导表验证：`workflow_x3_auto_jolt_export.md` · `reference_x3_repo_lfs_and_pipeline_pitfalls.md`
- 工具：`C:\ADHD_agent\KB\方法论\tools\` 下 `gitlab_mr.py` / `x3_row_sync_branch.py` / `x3_tsv_rowdiff.py` / `x3_mr_conflict_check.py` / `x3_config_api_commit.py` / `x3_reward_group_transplant.py`；条目见 `reference_x3_kb_tools_catalog.md`
- 上下游 skill：`x3-config-export`（改表 + jolt）· `x3-config-merge`（整支合并 + 丢行审计）· `x3-festival-precheck`（封包前总检）
- 本 skill 细节配方：`references/recipes.md`（sparse worktree / plumbing / GraphQL+note / i18n key 集合比）
- **提 MR 前跑撞号对账**（2026-10-10 !3305 实证：早上全分支查空号，下午别人先合进 df 占了同号）：`python C:\ADHD_agent\KB\方法论\tools\x3_new_id_collision_check.py --src origin/<分支> --dst origin/<目标>`；撞了就在本分支合入最新目标、以目标为底把自己的行改号追加，MR 描述同步写明改号。
- `gitlab_mr.py` 没有 merge 子命令：用户明说合 df 时用 API `PUT /projects/2859/merge_requests/<iid>/merge`（带 `sha` 锁定 tip）。
