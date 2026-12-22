---
name: x3-svr-deploy
description: X3 服务端**版本发布**的停服部署通道：通过 iGame 停服维护窗口发起部署（配置维护信息 → 审批 → 分批：广播/停服/备份/更新/启动/测试/放服），覆盖 dev/beta/gold 三套环境。全流程闭环：部署前分析新增内容（逐 MR 判哪些需停服、哪些热更就能上）→ 部署前钉钉通知 → 部署 → 部署后自动监控（error 基线对比 + 放服后登录）→ 结果通知。部署 master 前先冻结 kadmin 镜像构建（关自动触发、等在途构建、确认最后一个成功），部署完成再恢复。触发场景：六步自动部署、一键发版、自动推进、切导量、恢复导量、部署登记 Google Sheets、部署前分析、这次发版改了什么、哪些能热更哪些要停服、部署通知、部署后监控、部署后有没有报错、发版部署、停服部署、挂维护部署、igame 发起部署、开维护单、走维护窗口、放服、改预计放服时间、中断维护、查维护进度、部署进度、冻结构建、关闭/恢复 master 自动构建、部署前检查构建、镜像预热 / 预热没生效 / 维护单 warmUpId、部署 / 发版复盘（这次部署有什么问题、可优化项）。**不是热更**——配置改值/Hotfix 代码走 x3-svr-hotfix；主工程改动、配置表结构变更才走本 skill。
---

# x3-svr-deploy：通过 iGame 停服维护发起 X3 部署

> 页面：<https://igame.tap4fun.com/#/server/maintenance>
> 与 `x3-svr-hotfix` 互补：热更是增量通道（配置改值 + Hotfix DLL，不停服）；本 skill 是全量通道
> （换镜像，必须停服）。分流判据见 `x3-svr-hotfix` 铁律 3/4。

## 先选入口

| 场景 | 用哪条 |
|---|---|
| **gold 发版(六步)** | `auto --env gold`(只读预览:选项 + 计划 + 自检)→ 人确认 → `auto --env gold --apply`(后台跑)。见「X3 六步 round」 |
| beta / dev 单张或少量服 | `run --env beta --tag dev --servers …`(dry-run → `--apply`)。见「主路径:run」 |
| 网页已发单 | `round attach --id` → `process` → `round verify-phase` |
| 起服失败的服已从可维护列表消失 | `recover`(`references/stuck-and-recovery.md` §八) |
| 只想知道这次改了什么 / 要不要停服 | `analyze` |
| 部署后有没有漏部署 / 没起来 | `audit --env <env> --mid <单号,...>`(只读,kadmin + 可选 Loki) |
| 上一轮切过导量没恢复 | `auto --env <env> --restore-flow`(dry-run)→ `--apply` |
| 配置改值 / Hotfix 代码生效 | 不是本 skill → `x3-svr-hotfix` |

## ⛔ 铁律

1. **回执 ≠ 执行。** 判据只有两条：iGame `currBatchStatus` 真的变了 + Loki 逐 service 验活。
   `END=10` 只说明编排跑完，**不代表每个 service 都起了**（2026-09-23 beta 实测：330 起了、331 没起，
   平台 `autoException=0` 完全看不出）。
2. **写操作默认 dry-run，必须显式 `--apply`。** 停服是对外运营动作，停多久、公告怎么发、保护罩开不开由人定。
3. **全项目组串行**（平台硬约束：一个项目组同一时段只能处理一起停服维护）。开跑前先 `current`。
4. **有审批。** 提交成功 ≠ 已开始，可能挂在审批队列；改预计放服时间同样要审批。
5. **中断不回滚。** 中断后已执行的步骤不做任何处理，停了的服不会自己起回来。
6. **gold 发单锁**（`GOLD_WRITE_LOCKED`，当前 `False`）。2026-10-15 由用户决定解封；之后 gold 已由工具完整跑完两轮六步
   （20261022-1432、20261029-1447，各阶段均有验活记录）。锁上（`True`）时 `run` / `recover` / `auto` 的 gold 提交一律 exit 4、
   不认 `--force`；`serving-time` / `interrupt`（止损处置）与 `build freeze / thaw`（只动构建开关）不受锁管。
   gold 与 beta 同走「dry-run → 人确认 → `--apply`」；盯盘输出与 iGame 网页不一致时在网页处置，不重复提交。
7. **门禁真相源是工具输出，不是文档。** 拿不准先 `state`，前置不满足 exit 4。流程类门禁可用
   `--force --force-reason "<理由>"` 越过并留痕到 `_force_log`；gold 发单锁（锁上时）与缺数据类拦截不认 force。
   > 抄自 `x3-svr-hotfix` 铁律 0：2026-08-14 gold 试水到全服只隔 4 分 51 秒没人拦，因为顺序只写在文档里。
8. **gold token 单独取**，走外网网关 `webgw-cn.tap4fun.com`；dev/beta token 打 gold 一律 401。见 `references/env-setup.md`。
9. **部署 master 前先冻结构建，部署完成才恢复。** `master` 是覆盖式 tag，部署中途任何一次 master 构建都会换掉后续批次的镜像
   （1924 事故的根因）。`run` / `recover` 带 `--tag master` 提交前会核对冻结状态，不满足 exit 4。见下方「镜像构建冻结」。
10. **闭环：先分析再停服，`--apply` 即授权通知，监控只报不拦。** gold `--tag master` 的 `run --apply` 要求 `analyze` 分析的就是冻结确认的那次构建，
    否则 exit 4（可 force）。分析结论不是「需停服」时先向人说明可改走 `x3-svr-hotfix`。人对 dry-run 说「发」= 同时授权本次部署的钉钉通知
    （部署前 / 完成 / 中止 / 监控结论），中途不再另问。部署后监控发现异常只报告并通知，工具不中断、不回滚，处置由人定。见 `references/closed-loop.md`。
11. **gold 六步默认走 `auto`：启动时选一次，之后无异常自行推进，异常即停。** 人只在启动时确认一次（dry-run 的选项表 + 六步计划，
    含切导量目标与权重）；`auto --apply` 同时授权本轮全部写操作（六张维护单、切导量 / 恢复导量、通知、Sheets 登记）。
    中途暂停后续跑是同一条命令，沿用启动时的选择，不再另问。**切导量是改线上导量权重：不做真实测试，只走 mock 单测**（用户 2026-10-29）。
    升级前就开着的轮次（无 `closed_loop` 标记）沿用原行为，auto 不接管。

## 谁在干活

iGame（ARK-Flow）负责编排：审批、自动分批、批内 13 步（广播 → 保护罩 → 停服 → 备份/更新库 → 启动 → 测试 → 放服 → END）、
异常状态、串行锁。容器真正起停是 **Kadmin**，新镜像在「启动服务器」那步生效。

本 skill 是 iGame 的**薄封装**：构造并提交维护单、X3 跨维护单顺序门禁、只读盯盘、Loki 交叉验活。
**不重写单张维护单的状态机，工具端没有触发步骤的命令。** 人负责：启动时的选择、审批、异常暂停后的判断、
卡住后在页面点「继续/重试」。切导量由 `auto` 调 iGame 导量接口完成（手动推进的轮次仍由运营在 iGame 操作）。

## 主路径：`run`

```bash
cd <skill目录>/scripts
python deploy_cli.py check-env --env beta       # 凭据自检，缺啥打印怎么取
python deploy_cli.py current   --env beta       # 有没有别人在跑
python deploy_cli.py build freeze --env gold --apply   # 仅 --tag master：关自动触发 → 等在途构建 → 确认最后一个成功（见下节）
python deploy_cli.py analyze --env gold                # 部署前分析：线上版本..冻结的构建，逐 MR 判需停服 / 可热更（gold master 必做）
python deploy_cli.py run --env beta --tag dev --servers 310,320,330                  # dry-run：打印分批时刻表 + 完整 payload + 通知草稿
python deploy_cli.py run --env beta --tag dev --servers 310,320,330 --countdown 3,1 --apply
python deploy_cli.py run --env beta --resume 658 --apply                              # 会话断了 / 卡住恢复后接着盯
python deploy_cli.py audit --env gold --mid 1956                                      # 只读：逐 service 查 kadmin（Run / Down、部署时刻、宿主机），回答「有没有漏部署 / 没起来」
python deploy_cli.py show --env gold --id 1956 --brief                                # 只看单级与逐批状态；--json 输出合法完整 JSON
```

**发单流程，agent 必须照此，不得跳步**：

0. `--tag master` 时先走完下节「镜像构建冻结」（冻结成功 + 问过要不要分析提交）。
0b. 跑 `analyze --env <env>`，把结论（需停服原因、可热更项、需人工判定项）给人看。base 默认取上次六步收尾记录的线上版本；
   首次没有记录时自动跑 hotfix `c-prev --env <env>` 取 `MAIN_BASE` 作 base（取不到才 exit 1，按提示手工 `--base`）。结论只有可热更时，建议改走 `x3-svr-hotfix`，由人决定。
   「需人工判定」里的协议变更要问清要不要 `--force-update`。
1. 先不加 `--apply` 跑一遍，把打印出的分批时刻表（每批停服 / 放服时刻、service 列表）、**镜像预热计划**（预热哪些主机、哪些 service 没有主机名）、payload 摘要和**部署前通知草稿**给人看。
2. 停多久、公告怎么发、要不要倒计时和保护罩由人拍板；人明确说"发"之后，再原样加 `--apply`。这次确认同时授权本次部署的钉钉通知（铁律 10）。
   `run --apply` 会一直跑到部署后监控结束（最后一批放服后再约 30 分钟），**必须用结束时能唤醒会话的后台方式运行**，
   各 harness 的做法与做不到时怎么说见 `references/harness-run.md`。
3. gold 发单前先过下方「gold 上线前检查清单」。`GOLD_WRITE_LOCKED` 为 `True` 时 gold **只跑只读命令和 dry-run**，
   不要尝试 `--apply`，也不要找绕过办法。

`run` 一条命令做完网页那一整套：查串行锁 → 服号展开成 service（`330` 自动带 `331`，map 先 play 后）→
调 iGame `batch_info` 自动分批并校验（必须恰好覆盖所选 service、服对不拆，否则不提交）→ 构建 / 分析门禁 →
**镜像预热**（见下节）→ 按前端算法排每批停服/放服时刻 → 提交（自动模式，带 `warmUpId`）→ 只读盯盘（**逐批验活**）到全批 END → **收尾验活**逐 service 确认起服，任一不过即停（exit 2）。

`run` 的闭环部分（详见 `references/closed-loop.md`）：提交成功即发「停服部署即将开始」，此时首批停服还在 `--stop-in` 分钟后（带 `--countdown` 时再加上最大倒计时档位）。
盯盘中止时发「部署中止」。部署完成时依次做：记线上版本 → 恢复构建 → 发「已放服」→ 放服后第 5/15/30 分钟监控 → 发监控结论。
监控看两件事：一是 error 与停服前 30 分钟基线对比，有新增或激增才报；二是放服后各服有没有人登录。
通知默认只有 gold 发（`--notify auto|on|off`），监控用 `--observe 5,15,30` 指定检查点，`0` 关闭。

盯盘的兜底（2026-10-29 gold 1956 暴露后加，详见 `references/stuck-and-recovery.md` §七）：
- **批次卡住**：同一批在同一步停留超过「每批维护时长 × 3」（且 ≥ 6 分钟、盖过倒计时）即告警一次，列出该批哪些起了 / 哪些没起（Loki + kadmin），并发钉钉。
  卡在「停服」不进「启动服务器」时 `autoException` 可能 30 分钟都是 0，以前这段完全无告警。
- **Loki 慢不拖死盯盘**：盯盘 / 验活路径单次 Loki 查询 30 秒上限，连续失败即熔断 3 分钟；熔断期间验活改用 **kadmin 佐证**
  （Run 且本单停服后部署，标「仅容器层」——Start Failed 只有 Loki 有，Loki 恢复后 `audit --loki` 复核）。
- **时限顺延**：到预计时限仍未全批 END 不退出，告警一次并顺延 30 分钟（最多 4 次）；用完才 exit 2，并说明这是盯盘时限、不代表部署失败。
- 取维护单持续失败（401 / 网络）5 分钟告警一次。
- 「继续」会重跑整批「启动服务器」，已起的服会再重启一次（个别服失败时代价是整批再停一次）。

盯盘行为：进度变化实时打印；平台 `autoException` 立刻打详情（后续批次停住，去页面「继续」，盯盘不退出）；
401 不退出，更新 `.env` 后自动恢复；维护单被中断即停并打处置清单。**停下来不自作主张**，由人决定下一步。

**逐批验活**（2026-10-15 gold 维护单 1924 事故后加）：每批一过「启动服务器」（到测试 / 放服 / 结束），就对该批每个
service 查 Loki 最近一条 `Server Start Success` / `Server Start Failed`。最近一条是 Failed → 立即停盘并打印失败清单与
`interrupt --reason ... --apply` 止损命令（工具不自动中断）；两条都没有 → 等 120s 后查对端旁证，仍没有则只告警不停（Loki 采集会迟到）。

**收尾验活**（`run` 收尾、`round verify-phase`、`interrupt` 门禁共用 `pipeline.verify_detail`）：

| 最近一条锚点 | 结论 |
|---|---|
| `Server Start Success` | ✔ |
| `Server Start Failed` | ✗，一律失败，不看旁证 |
| 都没有 | 每 15s 重查，最多 120s（`interrupt` 门禁不等）；仍没有 → Play/Map 查同服对端的 `OnServiceUp … ServiceID: <sid>`，有即 ✔（标「佐证」），否则 ✗（附 kadmin 状态，供 `--accept-missing` 判断）。KvkMap / Center 没有对端，不适用 |
| Loki 查不了（报错 / 熔断） | 不等宽限；kadmin 该 service Run 且部署时刻晚于本单停服 → ✔（标「kadmin 佐证，仅容器层」，Loki 恢复后 `audit --loki` 复核），否则 ✗。**Loki 正常但无锚点时不认 kadmin；`interrupt` 门禁任何时候都不认 kadmin** |

> 2026-10-15 gold 恢复单 1927：收尾在全批 END 后立即查，2301 判 ✗；它 17:30:45 的 `Server Start Success` 事后用同一条查询能查到，
> 2300 同一秒打了 `OnServiceUp … ServiceID: 2301`。是**采集迟到**，不是丢行。

宽限和旁证都过不了、但人确认服已起时：`round verify-phase --env <env> --accept-missing <sid,...> --note '<佐证>'`。
`--note` 必填；执行时先重查，只对仍是 missing 的 service 生效（Start Failed / 已 ok / Loki 查询失败一律拒绝）；
记入 `_force_log`，并在该阶段写 `verified_note`。
（逐批验活的来由：2026-10-15 gold 1924 坏镜像让 36 服起服失败，iGame `autoException=0` 全程不报，旧版只在全批 END 后验活，失败延续了 5 批。）

| 常用参数 | 说明 |
|---|---|
| `--tag` | 镜像 tag（`dev` / `master`） |
| `--stop-in` | 几分钟后开始停服，默认 4 |
| `--maintain-min` | 每批维护时长，默认 **2**。**到点即放开登录**（X3 按 `maintainEndTime` 拦，平台延后不会重发） |
| `--interval` | 批次间隔分钟，默认 0 |
| `--batch-limit` | 每批 service 数上限（1~500），不给取平台默认值 |
| `--countdown 5,3,1` | 停服前倒计时档位，空 = 不开 |
| `--force-update` | 强更：所有批次最后统一放服。跨大版本 / 协议不兼容必选 |
| `--warmup auto\|on\|off` / `--warmup-wait` | 提交前镜像预热，默认 auto（dev 关、beta / gold 开），最多等 10 分钟；失败只告警不拦，见「镜像预热」 |
| `--total-timeout` | 盯盘总超时秒数。不给 = 最后一批放服时刻 − 现在 + 30 分钟（批次串行，全量批数多时 1 小时不够）；dry-run 会打印 |
| `--force --force-reason "…"` | 越过轮次类流程门禁（前序 / 观察窗 / 阶段服范围）与构建门禁并留痕；gold 发单锁（锁上时）、tag 不一致、六步全 END 待验活不认 |

`--cover-min` / `--clear-zombie` 依赖项目组实现对应 gs 接口，未确认前别开。`run` 固定关闭备份库、更新库、
聊天广播（`build_payload` 写死 `backupDb: 0` / `updateDb: 0`），gold 见下方检查清单。其余参数见 `--help`。

## 镜像预热（beta / gold 的 `run --apply` 默认做）

对应网页「需要更新的服务器版本」旁的「镜像预热」按钮：提交前让各宿主机先把新镜像拉到本地，这样「启动服务器」那步不用现拉。
`run --apply` 在**构建 / 分析门禁之后、排时刻表之前**自动做：主机 = 所选 service 的 `hostName` 去重 → 发起预热 → 每 10 秒查一次进度，
到 `END_WARM_UP` 或 `--warmup-wait`（默认 10 分钟）为止 → 按预热结束的时刻重排时刻表 → 维护单带上 `warmUpId`。`auto` 的每个阶段都走这一步。

- **顺序为什么要这样**：`master` 是覆盖式 tag，在门禁确认构建之前预热，主机缓存里可能是旧镜像；预热要等几分钟，先排时刻表的话首批停服时刻会被吃掉。
- **不拦部署**：预热不是网页必填项。没有主机名就跳过；发起失败时不带 `warmUpId`；超时或部分主机失败时告警，仍带 `warmUpId` 继续（网页上预热进行中也能提交）。
  例外：超时时仍是 0 进度、又没有运维链接，判为疑似卡住，**不带** `warmUpId`（平台怎么用这个 id 还没确认，不把卡死的记录带进维护单）。
  这几种情况下，没预热到的主机都在启动时现拉镜像，只是更慢。轮询进度失败时打出第一次的失败原因，超时告警里带失败次数，用来区分「平台没回」和「预热慢」。
  每次 run 都把结果（含跳过原因）写进 `state` 的 `warmup` 键。
- **发起失败也可能留下记录**：平台先落记录再调运维，所以 POST 失败后会留一条永远停在 `WARMING_UP`、没有运维链接、进度为 0 的记录。
  dry-run 会列出同 tag 进行中的预热，并把这种超过 1 小时的记录标成疑似僵尸，不受它影响。
- **dev 默认不预热**（2026-11-17 实测）：dev 后端转发运维 `/api/rpc_proxy/system` 返回 404，接口回 500；dev 上 402 个 service 有 393 个没有 `hostName`（跑在个人机上）。
  每次发起都会在平台多留一条僵尸记录，同事在网页上点预热时会被「已存在进行中的预热任务」挡一下，所以 `--warmup auto`（默认）在 dev 上等于 off；要在 dev 上试就显式 `--warmup on`。
  gold 成功路径 2026-11-19 已实测通过（见「待确认」）。
- `--warmup off` 关闭；`auto` 也接受 `--warmup`，并原样传给每个阶段的 run。`recover`（拉起已下线的服）不预热。接口与字段见 `references/maintain-api.md` §四 #9。

## 镜像构建冻结（`--tag master` 必做）

kadmin 工作流 `Dockerfile-构建服务器镜像-Release` 在 master / master_bugfix 推送时自动构建，并覆盖 `master` tag。
依据、接口、待实测项见 `references/build-freeze.md`。工作流在 Kadmin **Inner**（部署 Gold 也选 Inner），
凭据分工与 401 / 403 排查见 `references/env-setup.md`「Kadmin 登录、令牌与权限」。

```bash
python deploy_cli.py build status --env gold                 # 只读：开关状态、在途/排队构建、最近的 master 构建、master 导表、本地冻结记录
python deploy_cli.py build freeze --env gold                 # dry-run
python deploy_cli.py build freeze --env gold --apply         # 等 master 导表结束 → 关自动触发 → 等在途构建结束 → 判最后一个 master 构建
python deploy_cli.py build thaw   --env gold --apply         # 放弃本次部署时手动恢复（正常完成会自动恢复）
```

**agent 照此走：**

1. 先跑 `build status`，把在途或排队的构建、在跑的 master 导表（Jenkins `X3导配置`）报给人；再按「dry-run → 人确认 → `--apply`」跑 `freeze`。关掉自动触发会让全组推送都不再出镜像，所以要人点头。
   `freeze --apply` 关开关前会先等 master 导表结束：导表把配置产物推回 master，开关先关的话这次推送被拦，镜像只有代码、没有配套配置。导表推了新 HEAD 时，还会等 kadmin 出现这个 HEAD 的构建再关开关。
   **导表要不要等，在跑 `--apply` 之前问人，并用 `--export-wait yes|no` 显式传**（传了就不读 stdin；不传时终端里问 10 秒、后台没人答都按等）。freeze 在关开关前查导表：
   第一次看到导表时按 `--export-wait` 决定等不等，查完才开始的导表会被关掉的开关拦住（冻结确认后 `build status` 再看一眼）；排队项带 `branch` 时只等本分支的（jolt 2026-10-30 起），没有 `branch` 的（手工触发 / 旧版 jolt）最多等 5 分钟即放行并告警。选不等时把「本次构建不含该导表」的告警转告用户。
   **执行时长**：等导表最多 40 分钟，之后还要等在途构建（最多 30 分钟）。前台调用最多 `timeout: 600000`（10 分钟），只够覆盖没有导表、在途构建也很快的情况；`build status` 显示有导表或在途构建时，**必须用结束时能唤醒会话的后台方式运行**（见 `references/harness-run.md`），否则会被超时杀掉。被杀时开关不一定没动，所以要先跑 `build status` 看现状再决定重跑，不要以为是卡住了。
   退出码 3 表示「还在等（导表或在途构建），超时了」：导表超时时开关没动，在途构建超时时开关保持关闭；这两种情况都是重跑同一条命令接着等。
   输出出现「⚠⚠ 导表推了 … 本次确认的构建可能不含该配置」：原样转告用户，用 `build status` 核对确认的 commit，由人决定是否 `thaw` 后重来。
   查导表走 jolt；jolt 不通时 exit 4。**不要自己去直连 Jenkins**，把提示原样转告用户；用户在 Jenkins 页面确认 `X3导配置` 没有 master 在跑或排队后，才可加 `--force --force-reason`。
2. `freeze` 退出码 2，且输出「最后一个 master 构建没有成功，部署中断」：**部署到此为止**。把失败的构建号、commit 和提示原样告诉用户。工具已经恢复了自动触发，修复提交会自己出新镜像。
3. `freeze` 成功：报告确认的构建号和 commit，然后**问用户**要不要分析这次构建所含提交的可靠性（`C_prev..C_new`，做法见 `references/build-freeze.md`「提交可靠性分析」）。用户同意就做，分析完把结论交给人，由人决定发不发；用户不要就直接进入发单流程。
4. 输出里出现「⚠⚠ 需要操作人手工关闭/打开构建自动触发」：工具没开关成功（token 缺失或过期、权限不足等）。**原样转告用户**，用户在 kadmin 页面拨完开关后重跑同一条命令。不要换别的方式去登录 kadmin（不依赖 wmux / MCP），token 用 hotfix 的 `refresh-kadmin-token` 续。
5. 之后 `run` / `recover` 的 dry-run 会打印构建门禁结果；`--apply` 时如果自动触发被人重新打开、冻结后又有构建在跑、或者 master 已不是确认的那次构建，就 exit 4。盯盘期间（开盘、每批进入停服）和 `run --resume` 入口会再复核，不过只大声告警、不中断，看到告警立刻 `build status`，由人决定要不要在窗口内 interrupt。dry-run 时 kadmin 不通只告警，`--apply` 时硬拦。`round attach` 登记 tag=master 的网页单也走同一门禁；**网页发单本身工具拦不住**，attach 只能事后发现，所以 gold 网页发单前人要先看 `build status`。
6. 恢复时机：单张 `run` 收尾验活通过即恢复；有轮次时等**六步收尾（done）**才恢复，阶段之间一直冻结。部署中断（`run` exit 2）或 `round abort` 时不会自动恢复，只打印提醒，由人决定 `build thaw`（要出修复镜像也得先 thaw）。
7. **恢复后补构建**：冻结期间推到 master / master_bugfix 的提交被拦了，打开开关也不会补出镜像。工具在关开关前记下这两个分支的远端 HEAD，恢复时比对：变了的分支补触发一次构建；取不到 HEAD（`git ls-remote` 失败）就无条件补一次 master。补触发失败会打印「⚠⚠ 需要操作人手工触发构建」，同样**原样转告用户**。这时开关已开，冻结记录保留，排除原因后重跑 `build thaw --apply` 只补构建；补完之前 `build freeze` 会拒绝。

## gold 上线前检查清单

| # | 检查 | 命令 / 动作 |
|---|---|---|
| 1 | gold 凭据单独取、走外网网关 `webgw-cn.tap4fun.com`（dev/beta token 打 gold 一律 401） | `check-env --env gold` |
| 2 | gameId 是 1090 还是 1133：看返回的服号是不是 X3 的；不对用 `.env` 的 `X3_IGAME_GAMEID` 覆盖 | `servers --env gold` |
| 3 | **备份库**：工具发的单固定不备份、不更新库（`backupDb: 0` / `updateDb: 0`）。已确认（用户 2026-10-15）：gold 发版不需要备份库，网页发单同样不勾 | 无需动作 |
| 4 | 批数与时长：全量批次串行，盯盘超时按时刻表推算 | `run --env gold --tag master --servers <全量服>`（dry-run） |
| 5 | 没有别人在跑 | `current --env gold` |
| 5b | master 构建已冻结，最后一个构建成功，已问过要不要分析提交 | `build freeze --env gold --apply`（见上节） |
| 5c | 部署前分析做过且分析的就是冻结的构建；结论与停服原因给人看过（`auto` 会自己做，dry-run 先看已有结论） | `analyze --env gold`；`state --env gold` 看「改动分析」 |
| 5d | Sheets 登记通道可用（本机要有 DLC 的 Google OAuth）。**不通过时不能记待补了事**：启动加 `--record off`，由 agent 用浏览器写「X3_服务器部署」页签，开始写「执行中」、收尾覆盖成「成功」，做法见 `references/closed-loop.md`「没有凭据：浏览器写表」 | `python ../../x3-svr-hotfix/scripts/record-release.py --check` |
| 6 | 发单方式三选一：**默认 `auto --apply`（见下节）**；工具 `run --apply`（锁已放开）；或网页发单（**提交那一刻无构建门禁**，发前先 `build status`）→ `round attach --id <单号>` 登记（tag=master 补查构建门禁） → `process` 盯 → END 后 `round verify-phase` 验活 | 见下方六步示例 |

## X3 六步 round（跨维护单编排）

平台只按 `db_cluster` + `classify_key` 自动分批，**不做** X3 的灰度和类型顺序。六步 = **六张独立维护单串行**，
每张到 `END` 才能发下一张。依据与澄清记录见 `references/x3-deploy-order.md`。

```
① kvkmap-1 → ② kvkmap-2 → ③ center → ④ canary(验证服)
     → 等 ≥5 分钟 + 验证服报错检查 ──────────→ ⑤ full(跳过验证服、导量服)
     → 切导量(抬次导量服权重) + 等 ≥30 分钟 ──→ ⑥ flow(原导量服) → 恢复导量权重
```

### 默认：`auto` 一条命令跑完六步

```bash
python deploy_cli.py auto --env gold                     # 只读：打印启动选项（默认值）+ 六步计划 + 计划核对结果
python deploy_cli.py auto --env gold --apply             # 后台运行（能唤醒会话的方式，见 references/harness-run.md），全程约 1.5~3 小时
python deploy_cli.py auto --env gold --apply             # 暂停后处理完，同一条命令从断点续跑
```

**agent 照此走**：

1. 跑 `auto --env gold`（dry-run），把选项表、六步计划和「计划核对」结果**一次**给人看。要改的项问齐，用参数指定
   （`--canary` / `--flow-server` / `--switch-target` / `--switch-rate` / `--maintain-min` / `--countdown` / `--base` / `--notify` …）。
   默认值：验证服 = 游戏服数量 2/3 处；导量服 = 最大服号（须是 iGame 权重最高的导量中服，否则核对不通过）；
   切导量目标 = 导量中、除导量服外服号最大的（次新服，与历次运营操作一致）；目标权重 = 导量中最高权重 + 1000（封顶 9999）。
1b. dry-run 末尾的「启动前自检」一并给人看：iGame token 过期时间 + 实调、Loki、kadmin token、jolt、x3-project 工程、钉钉通道、Sheets 授权。
   `--apply` 时任一项不通过即拒绝启动（exit 4，可 force 留痕）；钉钉通道可以用 `--notify off` 关掉再启动。
   Sheets 不通过（本机缺 `credentials.json`）时，同样加 `--record off` 启动，免得每个收口点都报失败；但**登记不能省**，由 agent 用浏览器写表（见 5d）。
   启动选项「注册失联检查计划任务」会在执行机上建 Windows 计划任务（结束即删），**要人在这一步点头**；不要就 `--watchdog-task n`。
2. 人说「发」后原样加 `--apply`，后台运行。人在终端自己跑时有 30 秒读秒：输入「编号=值」改，回车 / 超时按当前值开始。
3. 之后不等人：冻结构建（未冻结时，按启动选择等不等导表）→ 改动分析（结论不是「需停服」时停，除非启动时选了继续）→
   开轮次 → 逐阶段发单盯盘验活 → 验证服放服满 5 分钟后报错与停服前基线对比，无新增 / 激增即放行 → full →
   切导量（`PUT /flow/server/{id}/serverRate`，改完回读）→ 沉降 30 分钟 → flow → 验活通过即恢复原权重 → 收尾（监控、通知、Sheets）。
4. **暂停**（exit 非 0，钉钉「停服部署自动推进已暂停」）原样转告人：停在哪、原因、续跑命令。常见：验证服有新增 error（人看过确认无关后
   `verify --env gold --mark-ok --accept-errors` 再续跑）、导量现状与计划不符（有人在网页先调了权重，核对后续跑或 abort）、
   起服失败 / 门禁拒绝（同手动流程处置）。`round abort` 时若已切导量未恢复，会打印要改回的服与权重。
5. 恢复导量失败（含 401、网络失败）不会让部署失败，但会大声告警、发钉钉并在轮次记 `restore_error`：请人到 iGame 导量管理改回，
   或排除原因后 `auto --env gold --restore-flow --apply`（轮次已 done 也能补）。有未恢复的导量时，新一轮 `auto` 会拒绝启动。
   `--force` 只越过启动时的计划核对；切导量那一刻仍按 iGame 实况核对（导量服是不是权重最高等），不符即暂停，防止切错。
6. **兜底**：未预期异常先发「停服部署自动推进异常退出」再退出；盯盘取不到维护单（401 / 网络）持续 5 分钟发一次告警；
   进程被杀 / 会话结束时，计划任务每 5 分钟跑 `watchdog --env gold --apply`，心跳断档超过 5 分钟发「自动部署失联」
   （已切导量未恢复会写明要改回的服与权重）。机器关机 / 休眠时这层也停，兜不住。
7. **回报**：进程结束（完成、暂停或异常退出）时主动把 `round status --env gold` 和日志末段（维护单完成 / 恢复导量回读 /
   监控结论）回贴给调用方，不等用户追问；钉钉发了不算回报过。监控 CHECK 时原样列出命中项，写明「工具不处置，交人判断」。
   当前 harness 做不到结束唤醒时，启动时就说清「结果以钉钉为准，不再自动回报」。见 `references/harness-run.md`。

### 手动逐步（auto 不适用时，如网页发单）

```bash
python deploy_cli.py build freeze --env gold --apply           # 先冻结构建，六步收尾（done）时自动恢复
python deploy_cli.py round start --env gold --tag master
python deploy_cli.py split-kvkmap --env gold                   # KvkMapService 按 id 对半分两批
python deploy_cli.py pick-canary  --env gold                   # 验证服 + 导量服
python deploy_cli.py round set-servers --env gold --canary 2600 --flow-server 3900
python deploy_cli.py round status --env gold                   # 六步进度（每张单是否 END 实时问 iGame、是否验活）+ 下一步能不能跑
#  每步（二选一）：
#   a) run --tag master --servers auto --apply   ← 有轮次时 run 自动就是下一阶段，auto 按阶段算服号（full = 业务服 − 验证服 − 导量服），提交即登记
#      ⚠ GOLD_WRITE_LOCKED 为 True 时 gold 上 a) 被拦（run --apply / --resume --apply），用 b)
#   b) iGame 网页发单后：
python deploy_cli.py round attach --env gold --id <单号>          # 校验服范围 / tag / 前序门禁，只打印
python deploy_cli.py round attach --env gold --id <单号> --apply  # 登记为下一阶段（只写本地，不碰 iGame）
python deploy_cli.py process --env gold --id <单号>               # 盯到全批 END
python deploy_cli.py round verify-phase --env gold              # 已 END 的阶段逐 service 查 Server Start Success，通过即记 verified；让本轮收尾时会跑约 30 分钟监控，要后台跑（或 --observe 0 再单独 observe）
python deploy_cli.py verify --env gold --mark-ok               # canary 后；窗口自动取 canary 单停服时刻起；有 error 需加 --accept-errors 表示已人工逐条看过
python deploy_cli.py round flow-switched --env gold            # 运营在 iGame 切完导量后（auto 自动切，不用这条）
python deploy_cli.py round abort --env gold --reason "..."     # 中途放弃这一轮（只改本地记录，不动 iGame）
python deploy_cli.py round history --env gold
```

`run` 发单前（`round attach` 登记前同样）查：前序阶段的单全批 END **且 Loki 收尾验活通过**（铁律 1，只有 END 不放行）、
验证服放服后满 5 分钟、日志已标 OK、已切导量、30 分钟沉降，以及 **`--servers` 属于本阶段**：kvkmap-1/2 全是 KvkMapService、
center 全是 CenterService、canary / flow 恰好是 `set-servers` 登记的那个服（play+map 一对，未登记即拒）、full 不含验证服和导量服。
任一不满足 exit 4。六步全 END 但有阶段没验活时本轮不收尾，`round verify-phase` 补齐后自动 done。
**升级前就在进行的轮次**：老代码跑完的阶段没有验活记录，下一阶段会被拦——先跑一次 `round verify-phase` 补齐（只查 Loki，不受 gold 发单锁影响）。
`round attach` 还要求维护单首批停服晚于轮次开始和前序阶段放服（gold tag 恒为 master，靠 tag 区分不了新旧单）。
**一个 env 同时只做一件事**：有进行中的轮次时，`run` 就是它的下一阶段，不需要也不能指定；dry-run 会打印「本单 = 轮次 X 的阶段 Y」，人确认后再 `--apply`。tag 与本轮不一致直接拒绝。要在这个 env 发与本轮无关的单，先 `round abort --reason`（已跑完的阶段进历史，不能续）。这和平台「一个项目组同一时段只能一起维护」是同一条约束。
**验证服日志放行默认走 `verify --mark-ok`**（机器查锚点，列 error 给人看）。`round log-ok --note` 是绕过它的人工旁路，只在 Loki 不可用或人已逐条看过日志时用，`--note` 必填留痕；工具拒绝时打印了这条命令也不代表可以直接用。
本地只存 iGame 没有的信息：轮次生命周期（active / done / aborted）、阶段 ↔ 维护单 id、验证服与导量服、
各阶段验活通过时间、日志人工判定时间、切导量时间。每张单的进度一律实时问 iGame。六步全 END 且全部验活通过自动收尾为 done。

**服号口径**（项目组 2026-09-23 / 09-24 确认）：

- 一个服 = 两个 service，连号：偶数 N = PlayService，N+1 = MapService。`/maintain/servers` 是 **service 粒度**，
  所有计算必须先归并成服，否则数量翻倍、2/3 落到 map 半边、分批把一对拆开。
- 验证服 = 业务服数量的 2/3 位置那个服；导量服 = 排除 9998 后的最大服号。
- `9998`(play) + `9999`(map) 是审核服：不参与计算，但可以部署、随时可能被部署。
- kvkmap 分两批 = KvkMapService 按 id 对半切，奇数时第 1 批多一个。KvkMap 不参与 play/map 配对（beta 实测 900/930/950 全偶数但没有 901/931/951），不归并成服。
- 每个服内部先 map 后 play（2600 这个服先部 2601 再部 2600），由 payload 的 `serverTypeNameOrder` 保证。

**verify 判据**（2026-09-23 beta 实测标定；锚点原文是 `******** Server Stop Success ********` /
`******** Server Start Success ********`，LogQL `|=` 大小写敏感）：

| 判据 | 性质 | 要求 |
|---|---|---|
| 重启锚点 | **硬**（机器判定） | play 和 map 两侧都有 Stop Success → Start Success，且停早于起；缺一拒绝 `--mark-ok`。`--mark-ok` 时窗口取 canary 单首批停服前 60s 至今，锚点早于停服时刻（别的重启）同样拒绝 |
| error 日志 | **软**（人判定） | play+map 两侧一起扫，按 service + 内容聚类列出，不自动判失败。beta 24h 有 500+ 条历史噪声，「0 条」达不到，看本次新增 |

## 收尾复盘

一次部署结束（单张 `run` 收尾、轮次 done / abort、`freeze` exit 2、`interrupt` 之后）做一次，轮次的阶段之间不做。
先跑 `state --env <env>` 看「人工放行」块，再对照会话里的盯盘异常、处置命令和返工点：
**有信号才出沉淀候选清单；全程顺利就在结题汇报里写一句「本轮无沉淀候选」**，不要凑数。
另外检查本轮是否证实或证伪了文档里的未定断言（「待确认」表、铁律 6 彩排状态、`build-freeze.md` 待实测）。
信号清单、候选写法、写到哪儿见 `references/retro.md`。候选只交用户拍板，不影响本轮结题。

## 只读与排障

`check-env` · `state` · `servers` · `server-groups` · `current` · `history` · `show --id` · `process --id` · `verify` · `build status`
· `analyze`（只写本地 state）· `observe`（不加 `--apply` 不发群）· `notice` / `record`（列通知 / 登记记录）· `auto`（不加 `--apply` 只读）· `watchdog`（不加 `--apply` 不发群）· `audit`（kadmin + 可选 Loki）· `show --brief / --json`
—— 三套环境可用，零风险。`process` 回答「这批部署到哪一步了」，此前只能人刷网页。
会话断了 / `run` 异常退出 / 旧轮次没跑部署后监控：`observe --env <env> --mid <单号,...> --apply`（不依赖部署记录）。
通知没发出：`state` 显示待补 → `notice --env <env> --resend --apply`；Sheets 没写成 → `record --env <env> --resend --apply`。会话断了没跑完监控：`observe --env <env> --apply`。

卡住 / 部分成功的处置见 `references/stuck-and-recovery.md`。正确动作是页面「继续 / 重试」，工具端没有 `next`。

按需的写命令均先 dry-run：`serving-time`（改预计放服时间，会再踢一次人）、`interrupt`（中断维护单，不回滚，**`--reason` 必填**，
iGame 不带会报 500）、`recover`（拉起已从可维护列表消失的下线服，见 `references/stuck-and-recovery.md` §八）。
**`interrupt` 有窗口门禁**：当前批次只有在**停服之前**（未开始 / 广播 / 保护罩）或**启服成功之后**（iGame 已过「启动服务器」且 Loki 逐 service 有 `Server Start Success`）才放行；启服后中断要验**本单所有已启服批次**（不只当前批次，各按自己的停服时刻），且不能有别的批次停在停服→启服之间；停服到启服之间拒绝，那段卡住的正确动作是页面「继续 / 重试」。`--force --force-reason` 可越过并留痕。

改门禁相关代码或 `warmup.py` 后必须跑 `python scripts/test_gate.py`（网络全 mock，预热用例在 W 节）；改 `analyze.py` / `notice.py` / `observe.py` 或收尾接线后
再跑 `python scripts/test_closed_loop.py`；改 `auto.py` / `record.py` 再跑 `python scripts/test_auto.py`。三者都把 iGame / Loki / 钉钉 / Sheets 全 mock：
钉钉、Loki 漏 mock 直接抛错；Sheets 的 `put()` 会吞异常，所以测试里必须把 `record._write` 换成收集型假实现，不能指望抛错桩拦住真实写入。

## 待确认

| 项 | 怎么定 |
|---|---|
| gameId **1090** 还是 1133 | `servers --env gold` 看服号是不是 X3 的。本仓在跑脚本与 Loki org 都是 1090，默认取 1090，`.env` `X3_IGAME_GAMEID` 可覆盖 |
| 保护罩 / 清僵尸 X3 是否实现 | gs 仓 grep `/ark/maintain/start_cover`、`clear_zombie_player` 路由注册。没实现不能勾 |
| 「自定义参数」X3 填什么 | Kadmin 启动参数，待项目组确认 |
| 备份库 / 更新库固定关闭是否符合 gold 发版要求 | **已确认**（用户 2026-10-15）：gold 发版不需要备份库，`backupDb` / `updateDb` 保持 0，不加参数 |
| CenterService 单/多台、全量内部间隔、error 噪声白名单、kvkmap 真实 `type_name` | 见 `x3-deploy-order.md` 末表 |
| 镜像预热：维护单带 `warmUpId` 后平台怎么用它 | 预热成功路径 gold 已实测通过（2026-11-19 `auto`，轮次 20261119-1336）：六个阶段各发起一次（id 898–903），全部到 `END_WARM_UP`，全量那批 34/34，其余各批 1/1～3/3，无失败、无超时；说明 gold `hostName` 够用，运维端也接受 `serverIds` 传字符串。仍看不出平台拿 `warmUpId` 做什么，要看维护单详情或问 iGame。beta 尚未实测 |
| 部署后监控判据 | 见 `closed-loop.md`「待确认」(切导量 2026-11-05 gold 首次真实执行通过,见该文「切导量」) |
| 审核服 9998/9999 在不在六步里部署 | 现状:不属于任何阶段(full = 业务服 − 验证服 − 导量服,不含 9998),每轮结束仍是旧镜像(2026-10-29 结束后 `334acc9dcfe6`)。要部署的话放哪一步由项目组定 |
| kadmin 单独拉起失败的服后,平台会不会自己往下走 | 下次个别服失败时实测;可行则列为首选处置(见 `stuck-and-recovery.md` §七) |

## 与相邻 skill 的边界

| 想做的事 | 用 |
|---|---|
| 配置改值 / Hotfix 代码生效（不停服） | `x3-svr-hotfix` |
| 构建服务器镜像 | kadmin 工作流，见 `x3-svr-hotfix` 的 `build-info` |
| 放服后业务验活 / 查错误日志 | `server/x3-logcli` |
| GM 指令 / 活动 / 邮件 / 客户端 DLC | `qa/test-env-prepare-x3` · `gd/igame-auto-deploy` · `gd/igame-mail-sender` · `qa/x3-dlc-update` |

本 skill 只做「停服维护部署窗口」这一段。

## 参考

- `references/env-setup.md` — 凭据、网关差异、状态文件
- `references/maintain-api.md` — 生命周期、状态枚举、19 字段 ↔ payload 键、接口清单
- `references/x3-deploy-order.md` — 六步依据、服号配对、日志锚点标定过程
- `references/stuck-and-recovery.md` — 2026-09-23 卡住现场与处置；2026-10-15 gold 1924 起服失败事故与 `recover` 恢复路径
- `references/build-freeze.md` — 镜像构建冻结：kadmin 接口与实测、开关失败时的人工处置、提交可靠性分析做法
- `references/retro.md` — 收尾复盘：要不要出候选的信号、候选写法、写到哪儿
- `references/harness-run.md` — 长任务（`auto` / `run --apply`）在各 harness 的后台跑法、结束回报契约
- `references/closed-loop.md` — 部署闭环：分析判据与 base 取法、通知时点与内容、监控判据、切导量机制与接口、Sheets 登记、DLC 自动验证机制参考、待确认
- `scripts/`：`deploy_cli.py` 入口与底座 · `pipeline.py` run / recover · `rounds.py` 六步轮次与服号归并 · `verify.py` 日志验活 · `build_gate.py` 构建冻结与门禁 · `warmup.py` 镜像预热
  · `analyze.py` 部署前分析 · `notice.py` 钉钉通知 · `observe.py` 部署后监控与收尾 · `record.py` Sheets 登记 · `auto.py` 六步自动推进与切导量
  · `test_gate.py` 门禁单测 · `test_closed_loop.py` 闭环单测 · `test_auto.py` 自动推进与登记单测
