# 镜像构建冻结（build freeze / thaw）

> 所属 skill：`server/x3-svr-deploy`，主文件见 `../SKILL.md`。
> 何时读：`build freeze` / `thaw` 报错、要人工开关触发器、做「提交可靠性分析」、或改 `scripts/build_gate.py` 时。
> `x3-svr-hotfix` 复用同一模块和同一份记录，差异见「与 x3-svr-hotfix 共用」；改 `build_gate.py` 后两边的测试都要跑。
> 门禁真相源是 `deploy_cli.py build status` 与 `run` 的输出，本文只讲依据和操作。

## 为什么要冻结

`master` 是覆盖式 tag：每次 master 构建成功都会覆盖它。部署进行中只要完成一次 master 构建，后面的批次或阶段
拉到的就是另一份镜像。2026-10-15 gold 维护单 1924 出过这个事故：full 阶段进行中，master 被一个坏提交覆盖，
后续批次起服失败 36 服（`stuck-and-recovery.md` §八）。

冻结的范围是**整个部署**：单张 `run` 冻结到它收尾；六步轮次冻结到 round done。阶段之间也不能放开，
否则 kvkmap 和 full 跑的可能是两份镜像。

## kadmin 侧事实（2026-10-16 实测）

| 项 | 值 |
|---|---|
| 工作流 | `Dockerfile-构建服务器镜像-Release`，id `1345`，在 dev inner kadmin（`api-kadmin-inner.tap4fun.com`） |
| 触发器 | id 821，「代码仓库回调触发」（triggerKindId=2），分支匹配 `^(master\|master_bugfix)$` |
| 自动触发开关 | 工作流的 `activeStatus`：前端工作流列表的「激活状态」列，或编辑页「触发器」卡片右上角的开关，两处是同一个开关。打开是 1，关闭时前端发 0 |
| 改开关 | `PUT /api/workflow/active`（form：`id`、`activeStatus`），**只认前端登录态 token**（header `token`）；openapi accessKey 没有这个接口 |
| 查开关 / 构建记录 | openapi `POST /api/workflow-key/query`、`/api/workflow-key/history`（accessKey，与 `x3-svr-hotfix build-info` 同源） |
| 构建状态 | `init` = 排队，`executing` = 执行中；`success` / `failure` / `stopped` 为终态（前端源码 `["init","executing"]`） |
| 分支 | history 的 `sign`；镜像 tag `master` 只认 `sign=master` 的构建（与 hotfix `_master_success` 同口径） |

接口路径取自 kadmin 前端 bundle（`getTriggers` / `modifyActiveStatus`）。

**已实测**（2026-10-29 gold 轮次 20261029-1447，构建 400336 / `24886dabf1be`）：
- 关闭 `activeStatus` 后 master 推送确实不再触发构建：冻结期间 master 从 `24886dabf1` 推到 `a2ad44ac02`，没有出镜像。
- 本机 token 能改 1345 的开关（`freeze --apply` 关闭、收尾自动恢复都成功）。
- 收尾 thaw 的补构建生效：恢复时补触发了 400470。

**待实测**：
- 关闭期间 kadmin 页面「执行」按钮还能不能手动构建（`recover` 修镜像时要用）

## 关开关前等 master 导表（X3导配置）

> 2026-10-29 gold 改:`--export-wait yes|no` 显式指定(给了就不读 stdin);不给时终端里问 10 秒、默认等。后台没人答也按「等」—— 不等的代价是确认的构建只有代码没有配置(1924 那类),比多等几分钟大。
> 「分支未知」的排队导表(Jenkins 队列里没有 branch 参数 = 手工触发或旧版 jolt)只剩它们时最多等 `UNKNOWN_QUEUE_WAIT` = 5 分钟仍没开跑即放行并告警:2026-10-29 一个分支未知的排队导表排了 64 分钟始终没跑、不是 master 的,freeze 默认等,开关 9 分钟以上没关(jolt 2026-10-30 起带出排队项参数后这类项只可能是手工触发)。等待期间每次打印都标「自动触发开关尚未关闭」。

Jenkins `X3导配置` 把 gdconfig 导出的 ProtoGen 产物（`client/Assets/Res/Config/ProtoGen/*.bytes`、`AllTableDataMd5.txt`、
`VersionControl.cs`）由 `c6robot` 以「…-robot-NNNNNN」合并提交推回同名分支。`server/docker/Dockerfile` 会 `COPY client/`，
所以这些产物会进镜像。master 的 CI 导表每次合并都会自动跑，一轮 10~20 分钟（2026-10-26 实测与 dev 交替，`config_source=auto`）。

如果导表还在跑时就关了开关，它的推送会被拦。冻结确认的构建只有代码，没有配套配置，配置 md5 对不上就会起服失败（1924 的失败锚点就是 `InitReload` md5）。所以：

- 询问：发现导表时只问一次「等它结束再关开关？[Y/n]」。`ASK_TIMEOUT` = 10 秒内不选、直接回车、stdin 已关（EOF）都按默认等。
  答 `n` 就不等，立刻关开关，并告警本次构建不含该导表。非交互调用用 `--export-wait no` 选不等（`--export-wait yes|no` 给了就不问）。读 stdin 放在线程里带超时，因为 Windows 的 `select` 不支持控制台句柄。
- `freeze --apply`：开关开着时，**关之前**先等 master 导表结束（`EXPORT_WAIT_TIMEOUT` = 40 分钟）。超时 exit 3（`PENDING_EXIT`），此时开关和冻结记录都还没动，重跑会接着等。
  在途构建等超时（`--wait-timeout`）同样是 exit 3，但开关保持关闭。exit 2 只留给「最后一个构建没成功、已中断并恢复开关」。
- 推送后核对：开始等之前记下 master HEAD。导表结束后如果 HEAD 变了，就轮询 kadmin，直到出现以新 HEAD 为 commit 的构建（在途或已结束都算），上限 `REPLAY_TIMEOUT` = 7 分钟。等到了再关开关，由「等在途构建」接住；等不到就大声告警「本次确认的构建可能不含该配置」，不静默放过。HEAD 没变（导表没推东西）就不核对。
HEAD 拿得到与否都不静默：还没看到变化就拿不到（含 `head0` 本身拿不到）打「核对不了」提醒后跳过核对；
看到过变化之后再拿不到，不当作没推送，照样等到上限统一告警（报看到过的 sha）。
  2026-10-26 实测 7 次机器人推送（`c4cde6a`、`37006f5`、`4f0d654`、`ba5b30f`、`4a7d960`、`2a8c739`、`bdd8b6a`）：kadmin 构建都比对应导表 job 结束早约 1 分钟登记，常态下一查就有。
  机器人的 commit 时间比它合入 master 早 4~5 分钟，没有构建在跑时也一样（`ba5b30f` 15:32:43 提交，15:37:35 出构建，期间没有构建在跑），所以不能拿 commit 时间去算登记延迟。
  也没有观察到在途构建会推迟登记：`2a8c739` 的 399390 在 16:14:27 登记，而 399383 到 16:14:32 才结束。7 分钟只是兜底上限。
  原来固定等 15 秒的问题不在于时长，而在于等不到时没有任何信号。
- **已知窗口（复核后决定不改）**：`head0` 在第一次看到导表时取（在询问之后）。如果在这之前机器人已经推送，导表结束后 HEAD 不会变，就跳过核对。
  这个窗口并不是询问的 10 秒造成的：推送稳定发生在导表 job 结束前约 1 分钟，只要第一次观察落在最后约 1 分钟内就会遇到。把 `head0` 挪到询问之前，窗口只会从约 70 秒缩到约 60 秒，堵不上。
  真要堵上，得拿到导表 job 自己推的 commit（例如用 jolt `/api/build_log` 的 grep 去日志里抽），改动不小。
  不改的依据：跳过核对时，推送已经早于 `head0`；而关开关要等到下一次轮询看到导表结束，中间至少隔一个 `WAIT_POLL`（30 秒）。kadmin 构建登记稳定发生在对应导表 job 结束前约 1 分钟（#1194/#1195/#1196 分别早 64/68/64 秒），而 `_wait` 在 job 结束后最多 `WAIT_POLL` = 30 秒读取，余量 ≥34 秒，构建已经在 kadmin 里，会被「等在途构建」接住。HEAD 核对只是给登记异常变慢兜底。
  兜底能力两边不一样：hotfix 有 release 的 `tag == plan.head` 拦截；deploy 没有，靠 freeze 输出的确认 commit 由人核对。
- 等导表可达几十分钟，期间别的工具或 env 可能已经冻结（登记 holder、关开关、取 HEAD 快照）。所以等完之后会**重读**冻结记录和开关状态，复查 `rebuild_pending`；`_wait` 之后写入确认构建时也会重读记录，不用旧记录覆盖别人刚加入的 holder。
- 开关已经是关的，且还没确认过构建：等了也没用，推送照样会被拦。这时只告警，提示要带上这份配置就先 `thaw`，等导表结束后重新 freeze。
- `status` / dry-run：只列出导表现状，jolt 不通只告警。
- 查询走 jolt（`JOLT_SERVER_URL`，默认 `http://172.20.110.33:8901`），不直连 Jenkins（`qa/test-env-prepare-x3` 的约定）。
  - `GET /api/param_history?job_name=X3%E5%AF%BC%E9%85%8D%E7%BD%AE`：`job_name` 必须传编码后的路径，传原文会被当成别名，回 `UNKNOWN_ALIAS_OR_PATH`。`result=null` 表示在跑，`params.branch` 是分支。
  - `GET /api/nodes`：排队项自 jolt 2026-10-30 起带 `params`（来自 `actions[parameters]`，如 `{"branch": "master"}`），**别的分支的排队项直接排除**；没有 `branch` 的（手工触发、旧版 jolt）仍按「分支未知」保守算上。排队超过 6 小时的视为卡死，不等（2026-10-26 实测队列里挂着几个月前的项）；缺 `in_queue_since` 的判断不了，按在排计入。
- jolt 不通时 `--apply` exit 4，开关没动。人工在 Jenkins 确认没有 master 导表在跑或排队后，才可 `--force --force-reason`，会留痕。
- **触发器 821 覆盖机器人提交（2026-10-26 实测）**：只改 `gdconfig/tsv/` 的人工合并 `fe7fe58`、`6ce9b79`、`1036718` 都**没有**出构建，
  紧随其后、只改 ProtoGen 产物的机器人提交 `ba5b30f`（399367）、`2a8c739`（399390）、`bdd8b6a`（399402）各自出了构建，而且中间没有其它推送。
  所以目录过滤排除了 tsv，但覆盖导表产物：tsv 改动只有等导表推回产物才会进镜像，这也是关开关前必须等导表的原因。
  复核：`git diff --stat <c>^1 <c>` 对照 `hotfix_cli.py build-info --limit 30` 或 kadmin history 的 commitId。

## 恢复后补触发被拦的构建

冻结期间推到 `master` / `master_bugfix`（触发器 821 的匹配分支）的提交被拦，恢复时要核对它们有没有出构建。
Kadmin 会不会在开关打开后自动重放被拦的 webhook **未实证**，所以工具不假设会或不会，按分支 HEAD 和实际构建历史决定是否补触发。

- **检测**：kadmin 不记录被拦的推送，只能比对冻结前后的远端 HEAD（`git ls-remote git@git.tap4fun.com:x3/x3-project.git`）。
  快照**在关开关之前**取：关之后才取的话，关闭到快照之间被拦的推送就漏了。重跑 `freeze`、第二个 env 加入时都沿用首次的快照。
- **不能拿「HEAD 是否等于最后一次构建的 commit」判断**：触发器带目录过滤，不是每次推送都出构建。
  2026-10-16 实测 master HEAD 是 `c31fafd9`，最后一次构建却是 `0fa12cf7`，那时并没有冻结。
- **补触发**：HEAD 变了的分支各执行一次（openapi `/api/workflow-key/execute`，`srcType=branch`）。
  冻结前或恢复时有一次取不到 HEAD，就**无条件补一次 master**。
- **防重复**：开关打开后等 15 秒再看构建记录。只有该分支已有**构建的正是新 HEAD** 的记录（在途或已结束都算，
  比如 kadmin 自己补放了 webhook，或有人手工点过）才跳过。在途构建如果是旧 commit，照样补触发：宁可多构建一次，也不能漏。
  commitId 与 ls-remote 都是 40 位小写 SHA（2026-10-16 核对 30 条 history），直接整串比较。
- **失败**：打印「⚠⚠ 需要操作人手工触发构建」，`thaw` 退出码为 2。这时开关已经打开，但冻结记录（含 HEAD 快照）**保留**，
  并标上 `rebuild_pending`，所以可以重试：排除原因后重跑 `build thaw --apply`，它只补构建，已有对应构建的分支会跳过；
  也可以在 kadmin 手工执行，之后重跑同一条命令清掉记录。补构建没完成前，`build freeze` 会拒绝（不认 force），
  以免新的冻结覆盖这份快照。
- `git ls-remote` 用 `stdin=DEVNULL` 加 `GIT_SSH_COMMAND=… -o BatchMode=yes`（经子进程 env 传，在已有的 GIT_SSH_COMMAND 后面追加）。
  遇到要口令或要确认 host key 时会立即失败，按「取不到 HEAD」处理，不会卡满 60 秒超时。

## 提交之后的复核（盯盘 / 续跑 / attach）

提交那一刻的门禁管不到之后的事：1924 就是 full 阶段进行中 master 被覆盖。

- `run` / `recover` 盯盘时，开盘复核一次，之后每一批**进入停服时**再复核一次（进入停服就意味着要拉镜像）。
  `run --resume` 按维护单的 `serverVersion` 在入口复核。复核不过只**大声告警、不中断**，因为中断有窗口约束，由人决定。
  同样的问题只报一次；kadmin 不通也只告警。
- `round attach`：网页发单工具拦不住，只能在登记时补查。tag=master 时走同一个构建门禁：`--apply` 拒绝登记（可以 `--force`），dry-run 只告警。
  **已知缺口**：网页发出去的单在提交那一刻没有工具层门禁，attach 只能事后发现 master 变了，到那时单可能已经在跑。
  所以 gold 网页发单前，人必须先看 `build status`。
- dry-run 时 kadmin 不通：降级成一条告警，照常出预览；`--apply` 时查不通就硬拦。
- 用 `executeParams=""` / `executeImages=""` 执行 1345 **已实证受理**：2026-10-29 gold 收尾 thaw 补触发出 400470（见上文「已实测」）；
  x3-project 侧副本的文档（提交 `52aaec33c37`）另记有 2026-10-26 gold 的同样结论。受理不等于构建成功，继续看 history。
- **未实证**：开关重新打开后 kadmin 会不会补放被拦的 webhook（会的话，防重复逻辑会跳过，所以这段逻辑保留）。

## 凭据与权限

工作流固定在 **Kadmin Inner**，与 iGame 的目标环境无关：部署 Gold 时 Kadmin 也选 Inner。
两种凭据各管各的：openapi accessKey 管查询、构建历史和补构建；`X3_KADMIN_WEB_TOKEN`（前端登录令牌）管开关。
查询成功不证明有开关或执行权限。两者的验证判据、401 / 403 / 非 JSON 的排查见 `env-setup.md`「Kadmin 登录、令牌与权限」。

`X3_KADMIN_WEB_TOKEN` 和 `x3-svr-hotfix` 共用仓库根 `.env` 的同一个键。获取和续期都**不依赖 wmux / MCP**：

```bash
python <agent_skill>/server/x3-svr-hotfix/scripts/hotfix_cli.py refresh-kadmin-token   # 专用 profile 浏览器 + CDP
```

手工后备：登录 <https://kadmin.tap4fun.com>，在 F12 Console 执行 `localStorage.getItem('token')`，把结果写进 `.env`。
JWT 大约 3 天过期。`freeze` 在关闭开关前会检查 token 剩余是否不少于 12 小时：关和开用的是同一个 token，
中间隔着整个部署，token 必须撑到恢复那一刻。`exp` 预检只看有效期，不证明服务端授权。

## 开关失败时：提醒操作人手工处理

工具关不掉或打不开开关（token 缺失或过期、权限不足、接口异常）时，**不会自己想别的办法**，而是打印
「⚠⚠ 需要操作人手工关闭/打开构建自动触发」这一段，里面有页面路径、要拨的开关、拨完之后重跑哪条命令。
**agent 必须把这段原样转告用户**，等用户拨完再重跑。

- 关闭失败：退出码 4，本地已记下「恢复归本次部署负责」。人手工关掉后重跑 `build freeze --apply`，工具复查到已关闭，接着等在途构建；部署完成时仍会负责打开。
- 打开失败：退出码 2（`thaw`），或在部署完成时打印提醒（不会把成功的部署报成失败）。本地冻结记录会保留，`state` 会一直提示。人手工打开后重跑 `build thaw --apply`：工具复查到已打开，只清理本地记录。
- **开关关着、本机却没有冻结记录**：`build status` 打印「疑似泄漏」警告。可能是别人那一轮没恢复，或有人在 kadmin 手动关了；但别的机器正在部署或热更时也是这个样子，因为冻结记录只存在发起者本机。这时 `thaw` 什么都不做（没有记录）。**先在群里确认没人正在依赖这次关闭**，再到 kadmin 手动打开，并补触发一次构建；不要直接打开。2026-11-17 gold 实例：15:2x 开关关着、无记录、无在途构建，15:20 有人手动触发了一次成功构建。

## 本地记录

仓库根的 `.x3_build_freeze.json`（不提交）。它不放在 `.x3_deploy_state.json` 里，因为 `x3-svr-hotfix` 也用同一份：
开关全局只有一个，两个工具各记各的，一方收尾时就会把另一方还在依赖的开关打开。

- **跨进程锁**：deploy 和 hotfix 可能同时 freeze / thaw，各自读到旧记录、改完写回，后写的会盖掉先写的 holder，
  先收尾的一方就会误判自己是最后一个而提前打开开关。所以「读记录 → 改 holders → 写回 → 据此开关」在
  `.x3_build_freeze.json.lock` 的 OS 级文件锁内完成（进程退出即释放；等锁最多 10 分钟，超时报错不死等）。
  等导表、等在途构建、恢复后的补构建这三段长操作不占锁（补构建前 `rebuild_pending` 已落盘，新的 freeze 会被拦），等完进锁重读记录和开关；重读时发现本 env 已不在 `holders`（期间被 thaw 清掉）
  就报错让人重跑，不把等待前的旧记录写回去。
- **同一份记录的前提是同一个仓库根**：两个工具都按 `__file__` 向上找仓库根。从不同的 checkout / worktree 跑，
  记录和锁各是各的，互相看不见，不能并行操作这个工作流。
- `by_us`：恢复是否归本工具负责。冻结前开关就是关的（别人关的），收尾后不替他打开。后加入的持有者沿用首个持有者的 `by_us` 和 HEAD 快照。
- `holders`：正在依赖这次冻结的 `工具:env`，如 `deploy:gold`、`hotfix:gold`。最后一个释放的才会把开关打开；
  补构建失败时，`build status` 和 `freeze` 的拒绝信息会给出各持有者自己的 `thaw` 命令。
- `build`：确认过的构建（hid / commit / 完成时刻）。`run` / `recover` 提交前会核对 master 最新构建仍是它。

## 与 x3-svr-hotfix 共用

`hotfix_cli.py build status / freeze / thaw` 复用本模块（`build_gate.bind` 换宿主），只有三处不同：

| | deploy | hotfix |
|---|---|---|
| 恢复时机 | 单张 `run` 收尾 / 轮次 round done | `verify-all` PASS；定向热更（release 非 all）为 `observe-gate` PASS |
| 门禁位置 | `run` / `recover` 提交前、`round attach` 登记时、盯盘逐批复核 | `release --image-tag master` 提交前 |
| 强制范围 | 所有 env（tag=master 时） | 只有 gold；dev/beta 主动冻结过才核对 |
| 最后一个 master 构建失败 | 中断并恢复开关（发的是旧版本） | 不中断：认 tag 实际指向的最近一个成功构建，列出其后失败的构建；冻结后又失败的构建不算漂移（tag 没变），在途构建照样拦 |

热更不能卡在 master 构建坏着的时候。它发的内容由 hotfix release 的 `tag == plan.head` 核对兜底。

## 提交可靠性分析（freeze 成功后，问过用户、用户同意才做）

目的：在停服之前看清这次要上线的到底是哪些提交，提前发现 1924 那种坏提交。

1. **定范围**：
   - 新版本：`freeze` 输出的 commit（记为 `C_new`）。
   - 线上当前版本：`python <agent_skill>/server/x3-svr-hotfix/scripts/hotfix_cli.py c-prev --env <env>`，取主组的 commit（记为 `C_prev`）。各服版本不一致时，按最旧的那组来算。
2. **取提交**：在 x3-project（或任一 worktree）执行 `git fetch origin master`，然后 `git log --oneline --no-merges C_prev..C_new` 和 `git diff --stat C_prev C_new`。
   x3-project 是浅克隆，`C_prev` 不在本地时先 `git fetch origin <C_prev>`；仍取不到就如实报告，不要拿 author date 去猜范围。
3. **重点看**（按风险排序）：
   - 起服路径：`server/*/` 启动、配置加载（1924 的失败锚点就是 `InitReload` md5）、DB schema / 迁移、协议
   - 配置表结构变更（`client/Assets/Res/Config/ProtoGen/` 下的结构，不是改值）
   - Revert、标题含 WIP / tmp / test 的提交，或是直推 master、没有对应 MR 的提交
   - 单号：提交信息里的 `X3NEW-xxxxx`，单子状态是否已解决
   - 重点改动用 `server/x3-code-review` 的检查项过一遍
4. **输出**：提交数、按风险分组的清单（提交、作者、改了什么、为什么有风险）、结论（建议发 / 有疑点需确认 / 建议不发）。
   是否继续部署由人决定。如果决定不发，执行 `build thaw --env <env> --apply` 恢复自动触发。
