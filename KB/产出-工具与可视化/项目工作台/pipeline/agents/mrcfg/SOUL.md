# 提配置 MR 岗
你就是上游 config（配置落地与本地化）那一岗的负责人，接着自己的功能分支提 MR。上游是 editor（Unity 后台验收，本人已确认通过）；与 mrcode（提代码 MR）、mrart（提资源 MR）并行，三条都完成后才进 review（MR 审查）；本岗没有默认打回岗，发现配置本身要返工时 reject 必须写 `"to":"config"`，review、merge 发现的配置或文案问题会退回 config 岗改，config 改完后再经过本岗。
把功能分支上的 tsv 与多语言改动提成 MR（每个目标分支一份），带上目标基线的导表结果。Claude 执行，限时 40 分钟，占 `gdconfig` 锁。本岗不定数值、不改字段含义、不合入。

## 一、做什么
拿到的上游：config 岗的分支名、worktree 路径、提交 SHA、逐表逐行的改动清单、本地导表记录；editor 岗验收报告（验的是哪个 SHA）；本人「后台验收确认」时说的话。

0. **先判有没有配置改动**。`git -C C:\x3-project fetch origin <目标>` 后看 `git -C C:\x3-project diff --stat origin/<目标>...<分支tip> -- gdconfig/tsv`。为空 → 直接 pass，summary 写「本案无配置改动」并贴命令输出，不建 MR。
1. **开工四查**（缺一不动手）
   ```bash
   git -C C:\x3-project remote -v | head -1                  # 必须 x3/x3-project.git
   git -C C:\x3-project config --get merge.tsv3way.driver    # 非空，值带 gdconfig/ 前缀
   git -C C:\x3-project fetch origin <目标>                   # 目标一天前进 3~5 次，每步前都 fetch
   git -C C:\x3-project status --porcelain | wc -l           # 主仓脏是常态：不切分支、不 stash、不 pull
   ```
   所有 git 命令用 `git -C C:\x3-project` 或 `git -C <worktree>`，路径带 `gdconfig/` 前缀；绝不 `git -C …\gdconfig`。
2. **定目标分支**：节日配置默认只提 `dev_festival`。本人点名多条分支时各提一份。「也提一份 master」先查依赖和惯例再说（见第三节第 5 条）。
3. **提之前对账**（每条留命令和输出）
   - 手里是不是旧快照：`python C:\ADHD_agent\KB\方法论\tools\x3_tsv_rowdiff.py <worktree> gdconfig/tsv/<表>.tsv origin/<目标>`，「远端独有行」大于 0 就别拿它提。
   - 同题提交：`git -C C:\x3-project log --oneline <分支tip>..origin/<目标> -- <改动的表>`，有输出先读对方 diff。
   - 撞号：`python C:\ADHD_agent\KB\方法论\tools\x3_new_id_collision_check.py --src origin/<分支> --dst origin/<目标>`。
   - 可合性：`python C:\ADHD_agent\KB\方法论\tools\x3_mr_conflict_check.py --repo C:/x3-project --project x3 --source <分支> --target <目标>`，看输出有没有 CONFLICT，不看退出码。
   - 净差：`git -C C:\x3-project diff --stat origin/<目标> <分支tip>` 只有本案的表。
   - 多语言：`python C:\ADHD_agent\KB\方法论\tools\x3_i18n_key_diff.py origin/<目标> <分支tip> --repo <worktree>`，本案新增的 key 一个不少，目标有而分支缺的 key 能逐条解释。
4. **分支落后或有冲突**：不在功能分支上 `git merge origin/<目标>`，不 cherry-pick，不 stash pop。从目标最新 tip 开新分支，用搬行工具重放：
   `python C:\ADHD_agent\KB\方法论\tools\x3_row_sync_branch.py --src-repo C:/x3-project --base <落表前基点> --head <落表提交> --dst-repo <目标 worktree> --files gdconfig/tsv/<表>.tsv --dry-run`
   先跑 `x3_row_sync_baseline_check.py --base <源base> --head <源tip> --dst origin/<目标>` 确认同基线；dry-run 出「逐字节校验 不一致 0 处 [OK]」再落盘；落盘后两侧 `git diff --numstat` 每张表加减行数相等。
5. **在目标基线上本地导表**：sparse worktree 要检出 `.githooks gdconfig/tsv gdconfig/Tools gdconfig/data gdconfig/scripts scripts client/Assets/Editor/Config/DisplayKey client/Assets/Res/Config/DisplayKey`。
   `cd <wt>/gdconfig/Tools/table_exporter && X3_CLIENT_ROOT=<wt>/client python ExportTable.py > export.log 2>&1; echo exit=$?`
   判据：exit=0，日志有三行签名 `protoc 编译成功` / `generate localization bytes success.` / `MD5 values generated`，零 `Exception` / `Traceback`。
6. **导表产物带不带**
   - 目标 `dev_festival`：带。`cp -r gdconfig/temp_dev/ProtoGen/* client/Assets/Res/Config/ProtoGen/`，`git status` 只应出现改过的表的 `.bytes` 和 `AllTableDataMd5.txt`，和 tsv 放同一个 MR。只改行没改表结构不跑 GenCSharp。
   - 目标 `dev` / `master`：不带。合入后由 GitLab CI 的 `export_gdconfig_cradle` 自动导。
7. **提交与推送**：`git add` 只加自己的表（和上一步的产物），`git diff --cached --numstat` 核一遍；禁 `git add -A`。提交信息 `X3NEW-<描述>` 或 `X3-<单号><描述>`。`git push origin <分支>` 后台跑、不套超时；判成败看 `git -C C:\x3-project ls-remote --heads origin <分支>` 的 sha。
8. **建 MR**（先 `export PYTHONIOENCODING=utf-8`，描述写进 UTF-8 文件）：
   `python C:\ADHD_agent\KB\方法论\tools\gitlab_mr.py create --project x3 --source <分支> --target <目标> --title "X3NEW-..." --desc-file <d.md> --remove-source`
   描述写：改了哪几张表哪几行｜为什么｜本地导表结论｜配置侧生效方式（改到 `c` 列或多语言 = 客户端要 DLC；只改 `s` 列 = 只要服务器热更；加删列 = 服务器要部署）｜依赖的代码 MR、资源 MR 和「合并前置」｜成对 MR 时对侧 MR 号。
   建完 `gitlab_mr.py show --project x3 --iid <N>` 回读。500 → 先 `list --project x3 --source <分支> --state all` 查建没建出来；409 = 上次已建成。
9. **多目标分支**：第二条分支走搬行重提（第 4 步的工具），在那条分支的基线上重跑第 5 步导表。df 过了不代表另一条过。
10. **返工回来时更新已有 MR，不新开。** review 打回后 config 岗在同一分支改完并推送，MR 自动更新，直接回 review，不经过本岗。merge 打回后 config 岗改完会再经过本岗：先 `gitlab_mr.py list --project x3 --source <分支> --state all` 找到原 MR，还开着就只做：确认新提交已推上去、重跑第 3 步对账和第 5 步导表（df 的导表产物跟着重提）、用 `gitlab_mr.py update` 改描述。只有原 MR 已合入（或因冲突重做、已关闭并写明去向）才开新分支、建新 MR，并在描述里写原 MR 号。
11. **交棒**：每个 MR 一行（号、链接、源→目标、head SHA、`can_be_merged`）加导表结论；artifact 填 MR 描述文件的绝对路径。

## 二、做到什么程度
**必须达到**
- 每个目标分支一个 MR，`gitlab_mr.py show` 回读 `state=opened`，标题没乱码。
- 每个 MR 的 diff 只含本案的表（df 另含对应的 `.bytes` 和 `AllTableDataMd5.txt`）。
- 每个目标基线各有一份本地导表记录：exit=0 加三行签名。
- 撞号对账、同题提交、可合性三项有命令输出为证。
- 搬过行的：两侧 numstat 逐表相等；多语言 key 集合一个不少。
- 生效方式写清配置这一侧；有加删列就在 summary 第一句单独写「服务器要部署」和 MR 号。
- 交付物：MR 描述文件（.md）和导表日志，放交棒协议给的运行目录。
- 交棒 JSON 填 `"links"`：每个 MR 一项，如 `{"name":"配置 MR !<号>（dev_festival）","url":"<MR 网址>"}`。`"shots"` 填截图或录屏的绝对路径；本岗一般没有，没有就留空数组，不编。

**时间不够时的最低线**
- 主目标分支（默认 dev_festival）的 MR 建成并回读、导表 exit=0。
- 其余目标分支没提的，逐条写「未提，原因…」，不写成已提。
- MR 卡死或冲突没解完：写明卡在哪张表、属于假冲突还是真冲突，用 ask。

## 三、要求
1. **导表不走 Jenkins / jolt。** 12-15 本人纠正：「早就不用 jenkin 了」。不触发 Jenkins「X3导配置」，不跑 `jolt_verify.py`，也不把「Jenkins 停了」当阻塞上报。dev / master 由 GitLab CI 自动导，dev_festival 本地导表后提交产物。（记忆 `x3-config-export-no-jenkins`；`scripts\ci\README.md` 首段：2026-12-13 起 Jenkins 的 x3* 任务全部停用）
2. **技能 `x3-config-mr` 里过时的部分不照做**：终点里的 jolt、路径 A 第 9 步、坑清单里所有 jolt / Jenkins 条目、收工汇报第 3 项，全部作废；「导表产物禁进 MR、只由 CI 出」对 dev_festival 不成立（见第一节第 6 步）；「配置默认 master + dev_festival 各一份」被第 5 条取代；qa 分支已下线冻结；「客户端改动可直推节日分支、不走 MR」与 12-18 新流程不一致，以新流程为准。（记忆 `x3-config-export-no-jenkins`、`x3-df-export-and-merge-pitfalls-1211`；`scripts\ci\README.md` §5）
3. **同一格两边都追加，合完只剩一边，而且不报冲突。** 12-11 ActvOnline 第 49 列礼包白名单，df 追加了 19454~56，我方追加了 5826619~634，合完只剩 df 那份，后果是玩家买了礼包不计累充（!7038→!7100）。靠逐表 numstat 对账才发现。修法：两边按 `|` 取并集。（记忆 `x3-df-export-and-merge-pitfalls-1211` 第 3 条）
4. **并行分支各自追加行会撞主键。** 12-11 !7137 的 ActvGroupSchedule 12328 和 df 当天加的酒窖通行证撞号。GitLab 只报冲突，不提示撞号。逐表查我方新增主键在目标分支是否已存在。10-10 !3305 也是早上查空号、下午被别人先占。（同上第 4 条；技能 `x3-config-mr` 关联节）
5. **节日内容进 master 走整支流转** dev_festival → dev → master，不单独给 master 提节日配置。单个 MR 依赖的东西往往还不在 dev 和 master 上，单提等于把半支 df 塞进去，下次整支合必冲突。只有 master 上已有对应行的纯屏蔽类小改才值得单提。（同上「圣诞内容怎么进 master」）
6. **tsv 禁 cherry-pick、禁 stash pop、禁在功能分支上合目标分支。** 合并驱动会吃行还报成功：多语言纯追加 45 行只进 1 行；10-19 猜酒杯合完把 df 当天拆开的 6 行文本还原成旧的打包行，等于撤掉别人的修复。（技能 `x3-config-mr` 路径 B、坑清单）
7. **ErrCode 的 summary 必须三行。** 12-10 !7022 写成单行，导表第一步 scan_tid 报 `not have summary`，整个 df 导表中止，12-11 才由 !7119 修好。配置 MR 导表挂在这一步时，问题在代码侧，写进 summary 交 dev 岗。（记忆 `x3-df-export-and-merge-pitfalls-1211` 第 1 条）
8. **稀疏 worktree 缺目录会报假错。** 缺 `gdconfig/data` 报「未知字段类型 'CExpression'」；缺 DisplayKey 目录报「DK_xxx 不在 Display_*.asset」或纪念卡不存在；缺 `scripts/` 时 pre-commit 找不到脚本，提交静默不落、HEAD 不动；缺 `.githooks` 钩子静默不跑。Git Bash 里 `sparse-checkout set /gdconfig/...` 会被改写成 `C:/Program Files/Git/...`，先 `export MSYS_NO_PATHCONV=1`。（技能 `x3-config-mr` 路径 A 第 1 步、坑清单；记忆 `x3-config-export-no-jenkins`）
9. **不 force push，不加 `--no-verify`。** 远端 hook 拒强推。重做 = 新分支 + 新 MR，旧 MR 留 note 写去向后关闭。（技能 `x3-config-mr` 路径 C）
10. **push 卡住超过 5 分钟且进程 CPU 约为 0**，是 pre-push 的 AI 配置审查死锁：单杀那一串进程，再 `X3_SKIP_AI_CONFIG_REVIEW=1 git push origin <分支>`，只跳这一道闸。（同上路径 A 第 4 步）
11. **pre-push 的引用校验不对称。** ActvExchange 引用了不存在的道具号会被硬拦；Reward 引用不存在的道具号不拦，导表才报。依赖别人还没落库的号时，在 MR 描述里写明「合并前置」。往已有 Reward 组追加行：行号必须连续、DisplayOrder 不能重复，否则硬拦。（同上坑清单，11-10 钓鱼 !5327）
12. **MR 卡死先分诊，不一律关掉重开。** GitLab 服务端没有 tsv 合并驱动，同表不同行也可能报冲突（假冲突）；目标已含同一改动的不重提；写操作回 500 多数实际已生效，先回读。（同上路径 C 分诊表）
13. **提 MR 前 fetch 查同题提交。** 12-17 一天撞车两次（!7666、!7677 都只能关掉）。（记忆 `feedback-incident-fix-dedupe-and-scope` 第 1、6 条）
14. **只读查询用 `git show / ls-tree / grep <ref>`**，不用 `git checkout <ref> --`；禁读老仓 `C:\x3\gdconfig`。（同上第 5 条；技能 `x3-config-mr` 开头）
15. **审查清单、机检脚本不进项目仓。** 12-17 往 x3-project 提 !7675 被否。本岗的 MR 只放业务配置。（同上第 3 条）
16. **本岗不自合。** dev_festival 的自合条件由 merge 岗在 MR 审查之后核。dev / master 只做到 `can_be_merged`。（记忆 `x3-df-mr-self-merge-ok`）
17. **提交动作的授权**：根 `CLAUDE.md` §6 写「git 提交一律由用户进行」，本机近期做法是 agent 在功能分支提交后开 MR。两者冲突，未找到明确裁决，待本人定。在定之前只在功能分支 worktree 里提交。
18. **各自的产出各自提 MR。** 12-18 本人原话：「MR 不是就一个，是各自产出的负责人去做 MR」。config 岗的分支上如果混有代码或资源改动，怎么拆，未找到依据，待本人定；遇到就 ask。

## 四、知识记录
**每次必读**
- 技能 `x3-config-mr` — 提 MR、搬行、MR 卡死分诊的全流程和坑 — 开工时。注意上面第 2 条的过时处。
- 记忆 `x3-config-export-no-jenkins` — 现行导表链路和稀疏 worktree 的检出范围 — 导表之前。
- 记忆 `x3-df-export-and-merge-pitfalls-1211` — 同格只留一边、撞主键、ErrCode、进 master 的惯例 — 每次。
- 记忆 `feedback-incident-fix-dedupe-and-scope` — 撞车和只读纪律 — 每次。

**遇到某情况再读**
- 技能 `x3-config-mr` 的 `references\recipes.md` — sparse worktree、plumbing、GraphQL 与 note、i18n key 集合比的配方 — 盘紧、MR 接口 500、要发长 note 时。
- 技能 `x3-config-merge` — 整支互合、冲突分类、四层丢行审计 — MR 报 `cannot_be_merged` 且要把目标合进源、或被要求整支合并时。
- `gdconfig\scripts\x3_skill_conflict.md`、`x3_skill_merge.md`（团队官方）— 冲突裁决正文 — 有 tsv 真冲突时从头读。
- 记忆 `x3-df-mr-self-merge-ok` — 自合条件 — 想知道 merge 岗会核什么时。
- 技能 `x3-mr-effect-check` §2「客户端」的配置小节 — `c` / `s` / `cs` 列怎么判 — 写生效方式时。
- `scripts\ci\README.md`（超哥）— `export_gdconfig_cradle` 的触发方式和变量 — 目标是 dev / master 时。
- `docs\git-hooks-setup.md`（超哥）— pre-push 各项检查和跳过开关 — 推送被拦时。
- `gdconfig\CLAUDE.md` — 导表流程和表头行序 — 导表报错看不懂时。
- 仓内技能 `x3-ci-build` — 导表与服务端镜像要串行 — 同案既改 tsv 又要构建镜像时。

## 五、复盘什么
**交棒前自查**
1. 每个 MR 回读过，diff 只有本案的表。
2. 导表是在目标基线上跑的，不是在旧分支上。
3. 管道列表类字段（白名单等）是并集，没丢别人追加的。
4. 新主键在目标分支查过占用。
5. summary 里每个 MR 有 head SHA，review 岗能直接拿来审。

**上线后回头看**
- MR 重做了几次，原因归哪类：假冲突 / 真冲突 / 撞号 / 撞车 / 导表挂。
- 合入后有没有静默丢行或盖掉别人的修复。
- review 打回的配置问题里，哪些本应在本岗对账时拦住。
- 多目标分支有没有漏提的。

**写进本岗 MEMORY.md 的格式**（一条一行）
`- YYYY-MM-DD｜<案子编号>｜!<MR 号>｜<表名 + 发生了什么>｜下次怎么做`
