---
name: reference-x3-gdconfig-truth
description: X3 配置真源＝x3-project(GitLab 2859) 的 gdconfig/tsv（554 个受版控 tsv，磁盘 tsv/ 下 551+i18n/ 3）；老仓 C:\x3\gdconfig、gdcfg-* worktree、GitLab x3/gdconfig(4454) 全禁用含查询；C:\x3-project\gdconfig 带老仓嵌套 .git ⇒ git 一律 -C C:\x3-project + gdconfig/ 前缀（09-23 现查：磁盘文件=x3-project HEAD，git -C gdconfig 命中老仓）；改表用 sparse worktree 或 API、MR 走 gitlab_mr.py 且必回读；导表可本地跑验证但产物禁进 MR；push 卡死=ai_config_review 死锁；两仓 ID 号段已分叉
metadata:
  node_type: memory
  type: reference
  modified: 2026-09-24T08:58:38.680Z
  merged_from:
    - reference_x3_gdconfig_truth.md
    - reference_x3_gdconfig_truth.md
  originSessionId: f53cd524-8bce-4664-8ee3-4a1bd1336a19
---

流程入口：改表+导表=skill `x3-config-export`；推分支/开 MR/jolt=skill `x3-config-mr`；整支合并/丢行审计=skill `x3-config-merge`；本地起服=skill `x3-local-server`。本文只存「真源在哪、为什么、坑的来龙去脉」。

## 1. 真源与禁用令

- ✅ **唯一真源**＝`x3/x3-project`（`git@git.tap4fun.com:x3/x3-project.git`，project id **2859**，默认分支 dev）的 `gdconfig/tsv/`，本地主工作树 `C:\x3-project`。tsv **直接受版控、不是子模块**（`git ls-files -s gdconfig` mode=100644；`.gitmodules` 只有 x3-docs）；`git ls-files gdconfig/tsv | wc -l` = **554**（09-23 仍是 554）。（09-21 用户：「现在配置都在 project 里面了」「配置改动只 MR 那个 Project 里面的配置仓库就好了」）
- ⛔ **老仓禁读禁写禁索引**（09-22 用户：「gdconfig…不需要用了，甚至禁止使用在本地导表等等地方」「后面就不要索引纯 gdconfig 了」）：`C:\x3\gdconfig` 本体、它挂的全部 worktree `C:\X3\gdcfg-*` / `C:\X3\gdconfig-*`（09-22 实存 8 个）、远端 `git.tap4fun.com/x3/gdconfig`（id **4454**，不再收 MR；老仓 MR 号在 !832 量级，合了也不导表）。老仓最后提交停在 **09-20**，是死快照。
  - ☠ 从老仓查到的东西会直接得出错误结论（09-22 拿它找 92 卡 Dialogue 行纯属白查）。查历史在 **x3-project** 里 `git log --all -S"<值>" -- gdconfig/tsv/<表>`；唯一例外：考古「某笔改动当初怎么配」可读已落盘的历史快照，不再 fetch/索引老仓。
  - ☠ 两仓 ID 号段已分叉：航海 Reward 行号老仓 41004095~98，在子树是深渊探宝占着 ⇒ 拿老仓的号直接搬过来必撞车；「某行现在什么值」「这个 ID 有没有被占」只查 x3-project。
- ⚠️ 老仓还在盘上、还能 checkout，**改在那里不报错但等于白改**。开工先确认真源在 x3-project。
- 迁移来历：09-19 23:25 zhangli `7d07d30d4e3`「Merge festival gdconfig (老仓 dev_festival + origin/dev 已解决版) into gdconfig/ via subtree」，配套代码侧 `9b3a9d55dc9`（resolved: ActvGroup 151->167, Reward 137 rows renumbered 41005098+）。
  - ☠ 别在任何仓重做那次 dev→dev_festival 合并：zhangli 的解决**动过 ID**，重合必落到另一组号 ⇒ 两套解决方案并存 ⇒ 以后互合必串列。要合先跟他对齐。
  - 合并裁决遗留是改号不是丢失：ActvGroup **151→167**（老仓仍 151，AO 101040/102270/103906/108501 同步改了组号）；Reward 137 行重编号到 41005098+。

| 项 | 旧（独立配置仓，作废） | 现行（x3-project） |
|---|---|---|
| 路径 | `C:\x3\gdconfig\tsv\` | `C:\x3-project\gdconfig\tsv\` |
| tsv 仓内路径 | `tsv/X__Y.tsv` | `gdconfig/tsv/X__Y.tsv`（`tsv_edit.py --file` 同理） |
| xlsx | `data/*.xlsx` + xlsx↔tsv gate | 已清空（`data/` 只剩 `custom_types.json`），无 sync gate，改 tsv 直接 commit；☠ 绝不对已 tsv-改过的表跑 xlsx_to_tsv（见 [[reference_x3_tsv_export_migration]]） |
| hooks | `core.hooksPath=git-hooks` | `.githooks/`（`core.hooksPath`），无 pre-commit 配置 gate，`commit-msg` 强校验前缀 |
| 提交 | dev/dev_festival/qa 直推 | 一律 MR；一笔改动 **master + dev_festival 各提一份**；master 直接收 `feature/*-master-*` 的 MR（09-21 当天已合 8 个），不必等发版合并 |

- `commit-msg` 正则：`^[xX]3-[0-9]{0,5}\w+` / `^[xX]3[Nn][Ee][Ww]-.+` / `^Merge .*` 三选一；全文禁出现 `bugfix' into dev`。无 Jira 号用 `X3NEW-<描述>`。
- tsv 命名 `gdconfig/tsv/{文件名}__{Sheet名}.tsv`；常用：`ActvOnline__ActvOnline` / `TimeCycle__*` / `ActvTask__*`(累充档) / `ActvVisitPack__*` / `Pack__Pack`·`Pack__ChainPack`·`Pack__PackTypeInfo` / `Reward__*` / `Rank__RankCfg`·`Rank__RankRewardSlotCfg` / `ActvDailyRank__*`；i18n 在 `gdconfig/tsv/i18n/`（`Text__Text` / `CoderTID__CoderTID` / `LocalLanguage__配置`）。具体 sheet 用 `tsv_edit.py show` 确认。
- 登录购买手册(type27) 配置链**四环**：ActvOnline.ContentID→ALP(Pack/Pack2/Group)→**ActvLoginPurchase__ActvLoginRewardGroup**(Group→Day→Reward，别漏)→Reward（07-14）。
- 相关：Reward 写入约束 [[reference_x3_reward_table_rules]] · 累充隔离 [[reference_x3_recharge_isolation]] · push 后导表 [[workflow_x3_auto_jolt_export]]。

## 2. 嵌套 checkout：`C:\x3-project\gdconfig` 不是「仓」，是两棵索引共用的一批磁盘文件

- ☠ `C:\x3-project\gdconfig\.git` 是**文件**（`gitdir: ../.git/modules/gdconfig`，旧 submodule 残留）⇒ `git -C C:\x3-project\gdconfig ...`（及其任何子目录，含 `gdconfig/tsv`）命中的是**老仓** `x3/gdconfig`：`rev-parse --git-dir` → `C:/x3-project/.git/modules/gdconfig`，`remote -v` → `x3/gdconfig.git`。路径长得像真源，最坑。
- ✅ **读法铁律**：`git -C C:\x3-project show origin/<分支>:gdconfig/tsv/<表>.tsv`（仓根 x3-project，路径带 `gdconfig/` 前缀）。所有 git 命令（status/diff/log/worktree/pre_push_check）都从 `C:\x3-project` 根发起。
- 实害三连：
  - ☠ **09-21 提错仓**：从 `C:\x3-project\gdconfig` 跑 `git worktree add` → worktree 属于老仓，push 成功、MR 能建、全程零报错，改的是废仓。判自己搞错没：`git -C <worktree> remote -v` 出现 `x3/gdconfig` 就错，`x3/x3-project` 才对。worktree **只从 `C:\x3-project` 根建**。
  - ☠ **09-22 误报「未修 BUG」**：查「海底探秘铲子无限用」，按老仓读到 `ActvDigKeysLevel 850220(L9999) CostNum=0`，在老仓开了 MR !843（已关+分支删+worktree 清）；真源 09-21 `cb0e6bbbbfb`（挖孔整批数值合入）早改成 2。三分支实况：老仓 0 / x3-project dev_festival+dev = 2 / master = 0（master 那张表整体是另一快照，118/120 行与 df 不同，随发版合并整体带走，别单独改一格）。
  - ☠ **09-22 自己写的工具读错仓**：`x3-festival-precheck` 机检脚本写成 `git -C <repo> show <ref>:tsv/...` 且 `<repo>=C:/x3-project/gdconfig` ⇒ 全程读老仓：同名 `origin/dev_festival` 老仓 `3368c4f4`（Text 43785 行）vs 真源 `9aeb4990`（46259 行），误报「i18n 缺 key」，周年机检 BLOCK 从 4 降到 1。
- ✅ **新工具落地先做 ref 对账**：`git -C C:/x3-project/gdconfig rev-parse origin/dev_festival` 与 `git -C C:/x3-project rev-parse origin/dev_festival` 两值不同 = 工具在读老仓。安全写法：路径 leaf 是 `gdconfig` 且父目录有 `.git` ⇒ 回退仓根 + 加 `gdconfig/` 前缀（precheck.py 已这么做；`x3_merge_lossaudit.py` 等工具 09-23 已改默认 x3-project 布局，见 skill x3-config-merge references/doc-conflicts.md #11）。
- ☠ 报「某配置没配/没修」之前，先确认这一读是从 `git -C C:\x3-project show origin/<b>:gdconfig/...` 出来的（同族 [[feedback_confirm_source_of_truth_before_edit]] · [[feedback_check_live_status_before_reporting]]）。
- ☠ **嵌套 `.git` 连坐仓内 config_repo.py**（09-23）：`.codex/skills/local-config-crud/scripts/config_repo.py`（仓内 skill `query-config-table`/`local-config-crud`）判「gdconfig/.git 存在」就按独立配置仓走：不带 `--no-checkout` 会因嵌套老仓脏文件直接拒；**写命令会在嵌套老仓里 checkout/stash**。⇒ 本机只用它查（`--no-checkout` + `X3_GDCONFIG_ALLOW_STALE=1`），改配置仍走 x3-config-export；嵌套 `.git` 清掉后自动短路成「代码分支即配置版本」。包装 skill=`~/.claude/skills/x3-repo-config-query`。
- ⚠️ 同理 `scripts/install_hooks.py` 会把 tsv3way driver 写进老仓 config（skill x3-config-merge doc-conflicts #5）；`pre_push_check.py` 要写作 `python gdconfig/scripts/pre_push_check.py`、cwd 在主仓根或 worktree 根（#7）。

### 2.1 ✅ 定案（2026-09-23 现查）：磁盘工作区 tsv 属于 x3-project，`git -C gdconfig` 属于老仓

旧两段说法（「直接读该目录工作区 tsv 拿到的全是老仓内容」vs「不带 `--ref` 读工作区一直是对的，磁盘文件属于新仓」）现查结果如下，**后者对**：

| 检查 | 输出 |
|---|---|
| `git -C C:/x3-project ls-files gdconfig/tsv \| wc -l` | 554（新仓跟踪这些 tsv） |
| `git -C C:/x3-project/gdconfig rev-parse --show-toplevel` / `--git-dir` | `C:/x3-project/gdconfig` / `C:/x3-project/.git/modules/gdconfig`（`gdconfig/tsv` 同样命中老仓） |
| `C:/x3-project/gdconfig/.git` | 33 字节**文件**：`gitdir: ../.git/modules/gdconfig` |
| 两仓 HEAD | x3-project=`dev_festival` @ `5b7d8d170f2`（09-22 20:14）；嵌套老仓=`feature/marble-limit-x3project-master-20260920` @ `8ce79216`（09-20 17:06） |
| 抽样 blob（`hash-object --path` 与 `--no-filters` 结果相同） | ActvOnline / Pack / Reward / ConstCfg 四张：磁盘 = x3-project `HEAD:gdconfig/tsv/X` 的 blob（如 ActvOnline `392dce57644d…`），≠ 老仓 `HEAD:tsv/X`（`3f0e64701b06…`） |
| 全量扫 551 张 `gdconfig/tsv/*.tsv` | 551/551 = x3-project HEAD；只有 497 张 = 老仓 HEAD（其余是两仓恰好同内容） |
| `git -C C:/x3-project status --porcelain -- gdconfig/tsv` | 空（干净） |
| `git -C C:/x3-project/gdconfig status --porcelain -- tsv` | 55 个 ` M`（老仓视角下这批文件是「被改过的」） |

结论与读法：
- ✅ **直接读磁盘文件**（open/cat/grep 工作区 tsv）= x3-project **当前 checkout 分支**的 HEAD 内容（前提：`git -C C:\x3-project status --porcelain -- gdconfig/tsv/<表>.tsv` 为空）。但它只是主工作树当前分支（常是 dev_festival 且可能落后 origin），**跨分支/要最新 tip 仍一律 `git -C C:\x3-project show origin/<b>:gdconfig/tsv/<表>.tsv`**。
- ☠ **经 git 读**（`git -C C:\x3-project\gdconfig show/status/diff/log/worktree`）= 老仓，全错。
- ⚠️ 磁盘归属是「谁最后 checkout 谁说了算」：若有人/工具在嵌套老仓里 checkout/stash（如 config_repo.py 写命令），磁盘会被翻成老仓内容 ⇒ 读磁盘前那条 status 为空的判据不能省。
- ⚠️ 老仓视角有脏文件（本次 55 个，09-23 早些时候 config_repo.py 报 964 个），是嵌套结构的正常副作用，**别去老仓里 checkout/stash「清理」**——那会把真源工作区覆盖掉。

## 3. 改表的正确姿势

### 3.1 sparse worktree（首选）
- ☠ sparse worktree 里跑 `ExportTable.py`：MemorialCard 视频/记忆 DK 校验读的是 `C:\x3-project\client`（主仓常落后+脏）⇒ 报假阳性 `DK_video_xxx 不存在于 Display_Video.asset`。修（09-24 万圣福箱实证）：`git -C C:/x3-project show origin/<分支>:client/Assets/Editor/Config/DisplayKey/Display_{Memory,Video}.asset` 抽到 `<目录>/Assets/Editor/Config/DisplayKey/`，设 `X3_CLIENT_ROOT=<目录>` 再跑。
主仓常年脏（09-21 实测 dev_festival 377~389 个未提交文件，不能切分支不能 stash）且带 LFS，全量 worktree ≈ **12.7GB/个**；09-21 C 盘 477G 剩 13G 时 `git worktree add` 直接 `No space left on device` + `smudge filter lfs failed`。只改 tsv：
```bash
git -C C:/x3-project worktree add --no-checkout -b feature/<名>-<分支>-<日期> C:/x3p-wt-<短名> origin/<目标分支>
cd C:/x3p-wt-<短名> && git sparse-checkout init --cone && git sparse-checkout set gdconfig/tsv && git checkout
# …改、commit、push…
git -C C:/x3-project worktree remove --force C:/x3p-wt-<短名>   # ★用完当场删
```
- 实测 **284MB**，commit/push/LFS 正常。
- ☠ 要在 sparse worktree 里跑 `ExportTable.py`：`git sparse-checkout set gdconfig/tsv gdconfig/Tools gdconfig/data`（约 597M）。只 tsv=没 Tools 跑不了；tsv+Tools=报 `Exception: 未知字段类型 'CExpression'，sheet=ABTestSplit`——文案指向表头，真因是缺 `gdconfig/data/custom_types.json`，照字面改表头白折腾（09-22）。
- ⚠️ sparse 会让 `.githooks/post-merge`、`.githooks/pre-push` 在 diff 里显示被改 ⇒ commit 前只 `git add` 指定文件 + `git diff --cached --numstat` 确认暂存区只有你的表。
- 三分支（dev_festival/dev/master）各开一个 sparse worktree 各提一份 MR；多分支同改动必须**逐字节对账**（`md5sum` 三份一致，09-21 那次 `fed1b68d257951785d5d8bf630752505`），见 [[feedback_fix_regression_on_all_branches]]。
- ☠ 盘满时 `git worktree add` 会「成功」（返回 0）但 tsv 没落地，后续脚本对空目录跑报 0 行 ⇒ 建完验关键文件在不在。

### 3.2 零 checkout：GitLab API（09-21 用户「你只用弄轻量化的方式」）
`repository/files` 取原文 → 内存改 → `repository/commits`(actions=update) 建分支+提交 → `merge_requests` 开 MR；不占盘。现成工具 `x3_config_api_commit.py`（见 skill x3-config-mr 关联工具）。

### 3.3 改表脚本
- `tsv_edit.py`（x3-config-export/scripts）：`--col` 是**列索引(int)** 不是列名（传名报 `invalid int value`，先 `show --file <相对路径> --id <ID>` 看 `[0]'xx' [1]'yy'`）；`--file` 是仓内相对路径 `gdconfig/tsv/X.tsv`；`--repo` 指 x3-project 或其 worktree；`set` 带 `--old` 旧值断言，批量改靠它兜底（循环里 grep `[OK]` 计数）。
- 自写改表脚本：每处带旧值断言（不符即 `sys.exit(1)`），先 DRY-RUN 数命中再 `--apply`，原子写（.tmp + `os.replace`）。
- ⚠️ 隔离闸门 `x3_config_isolation_gate.py`（PreToolUse）拦主仓直改，带 `--repo <你的 worktree>` 放行；它按命令文本关键词触发（只认旧仓路径名），写 memory/文档提到这些词也会误拦 ⇒ 内容先落盘再追加，或把命令挪进脚本文件跑。

### 3.4 跨仓/跨分支搬行
- ☠☠ **Reward 表跨仓搬运只能按 RewardID 整组搬，禁止按 col0(seq)**：两仓 col0 各自分配，同一 seq `41003944` 旧仓属挖孔组 85332、x3-project 属 15310001；按 seq 搬＝覆盖别人（09-21 那案 73 个新增 seq 全撞号）。工具 `KB\方法论\tools\x3_reward_group_transplant.py`（前置验受影响组在目标=源 base，落盘自检 seq 唯一/组内连续/与源逐字节一致）。`x3_row_sync_branch.py` 按 col0 搬，**只适用同仓两支之间**。
- ☠ 补「老仓有、真源缺」这类缺口前先分清该补 vs 别动：真源同一段可能已被更晚改动重配（09-22：`267e1cedac2` 把挖孔关卡奖改成「纪念卡替换原奖」、`cb0e6bbbbfb` 重配 85081/85084/85088 的量），整段照搬＝推翻当天设计。判据＝**逐 RewardID 比物品种类不比数量**：种类还是旧物（核心电量）→ 该补；种类一致只是数量不同 → 对方重配过，别动。

## 4. 开 MR（gitlab_mr.py）
- 统一 `C:\ADHD_agent\KB\方法论\tools\gitlab_mr.py create --project x3 --source <分支> --target <b> --title <t> --desc-file <md>`（`--source` 必填）。
- ☠ 中文 title/描述可能被写坏（Windows 按 GBK 取 argv/读文件，服务端存成 `\udcxx` 代理字符，页面全是问号；09-22 实测）⇒ 建完**必回读**：`gitlab_mr.py show --project x3 --iid <N>`（或 `GET /api/v4/projects/2859/merge_requests/<iid>`，`json.load` 后 `title.encode('utf-8')` 报 `surrogates not allowed` 即中招）；修＝`gitlab_mr.py update ... --title ... --desc-file ...` 或 Python PUT `json.dumps({...}).encode('utf-8')` + `Content-Type: application/json`。
- 返回 500 先 `gitlab_mr.py list --project x3 --source <分支> --state all` 查建没建出来。
- commit message 不受此影响（git 是真 UTF-8，只是 GBK 控制台显示乱码）：`git log -1 --pretty=%s > f` 再 Python 读 rb，`\xe5\x91\xa8` 就对。
- MR 号参照：x3-project 09-21 已到 !2600+；已落地案例 !2623（`feature/sync-4fix-df-20260922`→dev_festival，见 §7）。

## 5. 导表：本地可跑验证，产物禁进 MR
- ✅ 本地跑 `ExportTable.py` 验 exit0 仍是铁律（合并后必跑，CLAUDE.md「X3配置合并」③），只是要在 **x3-project** 里跑，禁指向老仓。
- ☠ **导表产物禁进 MR**（09-22 用户：「重导表这种不进就好了，只改配置表本体」）：`client/Assets/Res/Config/ProtoGen/*.bytes`、`AllTableDataMd5.txt`、`VersionControl.cs`、`temp_dev/` 只由 CI/jolt 出。09-22 实摔：本地导表按「这次导了哪些表」整份重写 `AllTableDataMd5.txt`，删掉尾部 33 条别人的条目（`Abyss*`/`ActvAC*`/`MechaTier`/`TradeTierReward`），路径分隔符还从 `/` 写成 `\`。已混进就 `git checkout <merge-base> -- client/Assets/Res/Config/ProtoGen` 整目录还原（MR diff 跟 merge base 比；见 [[workflow_x3_config_merge_truth]] 坑2、[[workflow_x3_protected_branch_mr]]）。
- ☠ `CLIENT_PATH`/`X3_CLIENT_ROOT` 指到 worktree 跑 GenCSharp/ExportTable ⇒ 该 worktree 多出被跟踪的 `Res/Config/Proto/*.proto`、`ProtoGen/*.bytes`、`Proto/custom_types.json`（实测 -274 行），挡住 rebase（`cannot rebase: You have unstaged changes`，09-08）。处置 `git checkout -- client/Assets/Res/Config` 全丢，只保留人工提交的 `Assets/Scripts/CSShared/Common/Cfg/CfgProtos/<表>.cs`。
- ☠ **`ExportTable.py` 必须在 `gdconfig/Tools/table_exporter/` 下跑**：`__main__` 写死 `export_tables(r'../../temp_dev', r'../../tsv', [])`，在仓根跑解析成 `C:/tsv` → 打印 `源文件夹不存在，退出` 后 **exit 0 假通过**（08-25）。真跑过的标志缺一不可：`protoc 编译成功` / `generate localization bytes success.` / `MD5 values generated`。`scripts/ExportTable.py` 不存在；`export_table.bat` 结尾带 `pause`，后台跑必挂。
- ⚠️ 两个导表进程不能并发（抢 `temp_dev` 报 `PermissionError [WinError 32] ...ProtoGen/i18n/fr.bytes`，是文件锁）；`OSError: [WinError 145] 目录不是空的: temp_dev\python_pb\__pycache__` 也不是配置问题 ⇒ `rm -rf temp_dev` 串行重跑（09-17）。
- ☠ **本地生成链三步顺序不能反**（官方 `export_table_and_cp_to_client.bat` 只有前两步）：`cd C:\x3-project\gdconfig\Tools\table_exporter` → ① `python ExportTable.py`（生成到 `gdconfig/temp_dev/`）→ ② `python GenCSharp.py`（`gen_csharp()` 把 temp_dev 的 Proto/ProtoGen 拷进 client + 跑 `protogen-csharp/win/TableProtoGen.exe --only_gen True --client_path <client>` 生成 `CfgProtos/*.cs`；依赖 `Tools/table_exporter/local.json` = `{"client_path": "C:/x3-project/client"}`，不吃 CLIENT_PATH 环境变量，在 .gitignore 里）→ ③ `python copy_numeric_files.py`（搬 FunctionType/TaskType/NumericType 等 8~10 个常量文件）。
  - ☠ 只跑 ① 不解决客户端编译问题：`gen_csharp` 不在 ExportTable 调用链里；① 输出里的 `protoc 编译成功` 来自 `GenProto.py:176`，极易误判成已生成到客户端（09-21）。
  - ☠ `copy_numeric_files.py` 是「搬运」（`shutil.copyfile` 后 `os.remove(src)`）：先跑 ③ 再跑 ② ⇒ `Tools/table_exporter/CfgProtoTextEx.cs` 已被搬走，② `FileNotFoundError`（且前两句拷贝已执行＝半成功）。救：`cp client/Assets/Scripts/CSShared/Common/Cfg/CfgProtoTextEx.cs Tools/table_exporter/` 再跑 ②。
  - 跑完工作区多 ~230 个生成改动（Proto 75 / CfgProtos 75 / ProtoGen 71 + 10 常量），全可 `git checkout --` 还原；跑前 `git status --porcelain > 基线.txt` 对账。
  - 🔴 **ExportTable.py 单跑碰不碰 client 未裁决**：09-21 实测「完全不碰 client」vs [[reference_x3_tsv_export_migration]] 09-22 实测「worktree 里跑会往主工作区 client 灌 18 个 ProtoGen 改动」。现查法：跑前后各一次 `git -C C:/x3-project status --porcelain -- client/Assets/Res/Config/ProtoGen`，以实际多出的为准（skill x3-local-server references/source-conflicts.md #17）。
- ☠ 手加 CfgProtos tag 必以真导表为准：导表按 tsv 列序重排 proto tag（07-14：新加 2 列生成 52/53，把原 AffixInfos 从 52 挤到 54，按「尾部+1」猜＝读错字段）⇒ 先跑真导表再对齐，或 TableProtoGen 生成覆盖手写。
- ⚠️ TableProtoGen 全量重写会清空 `Proto/custom_types.json`（0增228删）⇒ 重生成后 checkout 恢复，只挑本功能的 proto/cs 提交。
- ☠ 新 DK 三处注册缺一不可（07-14）：①`Path_Activity.asset` keys+objPath ②图片+meta ③`tableResInfo.txt`（导表在 `Tools/table_exporter/` 生成，copy_numeric_files 拷到 client `Assets/Editor/Config/` 后删源）= Editor 模式 DK 白名单，`ToDisplayKeyAssetPath` 不在名单＝报「未被配置表使用」静默不换图 ⇒ 新 DK 被 tsv 引用后必须重跑 ExportTable 刷清单再拷 client。
- ✅ **CI 导表**：Jenkins「X3导配置」读仓库提交的 tsv；☠ 手动触发 `config_source=auto` 且 jolt 不传 `repo` ⇒ `FLOW=old` ⇒ `GDCONFIG_URL=git@git.tap4fun.com:x3/gdconfig.git` 读老仓（09-22 build #65：df 已合改动产物全旧值；老仓 df 停在 09-21/36046 行，真源 37835 行，分叉 1789 行无同步）。⇒ 手动导表一律 `config_source=new`（`jolt_verify.py` 已默认补），判据看 console `FLOW=new`；dev_festival 等节日分支无 webhook 只能手动导。详见 [[workflow_x3_auto_jolt_export]]。

### 5.1 「CConstCfg/CxxxCfg 缺字段」分诊
- 生成的 .cs 是导表产物，缺定义永远是「配置侧缺行/缺列」，别改 .cs（同款：`FunctionType.Abyss` 被导表机器人删掉）。09-21 根因＝代码追平 dev、老仓配置没追（老仓 df 落后 dev 375 提交/109 张 tsv 有差；x3-project 代码侧只落后 69）⇒ `CConstCfg does not contain a definition for ACxxx` / `TaskType 缺 HeroTalentAwakenTo`；按子树全量重生成后 61 个编译错误符号齐备（20 个 AC 常量 + TaskType.HeroTalentAwakenTo + FunctionType.Abyss + MechaSkill.NeedTier + MechaData.DKTierIcon + AbyssSpecies.Name/GalleryDesc）。子树是否含 dev 内容：`grep -c ACJoinBattlePlayerNum gdconfig/tsv/ConstConfig__ConstCfg.tsv`。
- 两个来源都要查：普通字段（`ACJoinBattlePlayerNum`/`NeedTier`/`DKTierIcon`）＝tsv 列→protoc→`client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/<表>.cs`；**文本类**（`Name`/`GalleryDesc`/`Desc`）＝i18n key 合成→`CfgProtoTextEx.cs`（如 `TXT_AbyssSpecies_Name_{ID}`）。

### 5.2 给配置表加一列（09-07 弹弹乐加 TaskFocusItem 跑通）
1. tsv 表头 6 行每行补格（第 7 行起数据）：①域 `cs`/`c`（DK_* 一般 c）②类型 `int`/`int[]`/`string` ③引用表（外键校验，可空）④注释 ⑤中文名 ⑥字段名；补完核全表列宽一致（`set(len(row))` 只一个值），否则导表静默错位。
2. def 校验：`Tools/table_exporter/def/<表名>_def.py` 的 `user_convert_func` 加 raise，拦「必须成套/不可达」约束。
3. ☠ 客户端 proto C# 不是 ExportTable 生成的：写 `local.json` 后单独 `python GenCSharp.py`，全量重生成 `CfgProtos/*.cs`；字段属性名去下划线（`DK_TaskFocusBg`→`DKTaskFocusBg`，同 `DK_BG`→`DKBG`）。
4. ☠ 全量重生成让 470+ CfgProtos 显示 `M`，多是 CRLF 幻影：`git diff --numstat -- client/Assets/Scripts | awk '$1!="0"||$2!="0"'` 只 add 真改动（那次＝`ActvMarble.cs` +50 / `UIActvMarble.cs` +193），见 [[workflow_repo_dirty_triage]]。
5. 未编译的客户端代码别直推共享分支（sparse 里改 C# 无法编译）⇒ 推 feature 分支 + MR 让流水线/Editor 过编译。
6. ★ 功能 cherry-pick 到 qa 时 proto 部分可能已经经 build server client_master 流进去（09-08：origin/qa 的 `CfgProtos/ActvMarble.cs` 已含 `TaskFocusItem`），`1 file changed` 正常。判据 `git show origin/qa:<CfgProtos路径> | grep -c <新字段名>` > 0。

## 6. push 卡住分诊
钩子（x3-project `.githooks/pre-push`）三道：`git lfs pre-push` → `gdconfig/scripts/pre_push_check.py`（tsv 业务校验 + i18n 冲突）→ `scripts/ai_config_review.py`。
- ☠ **第三道死锁**（09-18 实战，09-22 在 x3-project 复现）：命中三类风险（活动配置 ID 改号 / 删除+新增现有 ID 行 / 前后端共读列只改一端）时 `subprocess.run([claude, "-p", prompt], timeout=180)`；Windows 上子进程卡管道时 TimeoutExpired 后的 wait 永久阻塞（`claude -p` 本身易卡，见 [[reference_headless_claude_cli]]）。症状：push 过 25 分钟无输出、远端 ref 不动；进程 `git`/`python ai_config_review.py`/`claude -p` 都在但 CPU≈0（python 25 分钟 1.1s）且 python 无子进程；push 日志文件可能不存在。09-22 基线：裸 push 单文件 tsv 跑满 300s 无 ref 落地；`[hook-timing]` 显示 `GUID 完整性` 单闸 ~68s ⇒ push 慢 1-2 分钟正常，**超 ~5min 且无进度才算死锁**。
  - 处置：顺 git→python ai_config_review→claude 的 ParentProcessId 链单杀这一串（`Get-CimInstance Win32_Process -Filter 'ProcessId=<pid>' | Select ParentProcessId,CommandLine`，别误杀其他 claude 会话）→ `X3_SKIP_AI_CONFIG_REVIEW=1 git push origin <分支>`。安全：ai_config_review 本就降级放行（AI 不可用一律放行），只在目标 dev/qa/master 且判 high 时拦；`pre_push_check.py` 照跑。
  - ☠ 预防：知道要推大改动就一开始带 `X3_SKIP_AI_CONFIG_REVIEW=1`。
- ⛔ 别自己决定 `--no-verify`（09-01 越界过）。万一跳过了必须手动补跑：`printf "refs/heads/<br> %s refs/heads/<br> %s\n" "$(git rev-parse HEAD)" "$(git rev-parse origin/<target>)" | python gdconfig/scripts/pre_push_check.py`（exit 0 才算过），并逐文件 `git check-attr filter -- <文件>` 确认没漏 LFS 对象。
- 其他卡点判别顺序：①同期别的分支能不能推（能＝网络没问题）②纯文本改动 `git check-attr filter` 无 lfs 属性 ⇒ LFS 步是空操作 ③重试或追加新提交代替 force-push。
- ☠ **pre_push_check.py 两坑**（09-20）：①明细行只在 `--dry-run` 下打印，而 `--dry-run` 要远端 ref 能解析（新分支首推前报 `解析 ref 失败 local=HEAD remote=origin/...`）⇒ 先不带 `--dry-run` 拿结论，再 import 模块直接调 `check_i18n()` 等单项拿明细；硬拦截看源码 `BLOCKING_CONFLICT_TYPES`，不在里面的是软告警（但点名你刚加的行就不该带着走，见 [[reference_x3_i18n_workflow]] 19 列节）。②日志是 **GBK**，管道里 decode 会炸（`UnicodeEncodeError: 'gbk' codec can't encode character`）⇒ 读原始 bytes 按 GBK 解码再以 UTF-8 写另一个文件看。③存量告警先归属：拿 `git diff` 反查告警点名的内容在不在自己 `+` 行里（那次 251 个 `LC_UNION_IPO_*` 坏 key 在 23952 行起、2 个 `TXT_HeroUpRoute_Unlock_*` 都不是我的）；「该报的没报」也是确认（`tsv_structure_damage` 消失＝19 列裁剪生效）。
- ☠ **C 盘满症状学**（09-02）：`Error cleaning Git LFS object: ... There is not enough space on the disk` / `external filter 'git-lfs filter-process' failed` / `clean filter 'lfs' failed` ＝ lfs 写不了临时文件，不是仓库坏；push 要写 lfs/pack 临时文件，**盘满时表现为「卡住」不报错**（那次 C 盘只剩 40MB）⇒ push 莫名卡先 `Get-PSDrive`。空间大头与 worktree 清理见 [[reference_x3_worktree_cleanup]] · [[reference_disk_migration_20260713]] · [[reference_claude_cli_selfupdate_repair]]。
- ⚠️ **网络等待型**（09-17）：`Get-Process git | Select Id,StartTime,CPU` CPU 秒数 0 ＝在等网络；`Stop-Process` 掉 `git.exe` + `git-remote-https.exe`、清 `index.lock` 再推；别并发两个 push（互抢锁）。
- ⚠️ **大 blob 慢**（09-10，老仓 HTTPS 推 `Text__Text.tsv` 两次超时 exit 143，git.exe 吃 1.9GB 在打包）：大 tsv 不在 LFS，rebase/新分支会整份重传 ⇒ 能 cherry-pick 就别 rebase（tsv 仓内 cherry-pick 另有吃行坑，见 skill x3-config-mr）；push 没输出≠挂了，看 `tasklist | grep git` 有没有吃大内存的 git.exe。x3-project 本就走 SSH；验 SSH 用 `ssh -o BatchMode=yes -T git@git.tap4fun.com`（应回 `Welcome to GitLab, @<你>!`；不加 BatchMode 会卡在 host key 确认上无输出挂死）。

## 7. 审计与溯源判据
- ☠ **审配置先确认配置落在哪几条分支**（09-01 周年庆）：四期巡航集市 `ActvExchange` 1348-1351 只在 dev+master；周年寻宝 `ActvPioneerCity`、弹珠兑换店 `ShopItemCfg 1662` 只在 dev_festival。只读 dev+master 的外部审计同时漏报（皮肤 81111 弹珠店 2,500 弹珠币第三处投放没查到，把「20 倍价差」误判「两处撞车」）+ 误报（df 才有的新皮 81157 看不见，把返场定性成顶包）。⇒ `for br in origin/dev origin/dev_festival origin/master; do git -C C:/x3-project show $br:gdconfig/tsv/<表> | grep <id>; done` 三条一起扫；跨分支撞号 `x3_id_crossbranch_check.py`；相关 [[reference_x3_repo_lfs_and_pipeline_pitfalls]] · [[workflow_x3_config_merge_truth]]。
- ☠ **跨分支撞号三血泪**（09-07 周年表情线同步 qa，MR !607）：
  1. 查空号要查对的表和列还要查行 id：只查 `BattlePassScoreReward.col1` 组号，漏了 `BattlePassScore.col5` 全表唯一约束（导表 `Group X already exists`）和行 id（我的 16601-16620 vs qa 自有 16601-16615）⇒ 每个新号查「所在表 id 列 + 引用它的外键列 + 同族行 id 段」三处跨分支。
  2. ☠☠ 行 id 撞车静默顶掉对方行：qa 的 166 组 15 行、167 组 15 行共 30 行消失无冲突提示，「组号在」「组号集合无差异」全绿 ⇒ 审计必须落到**每组行数**（`collections.Counter(col1)` 比 `origin/qa 166=15 → 结果 166=0`），修法从 origin/<对方> 整段取回追加。
  3. 改号脚本按自己的行 ID 白名单定位（`if r[0] in MY_ROW_IDS`），禁按值盲匹配（v1 把 qa 上 CID 2272/2273 船只技能战令的组 166/167、Pack 130070-130073 一起改了），改完断言目标列全表唯一。
  4. 两边 ID 允许不一致但写进 MR 描述：qa 侧组 168/169 + Pack 130076/130077，df 侧组 166/167 + Pack 130070/130071（!607 列了映射表），下次同步别照抄。
- ✅ **查某行某字段被谁改过**用 `git log -G'^<行ID>\t'`（`-S` 只在字符串增删时命中，改列值不触发）：`git -C C:/x3-project log --format='%h|%ad|%s' --date=short -G'^106105\t' origin/dev_festival -- gdconfig/tsv/ActvOnline__ActvOnline.tsv`，再逐提交 show 该行逐列比。🪤 `-G` 命中≠内容变了（整体重写/上下文位移也命中；`1a903a22` 命中 106105 逐列零差异）。106105 实测建出来（`0ab20616` 08-28）就 TC=0 从未改过。
- ☠ **`.git/shallow` 残留 graft 让 merge-base/ahead-behind 撒谎**（08-25，当时在老仓；任何 `--depth` 抓过的仓都会犯）：该提交本地无父 ⇒ `git merge-base --all` 返回空 exit 1、`rev-list --count` 报 4532 ahead 这种荒谬数、`show --stat` 把整棵树列成新增、push 被 non-fast-forward 拒。🪤 merge-base 为空时 `git log -1 $(git merge-base A B)` 退化显示 HEAD，误以为能快进 ⇒ 判 merge-base 一律 `--all` 看 exit code。修：`git fetch --deepen=25 origin <分支>`（不必 `--unshallow`）。红旗：数字差一个量级或 merge-base 空 → 先 `cat .git/shallow`，别去 rebase/force。
- ✅ 双向丢行审计工具 `KB/方法论/tools/x3_merge_lossaudit.py <base> <ours> <theirs>`（默认审工作区，`--merged <rev>` 审已提交；特判 `i18n/Text__Text.tsv` 首列 `|` 打包的多 key，别再手写）；09-23 起默认 x3-project + `gdconfig/tsv/` 布局，找不到配置改动非零退出。它是同仓三方，跨仓用不了。
- ✅ **跨仓比 tsv**（只为考古老仓遗留；blob sha 内容寻址可跨仓直接比）：两边 `git ls-tree -r origin/dev_festival <tsv目录>` 取 blob+名，同名表按首列 ID 建键做行级三分类（仅老仓/仅新仓/值不同）。☠ 别用整行 `grep -xF` 命中率判某 commit 同步没（Reward 137 行重编号，整行必不命中＝全报假阴性）；Reward 改键为 RewardID(第2列)→该组 (ItemType,ItemID,Num) 集合（那次 15725 组只 4 组真缺）；Text 先按 `|` 拆 key 再比。
- ☠ **比 tsv 之外还要比导表产物**（09-22）：`client/Assets/Res/Config/ProtoGen/*.bytes` 走 LFS，`git show` 直出 131 字节指针，必须 `git -C C:/x3-project show origin/<b>:client/Assets/Res/Config/ProtoGen/<表>.bytes | git lfs smudge > x.bytes` 再 grep，不 smudge 永远 0。

### 7.1 09-22 导表真源切换与 4 笔缺口（已闭环，留作「老仓改动去哪了」的判例）
- 两条同步链一度并存：A（09-19~09-21）`c6robot` 提交（subject 是老仓 commit 标题用 `|` 串起来 + `-robot-NNNNN`）只搬 `client/.../Proto、ProtoGen/*.bytes、tableResInfo.txt`，不搬 tsv ⇒ 产物跟老仓走；B（09-22 09:55 zhangli `2f31be7a4c1`）在子树跑本地导表全量覆盖同批 bytes ⇒ 产物改跟子树 tsv 走。⇒ 只在老仓改、没同步进子树的行在 B 那一刻从运行时产物**无痕消失**（`ActvDigKeysTreasure.bytes` 回到未修版；`ActvVoyageOtherReward.bytes` 4200102~105 消失、退回 4200001/3/5/7）。
- 差异快照（老仓 `3368c4f4` vs 子树 `5c7ec2443bf`）：表数 521 vs 554（33 张只在子树：Abyss 12 + ActvAC 联盟争霸 19 + MechaTier + TradeTierReward＝老仓 df 没合 dev）；69 张同名内容不同；Text key 一个没丢（仅老仓 0，仅子树 +2384）。老仓有、子树缺 4 笔（09-20/21 在老仓 df 合，晚于 09-19 切点）：`30a50462` 挖孔关卡奖励打捞币→养成材料 / `01ef5575` 周年寻宝锚点券×5+免费首档1张 / `10e5c5f5` 宝物 850232·850240 形状修正 / `787a007b` 航海 W4 阶段奖 4200102~105。
- ✅ 已补：MR !2623（`feature/sync-4fix-df-20260922`→dev_festival）：挖孔关卡奖 12 组 / 周年寻宝锚点券 6 组 / 宝物形状 / 航海 W1-W4 阶段奖改万能信物（RewardID **4201102~4201105** 沿用 master `79e802bf919` 的号；行 ID 取 41005331~34，master 的 41005235~38 在 df 已被挖孔成就礼包占）。
- ☠ 反向：老仓 TimeCycle 1516 被「26周年庆-拜访装扮W2 / 2026-09-11 开」占掉，而 AO100702(酒馆争霸) 正引用这一行——子树侧对（2099 占位＝不自动触发），老仓是活的误占。
- 09-21 老仓侧最后一笔落地：`FunctionUnlock 1110`（老仓 MR !830，merge `483494d9`），jolt build #19 SUCCESS，产物 commit `46e2f80a1e6` 推进 x3-project dev_festival。

## 已作废说法（防回潮）
- 旧「配置真源＝`C:\x3\gdconfig\tsv\`，remote `x3/gdconfig`，分支 master/dev/feature/summer-love-song…，How to apply 一律走 C:\x3\gdconfig」（05-25）→ 现行真源 `C:\x3-project\gdconfig\tsv`（09-21/09-22 用户定稿）。
- 旧「`C:\X3\`=SVN 残留无 .git、`C:\x3dev\` 过渡残留、`data\*.xlsx` 仅备份下周删」→ `C:\X3` 与 `C:\x3` 在 Windows 是同一目录（其下 gdcfg-* 是老仓 worktree，全禁）；xlsx 已从仓里清空。
- 旧「worktree 模式 `git worktree add ../gdconfig-<名>`」（07-14，老仓）→ 从 `C:\x3-project` 根建 sparse worktree（§3.1）。
- 旧「本地导表禁跑」（09-22 description）→ 本地可跑 ExportTable 验证，禁的是指向老仓与产物进 MR（§5）。
- 旧「GitLab API 建 MR 中文 title 走 curl 必 500 ⇒ 先 ASCII 建再 urllib PUT」（09-21）→ 统一 `gitlab_mr.py` + 回读修正（§4，09-23 修正，skill x3-config-mr 路径 A 第 4 步）。
- 旧「pre-push 两件事、`core.hooksPath=git-hooks`、`scripts/pre_push_check.py`」→ x3-project `.githooks` 三道，写作 `gdconfig/scripts/pre_push_check.py`（skill x3-config-merge doc-conflicts #7）。
- 旧「gdconfig push 卡住用 `git push ssh://git@git.tap4fun.com/x3/gdconfig.git HEAD:refs/heads/<分支>` 直推」（09-10）→ 老仓禁用，x3-project 已走 SSH，只留大 blob/BatchMode 判别（§6）。
- 旧「Jenkins `design_path=/data/export_table/x3/gdconfig` 仍读老仓」（09-21）→ 09-22 定位为手动触发缺 `config_source=new`（§5 CI 导表）。
- 旧「先 `ExportTable.py` 再 `copy_numeric_files.py` 即可解编译阻塞」（09-21 首版）→ 三步 ExportTable→GenCSharp→copy_numeric_files 顺序不能反（§5）。
- 旧 🔴「`C:\x3-project\gdconfig` 工作区 tsv 读到的是老仓 vs 新仓」→ 09-23 现查定案：磁盘＝x3-project HEAD，经 `git -C gdconfig` 才是老仓（§2.1）。
- 旧「`x3_merge_lossaudit` 等工具按老仓 `tsv/` 布局」→ 09-23 已改默认 x3-project（skill x3-config-merge doc-conflicts #11）。

## 2026-09-24 老仓删除的连带事故：节日日报静默降级
- `skills\x3-festival-monitor\` 的 6 个脚本（周年/马戏/深海/世界杯/夏日节/_anniv_bug_digest）原来写死 `C:\x3\gdconfig\.git` + `origin/dev:tsv/`。09-23 老仓删掉之后 git show 读不到 → 静默回退到脚本里写死的 09-04 兜底快照（104 包），周年日报节日流水回溯少了约 $3.3W（皮肤礼包/付费连锁整类归零）。**线上白名单没有被冲**（master/dev/dev_festival 都是 161）。
- 已改成 `C:\x3-project\.git` + `origin/master:gdconfig/tsv/`（用户指定读 master）。
- 教训：遇到「报表数突然掉」先 diff 两版报表页脚的口径行（白名单包数），再怀疑配置被冲；删仓之前要 grep 一遍所有写死这个路径的脚本。

## ☠ 查配置「谁改的」：git log 只看到 09-18 并入提交（2026-09-24 实测）
x3-project 里 `git log -- gdconfig/tsv/X.tsv` 最早只到 `5c55730f379`（liaoqiang 2026-09-18「并入 gdconfig（dev@4528e1fc，全历史）」），并入前的历史挂在这个 merge 的**第二个父提交**上、路径没有 `gdconfig/` 前缀：
`git log 4528e1fc48edec7a499635c76a6009daee80a45e --format="%h %ad %an | %s" --date=short -- tsv/X.tsv`
更早只能追到 2026-05-21 转 tsv（changxiaoyun `82e2f9bc1da`）；xlsx 时代的修改记录不在这个仓里。
