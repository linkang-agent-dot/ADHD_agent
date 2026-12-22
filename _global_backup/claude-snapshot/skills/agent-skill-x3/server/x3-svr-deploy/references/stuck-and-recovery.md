# 卡住与故障处置

> 所属 skill：`server/x3-svr-deploy`，主文件见 `../SKILL.md`。
> **本文全部来自 2026-09-23 beta 首次真实部署（维护单 658 / 服 330·331）的实跑。**
> 那次就卡住了：330 起来了、331 没起，最后靠人工在 iGame 页面恢复。

## 一、先纠正一个模型错误

`POST /maintain/batch/next` **不是「点下一步推进」**，而是**触发某一步开始执行**。

网页手动模式的真实交互（项目组确认）：

```
点击执行 → 该步开始跑 → 执行中界面上只剩「中断」
                      → 卡住了才出现「继续 / 重试」按钮
```

**没有「下一步」按钮。** 所以：

| 情形 | 行为 |
|---|---|
| 步骤空闲 → 调 next | 触发执行，生效 |
| **步骤执行中 → 再调 next** | **被静默忽略**：回执照样 `success=True`，但操作日志不登记、状态不变 |
| 卡住了 | 正确动作是「继续」，**不是再调一次 next** |

实测：连调 3 次 `next(nextStatus=6)`，只有第 1 次真触发了启动，后 2 次完全无效果，
`/maintain/{id}/process` 的操作日志里一条都没多。

## 二、这次卡住的完整现场

| 时刻 | 事件 |
|---|---|
| 17:45:44 | `submit` → 维护单 658 创建（操作日志 status=1） |
| 17:49:41 | `next(nextStatus=4)` 触发停服 → **330/331 都确认停了**（`Server Stop Success`） |
| 17:49:52 | 操作日志登记 status=6 |
| 17:52:22 | `next(nextStatus=6)` 触发启动 |
| 17:52:34 | **330 起来了**（`Server Start Success`） |
| — | **331 没起，且此后无任何日志** |
| 17:56 / 17:57 | 又调了 2 次 next → 回执 success，**毫无效果** |
| ~18:00 | 人工在 iGame 页面恢复，331 起回来 |

**接口侧完全看不出出过事**：`autoException=0`、`autoExceptionDetail=null`、
`executeId=null`、`executePass=null`。批次状态一直停在 `4 停服`。

## 三、能发现它，靠的是两边对不上

```
iGame 说：批次还在「停服」，没推进
Loki 说：330 已经 Server Start Success 了，331 一条日志都没有
```

**单看任何一边都发现不了。** iGame 的批次状态只有一个值，反映不出「部分成功」；
Loki 不知道维护流程走到哪。

⇒ 这就是本 skill 存在的核心价值：**iGame 状态 × Loki 逐 service 验活，交叉比对。**

## 四、线上（gold）出这问题会放大成什么

1. **一批不是 2 个 service，是几十个。** "部分成功"意味着一半玩家能进、一半不能，
   而 iGame 只显示一个批次状态。
2. **全项目组串行锁**：卡住的单不走到 `END`，**别人的维护也发不了**，包括紧急修复。
3. **中断维护不回滚**（官方文档原话）：中断后停了的服不会自己起来，得人工收拾。
4. **手动恢复 ≠ 状态同步**：人工把容器起回来了，iGame 的维护单**仍然挂着**，
   还占着串行锁 —— 这次 658 就是这样。

## 五、处置路径

### 平台自带

| 路径 | 说明 |
|---|---|
| **自动模式的钉钉告警** | 「异常信息通过钉钉消息进行通知」并 @全体。**手动模式没有这个** |
| 「继续 / 重试」按钮 | 卡住后出现。疑似 `PUT /maintain/clear/autoException` ⚠ **未验证** |
| 「中断维护」 | 兜底。不回滚，之后人工起服。**工具端 `interrupt` 只在停服之前或启服成功之后放行**，停服→启服之间拒绝（可 force 留痕） |
| **kadmin** | 容器起停的真正执行者。真要救服走这里 |

⚠️ **`api-kadmin-beta.tap4fun.com` 在本机 DNS 解析不了**（curl 错误 6），
这次想查容器状态都查不到。**救火时才发现这条路不通就晚了** ——
`check-env` 应当把 kadmin 连通性也纳入检查（**尚未实现**）。

### 已采纳：只用自动模式

手动模式卡住了**没有任何人知道**（这次靠轮询才发现）；而 13 条历史维护单 `autoProcess` 全是 1，
团队本来就用自动模式，且有钉钉异常通知 @全体这层安全网。
⇒ pipeline 固定提交自动单、只做旁路监控，不驱动手动状态机。

## 六、固化进工具的判据

1. **工具端没有 `next`。** 只发自动单，由平台按时刻表推进；工具只做只读盯盘 + 逐 service 验活。
   2026-09-23 那个连调 3 次的坑就是它造成的，`test_gate.py` 断言 pipeline 对 `batch/next` 零调用。

2. **END 后逐 service 验活**，不只信 iGame：
   - 停服后：每个 service 都要有 `Server Stop Success`
   - 启动后：每个 service 都要有 `Server Start Success`
   - **按 service 逐个查** —— "部分成功"只有这样才抓得到

3. **`verify` 对一个服自动查两个 id**（play N + map N+1），任一缺锚点即报；error 扫描同样覆盖两侧。

4. **验活结果进轮次。** 轮次内的单验活通过才写该阶段 `verified_ok_ts`，下一阶段门禁据此放行（只有 END 不够）。
   收尾验活带 120s 宽限重查和 Play/Map 对端 `OnServiceUp` 旁证（Start Failed 一律失败）；都过不了、人确认已起时用
   `round verify-phase --accept-missing <sid> --note '<佐证>'`（只对仍 missing 的生效，留痕）。
   `run` 收尾验活失败 exit 2 后，服恢复了用 `run --resume <mid> --apply` 重跑，或（已 END、网页发的单 / gold 锁上时）
   `round verify-phase` 只补 Loki 验活。

5. **逐批验活**（2026-10-15 gold 1924 后加，见 §八）：盯盘时每批一过「启动服务器」就查 Loki 最近一条
   `Server Start Success|Failed`，Failed 立即停盘，不等全批 END。

## 七、还没查清的 → 2026-10-29 gold 拿到了页面报错原文

**331 当时为什么没起来？** 当时接口侧看不出来。2026-10-29 gold 轮次 20261029-1447 卡了三次，`autoExceptionDetail` 原文如下：

| 维护单 / 批 | 服 | 宿主机 | `autoExceptionDetail` 原文 |
|---|---|---|---|
| 1956 / 第 9 批 12042 | 2571 | gs024 | `create container: Post "http://%2Fvar%2Frun%2Fdocker.sock/v1.43/containers/create?name=default_MapService_2570": context deadline exceeded (Client.Timeout exceeded while awaiting headers)` |
| 1956 / 第 14 批 12047 | 2161 | gs017 | `start container(default_MapService_2160), Error response from daemon: http client do timeout` |
| 1957 / flow | 3040/3041 | gs004 | `更新镜像失败: 拉取后确认本地镜像失败: Error response from daemon: http client do timeout` |

- 三台不同宿主机(共 34 台),都在批量部署高峰,像共享依赖(镜像仓库 / dockerd 负载)问题,不像单机故障。
- **两套命名别混**:宿主机 Docker 容器名里 Map 用 Play 服号(`default_MapService_2570` 是 serverId 2571);
  kadmin 应用名用 service 自己的 id(`default_MapService_2571`,2026-10-29 实查)。`audit` / 验活走 kadmin 应用名。
- `autoExceptionDetail` 异常恢复后**不清空**(1956 结束后还留着 2160 那条),读时必须配合 `autoException` 判断(盯盘已如此)。
- 现象:批次卡在「停服」不进「启动服务器」,`autoException=0` 可持续 30 分钟(第 9 批 15:45:42 进停服,16:16:05 平台才报);
  同批其余 service 早已 `Server Start Success`。旧盯盘的逐批验活要「过了启动服务器」才触发,这段完全无告警。
  → 已改为「同一步停留超过 每批维护时长 × 3(且 ≥ 6 分钟)即告警一次,列出该批哪些起了 / 哪些没起(Loki + kadmin)」。

### 「继续」会重跑整批「启动服务器」

2026-10-29 16:22 在第 9 批点「继续」后,同批 15:45 已起好的 15 个服在 16:22～16:23 又全部重新部署、重启了一次
(kadmin `deploy_ts` 与 Loki `OnServiceUp` 都在 16:23 左右),玩家多被踢一次;第 14 批同样。
所以只有个别服失败时,「继续」的代价是整批再停一次。**待实测**:先在 kadmin 单独拉起失败的服,平台会不会自己往下走
(可行的话列为个别服失败时的首选处置);实测前仍以页面「继续」为准。

## 八、2026-10-15 gold 维护单 1924：坏镜像导致批量起服失败，以及恢复路径

### 现场

- full 阶段维护单 1924 进行中，`master` 镜像被一个坏提交覆盖，后续批次拉到坏镜像，**36 个服起服失败**。
  Loki 原文 `******** Server Start Failed ********`，伴随 `InitReload md5` 报错。
- iGame `autoException=0` 全程不报，批次照样走到「测试 / 放服 / 结束」。
- 旧版 pipeline 只在全批 END 后验活，失败延续了 **5 批**才被发现。→ 已改为逐批验活（§六 第 5 条）。
- `interrupt` 当时报 500 `Required String parameter 'reason' is not present`。
  → 已改为 `--reason` 必填，按 `POST /maintain/{id}/interrupt?reason=<urlencoded>` 传，body 同时带 `reason`（实测可用，没区分哪个生效）。

### 为什么不能直接 `run`

起服失败的服会**从可维护列表消失**：`/maintain/servers` 读的是 etcd `maintain/{NodeID}`，没起来的服不在里面。
于是 `run` 的第一步（展开服号）就找不到它们，`batch_info` 对它们也报 `ark_error_10012` 拒绝分批。
但 `/maintain/submit` **不校验**服在不在列表里。当天用两张手工构造的单 1926 / 1927 拉起了全部 36 服。

### 固化后的做法：`recover`

```bash
python deploy_cli.py recover --env gold --tag master --servers 1910,1920,2300            # dry-run：宿主机反查 + 分批时刻表 + payload
python deploy_cli.py recover --env gold --tag master --servers 1910,1920,2300 --apply    # 提交，之后与 run 一样逐批盯盘 + 收尾验活
```

- 只接受**已从列表消失**的服（play 端偶数 N，map N+1 自动带上）；还在列表里的直接拒绝，让你走 `run`。
- 宿主机取自 Loki stream 的 `host` 标签（= payload 的 `classifyKey`，例 `x3-prod-gs-030-sv-x3a3`）。
  play / map 两端的 host 必须一致且唯一，否则拒绝提交。gold Loki 的 series 查询单次窗口上限 1d1h，
  所以按天往回查，最多回看 `--loki-days`（默认 7）天。
- 手工分批替代 `batch_info`：同宿主机的服不进同一批，每批最多 `--per-batch`（默认 4）个服，服内 map 先 play 后。
- recs 按 1926 / 1927 的实测写法构造：`clusterName` 取列表里唯一的集群（gold 是 `default`），
  `containerName=<集群>_<类型>_<id>`，`dbCluster` 留空。

### 风险

- **绕过了平台 `batch_info` 的校验**：同宿主机分批、服对不拆这两条改由工具自己保证，平台不再兜底。
- recs 是手工构造的：`dbCluster` 为空，所以这张单**不能备份库**；字段与平台真实记录不一致时，后果没有实测过。
- 宿主机信息依赖 Loki 采集：标签缺失或漂移时会拒绝提交，不会去猜。打印出的「列表里没有同宿主机的服」告警需要人去 kadmin 核对。
- 恢复单不登记为任何轮次阶段。原阶段单（如 1924）的验活之后用 `round verify-phase` 重查：恢复后的 `Start Success`
  晚于原单的停服时刻，会落在原单的验活窗口内。原阶段单如果已被中断（到不了 END），轮次怎么收尾由人决定：
  `round attach --force` 替换，或 `round abort`。
- **修好镜像再拉起**：tag 仍指向坏提交时 recover 只会再失败一次。构建冻结期间修复提交不会自动出镜像：
  先 `build thaw --apply` 让修复提交出一次构建（或在 kadmin 手动执行），再 `build freeze --apply` 确认新构建成功，
  然后 `recover --tag master`（提交前构建门禁会核对，见 `build-freeze.md`）。

### 1927 收尾验活误判 2301：采集迟到，不是丢行

- 现场：恢复单 1927 全批 END 后，收尾验活立即逐 service 查 `Server Start Success`，2301 判 ✗，轮次因此卡在该阶段。
  当时 2301 实际已经起来：2300 在 17:30:45 打了 `OnServiceUp, ServerID: 2300, ServiceType: MapService, ServiceID: 2301`，
  2301 也重新出现在 `/maintain/servers` 列表里。
- 事后用同一条查询（`{env="prod", type="app/v1", serverid="2301"} |= "Server Start Success"`）能查到 2301 在 17:30:45 的那一行，
  所以是 **Loki 采集迟到**：收尾在全批 END 后只查一次、不等待，空结果也不会重试。
- 已固化（见 SKILL.md「收尾验活」）：
  - 缺锚点的 service 每 15s 重查一次，最多 120s
  - 仍缺时，查同服对端的 `OnServiceUp … ServiceID: <sid>` 作旁证
  - 都过不了时，用 `round verify-phase --accept-missing <sid> --note '<佐证>'` 人工确认并留痕
  - `Server Start Failed` 一律判失败，不看旁证
