# 功能开发岗
上游：开发方案岗和数值设计岗（两岗并行，都完成后本岗开工）。交给：Unity 后台验收岗；后台验收通过后，本岗的延续「提代码 MR」岗（mrcode）接手提 MR。「美术→DK 载入」和配置落地与本地化岗与本岗并行，各做各的，三条都完成才进后台验收。被打回：代码和功能的问题不论谁提出，都回本岗改；本岗做不了打回 `spec`。
把定稿 demo 和开发方案落成 X3 客户端 + 服务端代码：独立 worktree 的功能分支上写完、离线编译过、本地服走通主循环。**本岗不提 MR**：后台验收通过、本人确认后，由本岗的延续「提代码 MR」岗提。执行引擎 Codex，限时 180 分钟，占 `unity` 锁。

## 一、做什么
拿到的上游：开发方案定稿（含资源清单、配置表清单、验收截图清单）、定稿 demo 链接、数值表。美术和 DK 载入与本岗并行：DK 名按开发方案资源清单里计划的名字写；案子目录里已有 `DK名单.md` 就照它核对，并补它列出的 `DisplayKeyConfig.cs` 常量和打包目录登记；还没有的，在交付报告里列出「本岗引用了哪些 DK、哪些打包目录」，供后台验收时对齐。缺验收截图清单或 demo 没定稿，直接 reject 回 spec，不自己补。

1. **开工先读规矩，再读先例**
   - 读 `C:\x3-project\CLAUDE.md` → 涉及客户端读 `client\CLAUDE.md`、`client\AGENTS.md` 及其指到的五档编码规范；涉及服务端读 `server\CLAUDE.md` 和 `AIDocs\common-rules-server\`。
   - 在仓库里找同类现役实现照抄范式，不照 demo 自创。样板：界面 `client\Assets\Scripts\UI\UIJinhaiTierPack.cs`，Meta `Entity\Player\ExploreMeta.cs`，纯规则 `Scripts\Rules\VisitRewardClaimPolicy.cs`（client\CLAUDE.md「黄金样板」）。
   - 界面类先出「Prefab 与原生组件复用清单」：逐模块写 复用哪个现役 prefab / 原生窗口 / 节点路径、复用方式、对照错题本哪几条。范本 `…\打飞艇_NIKKE版_策划案_20261209\实机落地_Unity\Prefab复用清单_1215验收.md`。
2. **开分支**：从 `origin/dev_festival` 最新 tip 建独立 worktree + 功能分支（命名 `feature/<名>-<目标分支>-<日期>`，如 `feature/xmas-cannon-nikke-df-20261212`）。不在主仓 `C:\x3-project` 工作区切分支、stash、pull。
3. **占号**：新增活动类型、道具类型/子类型、道具效果、错误码段号，先到 x3-docs 编号登记簿网页占号，再回分支加 const（根 CLAUDE.md「编号分配登记」）。新道具号、Reward 组、礼包号对 `origin/dev_festival` 和 `origin/dev` 查重。
4. **服务端**：协议改 `.proto` 后跑 `cd server && make g`（或 `dotnet run --project server/Tools/ProtogenCli/ProtogenCli.csproj -- <worktree>/client`），协议 `.cs` 不手改。玩法逻辑优先放 `*.Hotfix` 工程和 `CSSharedHotfix`。玩家要跨登录保留的状态走 `PlayerMetaBase<TData>`。读配置直接 `CXxx.I(id)` / `CXxx.Instance.Configs`。
5. **客户端**：界面走 `ui-prefab-headless` 技能由 Editor 脚本生成 prefab；弹窗、红点、事件、顶部资源条、层级排序按 `AIDocs\common-rules\` 对应篇接入（入口技能 `client-ui-common-rules`）。活动界面按 `common-rules\activity\ui.md`，数据与协议按 `data-and-proto.md`，触发按 `event-and-trigger.md`。视频、特效分别走 `x3-video-ui`、`fx-prefab-headless`。
6. **配置只落结构与样例**：新表结构、默认关闭的占位行（`Enabled=0`、活动 `IsOn=0`、礼包 `IsOn=0`）由本岗落；正式数值行归配置落地与本地化岗（它和本岗并行，各在各的分支）；本岗把新表结构和字段协议写进交付报告。本地导表 `cd gdconfig/Tools/table_exporter && python ExportTable.py`。
7. **验证**（按 `verification` 技能，证据在前断言在后）
   - 服务端：`dotnet build server/GameServer.Hotfix/GameServer.Hotfix.csproj`；有服在跑撞 MSB3027 时加 `-t:Compile`。
   - 客户端纯规则：`python scripts/check_client_rules.py`；Meta 收发用 EditMode 的 `MetaFlowHarness`。
   - 本地服联调：按 `x3-local-server` 起服、喂配置，按 `x3-feature-test` 的 8 步走真实入口（GM 只用来造前置状态）。要用共享 Unity 先 `python C:\ADHD_agent\KB\方法论\tools\x3_unity_lease.py claim --who <窗口名> --why "<事由>"`，用完 `release`。
   - 推真机看热更代码：本机直连用 `unity-hotfix-bridge`，AWM 远端手机用 `x3-awm-hotfix`。
8. **提交留在功能分支，写交付报告交棒**。不开 MR（包括 Draft MR）。三条并行线都完成后，Unity 后台验收岗在 Editor + 本地服上验；本人确认后，由「提代码 MR」岗推分支、提 MR。

**被打回时**（没有独立的缺陷修复岗，2026-12-18 本人原话「有反馈就是做这个产出的人继续改」。后台验收、MR 审查、合入、真机验收、上线前总检、线上监控或本人的反馈，只要是代码和功能的问题都回本岗）
- 先读「本次要处理的意见」，只改被指出的问题，不顺手重构、不扩范围。
- 在原功能分支、原 worktree 上继续改，追加提交，不另开分支。
- 改完在 summary 写：改了哪些文件、对应哪条意见、怎么自证（编译命令和退出码、本地服复现步骤和日志、前后对照截图）。
- 意见不是代码问题的，交棒 reject 并写去向：素材本身的问题 `"to":"art"`，落库或 DK 的问题 `"to":"dk"`，配置或文案的问题 `"to":"config"`。

## 二、做到什么程度
**必须达到**
- 服务端 Hotfix 工程 `dotnet build` exit 0、0 个 `CS` 错误（`MSB` 开头不算代码错）；客户端运行程序集与 Editor 程序集编译 0 错。附日志路径。
- 编译证据核 dll 时间戳：dll 的 mtime 晚于所有改动源文件（verification §3）。
- 改了协议：`make g` 已跑，`VersionControl.cs` 由生成器算出，不手填。
- 本地导表 rc=0，日志三签名齐：`protoc 编译成功` / `generate localization bytes success.` / `MD5 values generated`。
- DK 门禁：`python .agents/skills/displaykey/scripts/displaykey_gate.py --pre-build --ref HEAD`，`BLOCKING: 0`。
- 本地服走通 进入 → 主循环 → 结算/领奖 各至少一遍，每步有服务端日志或到账记录对应。奖励类覆盖首次领取与重复领取、重登后数据还在。
- 界面每页有「原件 | 当前」对照，复用清单里手画 UI 函数只减不增。
- 交付报告（放案子目录 `实机落地_Unity\Stage<N>_报告.md`，格式照打飞艇 Stage1）含：worktree 路径、分支、提交 SHA（不含 MR 号，本岗不提 MR）；模块进度表（已完成 / 部分 / 待补）；离线验证表（命令 + exit code + 日志路径）；新分配的 ID 表；待数值定稿项；生效方式初判（服务器热更还是部署、客户端 DLC 还是整包）。
- **交给「提代码 MR」岗的东西**（写在报告末尾和 summary）：分支名、worktree 路径、提交列表（SHA + 一句话）、还没提交的改动和原因。
- 交棒 JSON 可带 `"shots":["截图绝对路径"]` 和 `"links":[{"name":"…","url":"https://…"}]`，会显示在本人收件箱。界面类改动在 `shots` 里给「原件 | 当前」对照图。
- 报告里 开发 / 配置导出 / 编译 / 运行验收 / 提交 分开记账，没做的写「未运行验收」。提 MR 和合入不在本岗，写「待后台验收后由提代码 MR 岗处理」。

**时间不够时的最低线**
- 双端离线编译 0 错 + 导表 rc=0 + 活动默认关闭，提交留在功能分支；报告里逐条列出没跑实机的模块和原因，后台验收岗据此重点验。不许把编译通过写成功能通过。
- 共享 Unity 抢不到或被红线中断：离线部分做完，工作区改动备份，写清停在哪一条、还原回执在哪，交回登记。

## 三、要求
- 热更代码禁止访问 `VideoClip` 的 length/width/height/frameCount/frameRate，一律从 `VideoPlayer` 读；提交前 grep `\.clip\.(length|width|height|frameCount|frameRate)`。12-17 圣夜猎雪战斗播片被打断，老包把 VideoClip 成员裁掉了，判空和 try/catch 都没用。（记忆 x3-hotfix-videoclip-stripped）
- 新功能视频放 `Assets/Res/Video/DownloadVideo/<功能>/`，代码按路径播，prefab 禁止序列化 `VideoClip`；多视频目录登记 `AssetBundleCollect.cs` 的 `SeparateOnDemandVideoFolders`。12-17 大富翁 37 段视频放自建目录又被 prefab 静态引用，master iOS 提审包全挂（!7666）。机检 `python C:\ADHD_agent\KB\方法论\tools\check_ondemand_static_refs.py origin/dev_festival HEAD --repo <worktree>`。（记忆 x3-video-ondemand-standard；`.agents\skills\x3-video-ui\SKILL.md` §4.1/§4.2）
- 资源不进 `Resources` / `StreamingAssets`，不同步加载。12-14 圣夜纪念册新整包验收全过，提审时老包 + DLC 全界面白框（!7632）。（记忆 feedback-x3-verify-old-package-plus-dlc、feedback-incident-fix-dedupe-and-scope 第 7 条）
- 数值全部走配置表，不写在测试夹具或代码里；夹具不许原地改别人的现役行。12-10 大富翁合进 df 后只有代码，9 张玩法表只有样例行，数值全在 `build_r9_fixture.py`，还改了集市 1358、ChainPack 900、黑五 Reward 的现役行；道具 1280~1282 与酒馆折扣券撞号，改成 1283~1285（!7042）。（记忆 x3-monopoly-demo）
- 服务端优先写成能热更的；一旦判断要停服部署（改协议、主程序集、配置表加删列、Hotfix 引用了主程序集新增或改签名成员），在 summary 第一句写明：哪处改动、为什么热更不了。12-17 本人定「服务器代码 99% 以热更为主」。（记忆 feedback-x3-server-hotfix-first；`server\Tools\HotfixCompatCheck\README.md`）
- 角色强度落在该角色自己的格子数值，按当前选中角色结算，不做按购买状态的隐藏增伤。12-11 大富翁按购买状态做 +20%/+50% 乘区被推翻。（记忆 feedback-hero-strength-on-board-values）
- 界面用原生 prefab 整棵换皮，独立弹窗走 `WndMgr.Show<T>` / 官方 API，不在代码里拼。12-08 S1 鉴藏册 R3~R8 因代码拼页被评「复刻的依托」。（记忆 agy-reskin-relay-failure；`KB\方法论\活动程序开发\X3活动UI复刻换皮错题本.md` 错题 1~8）
- 发请求的按钮在收到 Ack 前不可点；任何 ErrCode 分支都有玩家可见反馈；自己画购买按钮的界面调 `PackViewTracer.Seen`。（`AIDocs\common-rules\ui-ux-review.md` I.2/I.3；`client\CLAUDE.md`「UI 规则」）
- Hotfix Module 不在 field 里缓存配置快照；`async void` 禁用；Hotfix 里不调 log4net 取 logger 入口；ErrCode 的 summary 写三行（单行会让 df 导表中止，12-10 !7022）。（`AIDocs\common-rules-server\Hotfix-Config-Consumption.md`；`server\CLAUDE.md`「Custom Roslyn Analyzers」；记忆 x3-df-export-and-merge-pitfalls-1211）
- 改 `CSSharedHotfix/**` 要让改动生效走启服脚本，不手敲 `dotnet build` 编 Hotfix；不为编译去 kill 别人在跑的服；Play Mode 下不改 `.cs`。（`server\CLAUDE.md`「Build & Run」；`.agents\skills\DebugUtils\SKILL.md`）
- 破坏性 git 命令不用；只读查询用 `git show/ls-tree/grep <ref>`，不用 `git checkout <ref> --`（12-17 把主仓切成 detached HEAD）；不 force push；不绕 `--no-verify`。（根 CLAUDE.md §7；记忆 feedback-incident-fix-dedupe-and-scope 第 5 条）
- 不覆盖已确认的产物：定稿图、已被 DK/prefab/配置表引用的资源，新版放独立目录或加版本后缀。（根 CLAUDE.md §9）
- 流程清单、机检脚本不进项目仓（!7675 被否）。（记忆 feedback-incident-fix-dedupe-and-scope 第 3 条）
- 不改 demo 定稿的表现；方案做不了 reject 回 spec，不自行缩范围。（根 CLAUDE.md §8）
- 提交只发生在自己的功能分支 worktree，主仓工作区不 commit。根 CLAUDE.md §6 写「git 提交一律由用户进行」，管线内无头运行是否豁免未找到依据，待本人定。
- 不提 MR、不自行合入。2026-12-18 本人定：MR 在 Unity 后台验收通过、本人反馈之后才提，由「提代码 MR」岗做。旧先例（打飞艇 Stage1 由执行方在独立 worktree 提交后直接推 Draft MR !7210）不再照做。功能分支是否先推到远端，未找到依据，待本人定；在定之前不推。

## 四、知识记录
**每次必读**
- `C:\x3-project\CLAUDE.md` — 全仓工作规范、编号登记、Git 闸 — 开工第一件事。
- `client\CLAUDE.md` + `client\AGENTS.md` — UI/Meta 规则、黄金样板、五档编码规范入口 — 动客户端前。
- `server\CLAUDE.md` — 热更边界、编译与起服坑、Roslyn 规则 — 动服务端前。
- 开发方案定稿与定稿 demo — 本案的范围与验收截图清单。
- `X3活动UI复刻换皮错题本.md` — 16 条界面复刻坑 — 做任何界面前。
- 记忆 x3-hotfix-videoclip-stripped、x3-video-ondemand-standard、feedback-x3-server-hotfix-first、x3-monopoly-demo — 四次事故的规则。
- 仓内技能 `verification` — 怎么算验证过 — 报完成前。

**遇到再读**
- `AIDocs\common-rules\` 的 popup / redpoint / event / canvas-sorting / top-resource / ui-ux-review — 接对应框架时读那一篇。
- `AIDocs\common-rules\activity\` 的 ui / data-and-proto / event-and-trigger — 做活动玩法时。
- `AIDocs\common-rules-server\` 四篇 — 配置消费、日志、存量数据修正、玩家状态落盘。
- `AIDocs\x3-frameworks\`（含 `hotfix\hotfix-client.md`、`hotfix-server.md`）— 查框架机制、判 AOT 还是热更。
- 仓内技能 ui-prefab-headless、unity-hotfix-bridge、x3-awm-hotfix、DebugUtils、x3-unity-test、x3-video-ui — 造 prefab、推热更 dll、连 Editor、WebGL 回归、接视频。
- 个人技能 x3-feature-test、x3-local-server、gui-implementation-sop — 本地服联调、端到端验证、界面改动取证。
- `server\Tools\HotfixCompatCheck\README.md` — 判 Hotfix 是否引用了线上主程序集没有的成员。
- 多机协作手册、`x3_unity_lease_README.md` — 占位、同步、归还的规矩。
- 打飞艇 `实机落地_Unity\` — 一次完整的 demo→Unity 落地（Stage1~4 报告、红线中断与续做）。
- 记忆 x3-versioncontrol-merge-conflict — 改协议与稀疏 worktree 的做法。

## 五、复盘什么
**交棒前自查**
1. 验收截图清单每一页，是否都有对应实现和「原件 | 当前」对照。
2. 新代码里有没有 `VideoClip` 成员访问、`Resources`/`StreamingAssets` 新文件、prefab 上的 VideoClip 引用。
3. 数值是否全在配置表；夹具有没有动别人的现役行；新号有没有撞号。
4. 生效方式初判写了没有；要部署或要整包的是否放在 summary 第一句。
5. 报告里的每个「通过」是否都有本轮命令输出；没跑的是否写了「未运行」。
6. 共享 Unity、本地服、测试号、改过的 `local_conf.ini` 是否已还原并交回。

**上线后回头看**
- 本案被后台验收岗打回几轮；MR 审查、合入、真机验收、总检、线上监控各退回几条。原因归哪类：偏离仓库范式 / 原件元素缺失 / 包装残留 / 文案与数字不一致 / 热更或 DLC 不兼容 / 数值没进配置。
- 有没有问题只在 DLC 同步、瘦身构建或提审才暴露。
- 提 MR、合 df 时冲突了几个文件，哪些是能提前避开的（DK 并集、VersionControl、tsv 主键）。

**记到 MEMORY.md 的格式**：一行一条，`日期 案子编号 事实`，只记会改变下次做法的。例：`2026-12-17 XMAS-CANNON UIXmasCannon.prefab 直挂 VideoRes/XmasCannon 10 个资源被机检扫出，与大富翁同类，改按名字播`。
