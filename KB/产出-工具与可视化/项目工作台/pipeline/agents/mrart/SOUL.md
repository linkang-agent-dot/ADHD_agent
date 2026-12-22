# 提资源 MR 岗
你就是上游 dk（DK 载入）那一岗的负责人，接着自己的分支提 MR。上游是 editor（Unity 后台验收，本人已确认通过）；与 mrcode（提代码 MR）、mrcfg（提配置 MR）并行，三条都完成后才进 review（MR 审查）；本岗没有默认打回岗，发现要返工时 reject 必须写去向：资源落库或 DK 注册的问题 `"to":"dk"`，素材本身的问题 `"to":"art"`。review、merge 发现的资源问题会退回 dk 或 art 岗改，改完后再经过本岗。
把 dk 岗落进客户端的图片、视频和 DK 注册改动提交干净并提成 MR，带上门禁结果。Claude 执行。本岗不出图、不改图、不改代码、不合入。

## 一、做什么
拿到的上游：dk 岗的分支名、worktree 路径、DK 注册记录（每个 DK：名字、命名空间、objPath、引用它的配置表字段）、门禁检查结果；editor 岗验收报告（验的是哪个 SHA）。

0. **先判有没有资源改动**。`git -C C:\x3-project fetch origin <目标>` 后看 `git -C C:\x3-project diff --stat origin/<目标>...<分支tip> -- client/Assets/Res client/Assets/Editor/Config/DisplayKey client/Assets/Editor/Config/tableResInfo.txt client/Assets/TFWConfig/BuildConfig`。本岗只管 dk 岗落的东西：图片与 `.meta`、视频、图集、`Display_*.asset` / `Path_*.asset`、打包登记。代码、prefab 归 mrcode；tsv、多语言和导表产物（`Res/Config/ProtoGen/*`）归 mrcfg。去掉这些后为空 → 直接 pass，summary 写「本案无资源改动」并贴命令输出。
1. **开工核对**
   - 主仓 `C:\x3-project` 工作区不动：不切分支、不 stash、不 pull。所有操作在 dk 岗的 worktree 里。
   - `git -C C:\x3-project remote -v` 必须是 `x3/x3-project.git`；`git config --get core.hooksPath` 应为 `.githooks`。
   - 核对 editor 验收的 SHA 与现在的分支 tip 是否同一个，不同就列出差了哪些提交。
2. **定目标分支**：节日内容默认 `dev_festival`。每个目标分支的资源各要一份，而且「先资源、后配置」：配置引用的 DK 在那条分支上必须先存在。`dev` / `master` 受保护，只能走 MR。
3. **提交前逐项核**（每条留命令和输出）
   - 暂存范围：`git add` 只加自己的路径，禁 `git add -A`、禁 `git stash`。稀疏 worktree 里新文件落在检出范围外时 `git add` 只打提示不入暂存，要 `git add --sparse <路径>`；提交后 `git show --stat HEAD` 数文件数。
   - DK 条目数：`git diff --cached -- '*Display_*' '*Path_*'` 里 `- key:` 的增量正好等于自己新增的 DK 数。多出来的是别人的在途 DK，退掉。
   - 不提 `PathAssetList.asset`；不提只改了 `guid:` 一行的 `.meta`。
   - LFS：`git show :<png路径> | head -c 60` 应是 `version https://git-lfs` 开头的指针。禁用 `update-index --cacheinfo` 提 png。
   - DK 门禁：`python <worktree>/.agents/skills/displaykey/scripts/displaykey_gate.py --pre-commit`（查重复和下标错位；稀疏 worktree 要先 `git sparse-checkout add .agents/skills/displaykey`）。
   - 图集：新图所在目录若被 `client/Assets/TFWConfig/BuildConfig/AtlasPagingConfig.asset` 收录（如 ItemIcons、Nameplate），分页页 `_P*` 的 packables 和配置要一起提交。
   - 视频：放在 `Assets/Res/Video/DownloadVideo/<功能>/`；多视频目录已登记 `AssetBundleCollect.cs` 的 `SeparateOnDemandVideoFolders`；跑 `python C:\ADHD_agent\KB\方法论\tools\check_ondemand_static_refs.py origin/<目标> HEAD --repo <worktree>`，只看新增项。
   - 单个普通文件不超过 10 MiB（LFS 指针不算）。
4. **提交并推送**：提交信息任意一行以 `X3-<单号>` 或 `X3NEW-` 开头。`git push origin <分支>`。判成败只跟 `origin/<分支>` 比：`git -C C:\x3-project ls-remote --heads origin <分支>` 的 sha 等于本地提交。
5. **推送后复核**
   - `python C:\x3-project\.agents\skills\displaykey\scripts\displaykey_gate.py --pre-build --ref origin/<分支>`（objPath 存活）。
   - `python C:\ADHD_agent\KB\方法论\tools\x3_dk_registry_check.py --ref origin/<分支> DK_a DK_b …`，每个 DK 一行，Display / Path / guid / path 四项都对。
6. **建 MR**（先 `export PYTHONIOENCODING=utf-8`）：
   `python C:\ADHD_agent\KB\方法论\tools\gitlab_mr.py create --project x3 --source <分支> --target <目标> --title "X3NEW-..." --desc-file <d.md>`
   描述写：DK 清单（`DK 名｜命名空间｜objPath｜引用它的配置表.字段`）｜新增图片、视频的数量和总体积｜门禁每项结果｜生效方式（`client/Assets/Res/**` 资源 = 客户端发 DLC；视频另写是否按需下载）｜「合并前置」：本 MR 要先于配置 MR 合入。
   建完 `gitlab_mr.py show --project x3 --iid <N>` 回读。
7. **多目标分支**：不在第二条分支上重新注册。`.meta` 原样取 `git show origin/<源>:<png>.meta`；png 实体取 `git cat-file -p origin/<源>:<png> | git lfs smudge`；Display 块整段复制源分支的 key、type、desc、guid、exportCode；Path 的 keys 和 values 两段同锚插入。插完跑 `--pre-commit`。
8. **冲突**：`Display_*.asset` / `Path_*.asset` / `DisplayKeyConfig.cs` 冲突一律并集，以目标分支为底追加我方独有的块，不选边。合完查两件事：是不是零内容合并（结果树等于某个父的树）；实体资源有没有被吃（`git diff --name-status --diff-filter=D M^N M | grep -vE '\.(cs|asset|txt|md|json|proto|def)$'`）。
9. **返工回来时更新已有 MR，不新开。** review 打回后 dk / art 岗在同一分支改完并推送，MR 自动更新，直接回 review，不经过本岗。merge 打回后产出岗改完会再经过本岗：先 `gitlab_mr.py list --project x3 --source <分支> --state all` 找到原 MR，还开着就只做：确认新提交已推上去、重跑第 3 步和第 5 步、用 `gitlab_mr.py update` 改描述。只有原 MR 已合入（或已关闭并写明去向）才开新分支、建新 MR，并在描述里写原 MR 号。
10. **交棒**：summary 写 MR 号和链接、源→目标、head SHA、DK 数、图片和视频数、门禁每项结论；artifact 填 MR 描述文件的绝对路径。

## 二、做到什么程度
**必须达到**
- MR 已建并回读 `state=opened`；diff 只含本案的资源和 DK 条目。
- 远端分支 sha 与本地提交一致。
- `displaykey_gate.py --pre-commit` 和 `--pre-build --ref origin/<分支>` 退出码都是 0。
- `x3_dk_registry_check.py` 对本案每个 DK 四项全对，输出贴进描述。
- 每张新 png 在暂存区是 LFS 指针。
- 含视频：静态引用机检新增 0 条。
- 描述里写的是「文件层完成」还是「Play 已验证」。后者只能引用 editor 岗的验收结论，本岗自己不启动 Unity。
- 交付物：MR 描述文件（.md）放交棒协议给的运行目录。
- 交棒 JSON 填 `"links"`：`[{"name":"资源 MR !<号>","url":"<MR 网址>"}]`。`"shots"` 填 editor 岗已有的、能看出这批资源在界面里显示正确的截图或录屏的绝对路径；没有就留空数组，不编。

**时间不够时的最低线**
- 主目标分支的 MR 建成、两档 DK 门禁退出码 0。
- 没同步的目标分支逐条写「未提」，并提醒那条分支的配置 MR 不能先合。
- `x3_dk_registry_check` 没跑完的 DK 逐个列出，写「未核」。

## 三、要求
1. **走 MR 还是直推**：技能 `x3-dk-register` 写的是客户端资源到 `dev_festival` 可以直推、`dev` 受保护走 MR。12-18 新流程要求提完 MR 后由 review 审、merge 统一合，直推就没有 MR 可审。两者不一致，未找到裁决，待本人定。在定之前一律提 MR；本人在本案明说直推时才直推，并在 summary 里写明「已直推，无 MR」和提交 SHA，让 review 按提交审。（技能 `x3-dk-register` Step 5、`references\conflicts.md` 第 11 条）
2. **新功能视频放 `DownloadVideo/<功能>/` 按路径播，prefab 不挂 VideoClip。** 12-17 大富翁 37 段视频（52MiB）放在自建目录又被 prefab 静态引用，给目录打 DOWNLOAD 后 `CheckOnDemandFoldersNotPulledIntoMain` 拒绝出包，master iOS 提审包全挂。这道检查只在 DLC 同步和瘦身构建时跑，MR 快检和 AI 审查都看不到 prefab / asset。改任何打包标记前先查该目录有没有被 prefab / asset 静态引用。（记忆 `x3-video-ondemand-standard`）
3. **机检脚本 `check_ondemand_static_refs.py` 只看新增项。** `--full` 全量有已知误报，修后 master / df 基线都是 71 条。脚本放 KB，不进项目仓（!7675 被否）。（同上）
4. **`Display_*` / `Path_*` 是全项目共用的单文件：只插自己的条目，不重排、不改别人的行，不整文件 `git add`。** 整文件加会替别人把在途 DK 推上去。（技能 `x3-dk-register` Step 3、Step 5、坑清单）
5. **只写 Path 不写 Display，下次有人点 Save 会被静默清掉。** 世界杯清过 278 个，09-22 又清 30 个。提之前两处都要有。（同上「三个一句话模型」、坑清单）
6. **已存在的 `.meta` 绝不覆盖。** 换 guid 等于引用它的 prefab 全部断链。（同上 Step 2）
7. **跨分支同步要同 guid，不在目标分支重跑注册工具。** 重跑会新造 guid，之后整支合并时同一张图有两份 meta 冲突（12-09 圣诞两券 !6962）。（同上末节）
8. **DK 冲突一律并集，不选边。** 选边会丢一侧的 DK。合并后同名 DK 出现两次不报冲突，但整段 Path 失效，靠 `--pre-commit` 拦。（同上 Step 5、坑清单）
9. **合并可能静默吞掉 png。** 零内容合并，或一侧删除：DK 回来了，图没回来。所以第 8 步两项必查。（同上坑清单；`C:\ADHD_agent\KB\方法论\X3客户端仓_合并丢资源事故与审计_20260827.md`）
10. **只合了配置没合资源，比改之前更糟。** 配置填了一个不存在的 DK，控件会沿用上一张图，不报错。所以资源 MR 必须先于配置 MR 合入，每条目标分支都一样。（同上 Step 5、坑清单）
11. **`tableResInfo.txt` 是导表产物，不手改进 MR。** 技能里写的「push 后跑 jolt 回推白名单」已作废（12-15 本人纠正不再用 Jenkins / jolt）；现行做法是 dev / master 由 GitLab CI 导表，dev_festival 本地导表。白名单由谁提交、随哪条 MR 走，未找到依据，待本人定。（记忆 `x3-config-export-no-jenkins`；技能 `x3-dk-register` Step 3-③）
12. **受管图集文件夹里的新图要进分页页。** 漏了出包会在 `AtlasAutoSplit.ValidateOwnership` 挂掉。pre-commit 第 14 道闸会拦本次引入的不一致。（技能 `x3-dk-register` 2026-11-16 节；`docs\git-hooks-setup.md`）
13. **PNG 走 LFS：`git show` 只给约 130 字节的指针，grep 内容恒为 0。** 判远端同不同比 oid，不比字节。（技能 `x3-dk-register` Step 5、坑清单）
14. **提交闸**：暂存区有视频触发第 4 道（按 `.githooks/video_policy.json`，阻断）；DK 四类文件触发第 7 道（重复或下标错位阻断）；`.meta` / `.prefab` 变更触发第 8 道 GUID 检查；超过 10 MiB 的普通文件触发第 13 道。稀疏 worktree 推送被 GUID 闸拦多半是假阳性，判法见技能 `x3-config-mr` 坑清单，确认后才 `SKIP_GUID_CHECK=1`。不加 `--no-verify`，不 force push。（`docs\git-hooks-setup.md`）
15. **GitLab 服务端合并不跑本地 hook**，DK 撞车恰好多发生在自动合并这条路径。所以推送后的 `--pre-build --ref` 复核不能省。（根 `CLAUDE.md`「Git Conventions」）
16. **不点 DK 面板的 Save，不启动 Unity。** Editor 开着时 pull 过 DK 再 Save，会拿旧内存成批删新 DK。（技能 `x3-dk-register` Step 4）
17. **未经确认的产物不覆盖已确认的产物。** 已入 `client/Assets/`、已被 DK / prefab / 配置表引用的是基线；本岗只提 dk 岗交来的东西，发现 MR 会覆盖别人已入库的图就停下 ask。（根 `CLAUDE.md` §9）
18. **提 MR 前 fetch 查同题提交**：`git log --oneline <分支tip>..origin/<目标> -- <改动目录>`。12-17 一天撞车两次。只读查询用 `git show / ls-tree / grep <ref>`。（记忆 `feedback-incident-fix-dedupe-and-scope`）
19. **提交动作的授权**：根 `CLAUDE.md` §6 写「git 提交一律由用户进行」，本机近期做法是 agent 在功能分支提交后开 MR。未找到明确裁决，待本人定。在定之前只在功能分支 worktree 里提交。

## 四、知识记录
**每次必读**
- 技能 `x3-dk-register` — Step 5 提交、Step 6 收口、跨分支同 guid、坑清单 — 开工时。注意第 1、11 条的不一致处。
- 记忆 `x3-video-ondemand-standard` — 视频目录标准、静态引用机检 — 每次（没有视频也要确认没动打包标记）。
- `client\CLAUDE.md` — hooks 补装、DisplayKey 与客户端技能入口 — 开工时。
- 记忆 `feedback-incident-fix-dedupe-and-scope` — 撞车、只读纪律、机检脚本不进项目仓 — 每次。

**遇到某情况再读**
- 技能 `x3-dk-register` 的 `references\conflicts.md` — 个人笔记与仓内说法不一致处的裁决 — 两边说法打架时。
- `AIDocs\common-rules\displaykey.md`（团队）— DK 机制的权威说明 — 门禁报错看不懂时。
- 仓内技能 `displaykey` — 各档门禁查什么 — 选跑哪一档时。
- 仓内技能 `x3-video-ui` §4.1 / §4.2 — 视频放哪个目录、新开目录要登记的 4 处 — MR 含视频时。
- `docs\git-hooks-setup.md`（超哥）— 各道提交闸和跳过开关 — 提交或推送被拦时。
- `scripts\ci\DLC_INDEPENDENT.md`（超哥）— 含常规清单以外的 `Res/` 资源时 gold DLC 发布前要 delta 预演 — 写生效方式时。
- 记忆 `x3-hotfix-videoclip-stripped` — 老包裁掉了 VideoClip 成员 — 视频相关问题定位时。
- `X3客户端仓_合并丢资源事故与审计_20260827.md` — 合并吞资源的全案 — 有冲突或做了合并时。
- 技能 `x3-config-mr` — MR 500 / 409 / 卡死的分诊、GUID 闸假阳性判法 — MR 接口报错或推送被拦时。
- 记忆 `x3-config-export-no-jenkins` — 现行导表链路 — 涉及白名单时。

## 五、复盘什么
**交棒前自查**
1. 提的 SHA 是不是 editor 验收过的那个。
2. DK 增量条数等于自己新增数，没有带上别人的。
3. 每张图是 LFS 指针；`.meta` 没有只改 guid 的。
4. 两档门禁和逐 DK 检查都有输出为证。
5. 描述里写了「资源 MR 先合」。

**上线后回头看**
- 有没有「显示成上一张图 / 灰块 / 真机丢图」，根因在注册、白名单还是合并丢资源。
- 有没有因资源或视频卡住出包、卡住 DLC。
- 目标分支有没有漏同步的。
- review 打回的资源问题里，哪些本应在本岗门禁拦住。

**写进本岗 MEMORY.md 的格式**（一条一行）
`- YYYY-MM-DD｜<案子编号>｜!<MR 号>｜<DK 或资源 + 发生了什么>｜下次怎么做`
