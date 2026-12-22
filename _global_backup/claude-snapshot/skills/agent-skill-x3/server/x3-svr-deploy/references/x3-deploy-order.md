# X3 全量部署的实际顺序（业务约定）

> 所属 skill：`server/x3-svr-deploy`，主文件见 `../SKILL.md`。
>
> **来源：项目组口述（2026-09-23）。** 这是 X3 实际在跑的顺序，不是 iGame 平台的默认行为 ——
> 平台默认只按 `db_cluster` + `classify_key` 自动分批，**不包含下面的类型顺序和灰度逻辑**，
> 必须在「配置维护信息」里手工编排出来。
>
> 标「⚠ 待确认」的是记录时尚未澄清的点，别当已确认事实用。

## 六步总览

```
① kvkmap-1   KvkMapService 第 1 批（按 id 对半分两批）
② kvkmap-2   KvkMapService 第 2 批
③ center     CenterService
④ canary     验证服（单服灰度）：业务服数量的 2/3 位置那个服，例 2600（含 2601）
        ↓ 放服后等 ≥5 分钟 → 查重启锚点(Server Stop/Start Success) + error log → verify --mark-ok   ← 灰度闸（工具层门禁）
⑤ full       全量：跳过 ①～④ 已部署的，且跳过「导量服」
        ↓ 切导量（auto 调 iGame 抬次导量服权重；手动轮次由运营操作后 round flow-switched 登记）→ 等 ≥30 分钟   ← 沉降闸（工具层门禁）
⑥ flow       原导量服：排除 9998 后的最大服号
```

> 编号与代码的 phase key 一一对应（`rounds.PHASES`）。切导量是 ⑤ 和 ⑥ 之间的闸，**不是一张维护单**；⑥ 部署完要把权重改回原值。

> 每个服内部固定 **先 map 后 play**；服 = 连号的两个 service，详见下节。

## ⭐ 服号配对规则（一切计算的前提）

**一个「服」= 两个 service，服号连号：偶数 N = PlayService，N+1 = MapService。**

```
2600(play) + 2601(map)  = 一个服，服号 2600
9998(play) + 9999(map)  = 审核服（不参与 2/3 与最大服号计算，但可以部署）
```

**`/maintain/servers` 返回的是 service 粒度** —— 2600 和 2601 各占一条。所以凡是
「按数量算 2/3」「取最大服」「分两批」，**必须先归并成服**，否则：

- 数量翻倍 → 2/3 位置落到某个服的 map 半边上
- 取最大 id → 拿到的是 map 端（奇数），不是服号
- 分批 → **可能把同一个服的 play 和 map 切进两个批次**

旁证：仓内 `qa/test-env-prepare-x3/ID_REFERENCE.md` 的 beta 拓扑里 PlayService 是
`210 / 220 / 230 / 310 / 320 / 330 / 500 / 510 / 110 / 120` —— 全是偶数，与规则一致
（对应 map 应为 211/221/231…）。

⚠ **落单的 id 不硬凑**：若某个 id 的伙伴不在列表里（如孤立的 `901`），工具按单个计入
并标 `⚠落单` 报出来，由人判断，而不是自作主张配对。

## 每个服的内部部署顺序（贯穿 ④⑤⑥）

**先 MapService，后 PlayService** —— 对 2600 这个服就是 **先部 2601，再部 2600**。

```
2601 (map)  →  2600 (play)
```

不是同时部，不能反。实际执行顺序由 iGame「服务器类型顺序」字段（#4）保证，
`--servers` 里的 id 顺序只是给人核对用的。

## 类型总顺序

```
KvkMapService(批1) → KvkMapService(批2) → CenterService → MapService → PlayService
```

对应 iGame「配置维护信息」的**字段 #4 服务器类型**：文档明写「可以多选，**可以调整多个类型的
维护顺序**」—— X3 的类型顺序就靠这个字段表达。

## 为什么导量服要单独最后部

「最新服」正在**导量中**（持续有新玩家进入）。直接停它会掐掉新用户流。所以：

1. 全量部署时**跳过**它
2. 全量完成后**切导量**（把新用户导向别处）
3. **等 30 分钟**让流量和在线玩家沉降
4. 再部署这台

同理 ④ 的验证服在 ⑤ 全量时也要跳过 —— 它已经部过了，重复部是白停一次服。

## 灰度闸：④ 之后的 5 分钟

验证服部完 **等 5 分钟查错误日志**，无报错才进 ⑤ 全量。

这是 X3 部署侧唯一的灰度关卡，性质和 `x3-svr-hotfix` 的 `observe-gate`（第 1/5/10 分钟
三检查点）一样 —— 都是"先拿一台试，观察窗口过了再铺开"。

> 💡 `x3-svr-hotfix` 的教训值得照搬：2026-08-14 gold 那次试水到全服只隔 4 分 51 秒，
> 观察期根本没跑完，**没人拦住，因为顺序只写在文档里、工具层没有门禁**。
> 本 skill 已把这 5 分钟做成工具层门禁（`_phase_blockers`），不靠人记得等。

日志查询走 `server/x3-logcli` 或 `x3-svr-hotfix` 的 Loki 查询能力。

## 怎么落到 iGame

| X3 要求 | 落法 |
|---|---|
| 类型顺序 kvkmap→center→map→play | payload `serverTypeNameOrder`（对应字段 #4） |
| 六步灰度 / 分两批 / 导量服最后 | **六张独立维护单串行**（见下 ①），不用字段 #6 自定义批次 |
| 验证服后等 5 分钟、切导量后等 30 分钟 | 工具层 round 门禁 |
| 每步的服范围 | 工具层 round 门禁（`rounds.phase_server_problems`）：kvkmap-1/2 全 KvkMapService、center 全 CenterService、canary / flow 恰好是 `set-servers` 登记的那一对、full 不含两者 |
| 前一步服都起来了才能发下一步 | 工具层 round 门禁：前序阶段要有 `verified_ok_ts`（`run` 收尾验活或 `round verify-phase` 写入），只有 END 不放行 |
| 跳过验证服和导量服 | `run --servers` 不传它们（传了会被上一行门禁拦下） |
| 单在 iGame 网页上发 | `round attach --id <单号>`：同一套服范围 / tag / 前序校验后登记为下一阶段 |

## 已澄清（2026-09-23 项目组确认）

### ① 粒度：多张独立维护单，顺序执行

六步**不是**一张维护单里的多个批次，而是**多次调用发单，顺序执行**。

这直接受平台全局约束限制：

> 📗「一个项目组在一个时间段内，只能处理一起"停服维护"」

所以**每一张单必须走到 `END=10`，才能发下一张**。一轮完整发版 = 最多 6 张维护单串行。

⇒ CLI 需要一层**跨维护单的「轮次(round)」状态**，而不只是跟单张单的进度。

### ② 验证服：按服列表**数量**的 2/3

不是服号区间的 2/3，也**不是 service 条目数**的 2/3。归并成服后取第 `int(n × 2/3)` 个服。

例：600 条 service → 300 个服 → 取第 200 个服。服号不连续时与「服号区间 2/3」结果不同，**以服数量为准**。

### ③ 切导量：auto 自动做，手动轮次由运营在 iGame 做

机制与接口见 `closed-loop.md`「切导量」：新用户只给权重最高、不在维护中的「导量中」服，切导量 = 把次新服的 serverRate 抬到最高，⑥ 部署完改回。`auto` 自动完成并回读核对；手动推进的轮次仍由运营在 iGame 导量管理操作，工具只卡一个确认点（2026-10-29 前的做法）：
确认切完 → 记时间戳 → 30 分钟后才放行 ⑥。

### ④ KvkMapService 分两批 = 按 id 对半切

KvkMapService 不参与 play/map 配对（beta 实测 900/930/950 全偶数但没有 901/931/951；gold 是 901~905），按单个 service id
排序后对半切，奇数时第 1 批多一个。
`deploy_cli.py split-kvkmap` 实现。

### ⑤ 导量服 = 排除 9998 后的**最大服号**

`9998`(play) / `9999`(map) 合起来是**审核服**（非业务服）。**它不属于六步里任何阶段**（full = 业务服 − 验证服 − 导量服），每轮结束仍跑旧镜像（2026-10-29 结束后 `334acc9dcfe6`）；要不要部署、放哪一步待项目组定（SKILL.md「待确认」）。算「最新服 / 导量服」时必须先排除，
否则最大服号永远落在它身上。

> 旁证：`server/x3-logcli` 的标签全景里，prod 的 `serverid` 取值确实含 `9998`、`9999`。

但它**可以部署、随时可能被部署**（项目组 2026-09-24 确认；gold 09-23 发版就在全量里部了）。

### ⑥ 验证服 = **服**数量的 2/3

注意是服，不是 service 条目数。20 条 service（含 9998/9999）归并后是 9 个业务服，
2/3 取第 6 个（index 6，即第 7 个）。

### ⑦ 验证服日志判据 —— **2026-09-23 用真实部署（维护单 658 / 服 330·331）标定**

日志原文就是这两行：

```
******** Server Stop Success ********
******** Server Start Success ********
```

> ⚠️ **LogQL 的 `|=` 大小写敏感。** 我最初试了 `server stop`（小写）、`SERVER STOP`、
> `Server stop`，全部 0 条，据此错判「字面量不存在」——**结论是错的**，真实措辞是
> `Server Stop Success`。小写 `server start` 能命中，但那是 `Telnet server started`
> 的子串，属误命中。**搜锚点必须穷举大小写组合再下结论。**

一次完整循环（331，实测）：

```
[18:00:23] MapService stopping ...            ← 开始停
[18:00:29] ******** Server Stop Success ****  ← 停干净   ← 锚点
[18:00:31] Telnet server started at ...       ← 进程起
[18:00:35] ******** Server Start Success **** ← 起成功   ← 锚点
```

取 `*Success` 两条而不是 `stopping ...` / `Telnet server started`：前者是**明确的成功
标记**，后者只说明"开始停"/"端口起来了"，不代表成功。

**最终判据**（`deploy_cli.py verify` 实现）：

| 判据 | 性质 | 内容 |
|---|---|---|
| 重启锚点 | **硬**（机器判定） | play 和 map **两侧**都要有 `Server Stop Success` → `Server Start Success`，且**停早于起** |
| error 日志 | **软**（人判定） | 按内容聚类列出，**不自动判失败** |

⚠️ **「error 0 条」这个及格线实际达不到** —— beta 24h 窗口实测 500+ 条历史噪声
（`ServerPlayer.InitFromData error`、`MsgDispatcher.DoDispatchAsync error`、
`DingTalkAppender Failed`、`LoginAsync failed` 等）。要看的是**本次新增**的、
与改动相关的错误，不是绝对条数。

`verify --mark-ok` 的门禁据此分层：锚点不齐 → 直接拒；有 error → 要求 `--accept-errors`
（表示人已逐条看过）。`--mark-ok` 时窗口起点取 canary 维护单的首批停服时刻前 60s（`--since` 不生效），
锚点早于该停服时刻视为别的重启、拒绝标记；error 扫描用 `serverid=~"N|N+1"` 覆盖 play+map，聚类标明来源 service。

LogQL（`env` 标签：gold→`prod`；**标签必须全写在大括号内**，写成 `{...}, level="error"`
会被 Loki 拒为 `syntax error: unexpected ,`，2026-09-23 实测踩过）：

```
{env="beta", type="app/v1", serverid="2310"} |= "Server Stop Success"
{env="beta", type="app/v1", serverid="2310"} |= "Server Start Success"
{env="beta", type="app/v1", serverid=~"2310|2311", level="error"}
```

### ⑧ 配对规则的实测旁证

`module` 标签直接证实了配对：`serverid=330 → PlayService`、`331 → MapService`；
beta 上观察到的成对服号：`120/121`、`310/311`、`320/321`、`2310/2311` —— 全部偶=Play、奇=Map。

启动日志里还有一条自证行：`OnServiceUp, ServerID: 2310, ServiceType: MapService, ServiceID: 2311`
（停机侧对应 `OnServiceDown`），把服号和它的 map 端写在同一行。

CenterService 有独立服号（实测 beta 见到 `72`、`73`），不参与 play/map 配对。

## 仍待确认

| # | 问题 | 为什么重要 |
|---|---|---|
| 1 | CenterService 是单台还是多台？要不要也分批？ | 影响 ③ |
| 2 | 全量 ⑤ 内部是否还要再分批、批间间隔多少？ | 影响时长估算（平台会自动分批，可能已够） |
| 3 | error 日志里哪些是**已知噪声**（可安全忽略）？ | 有噪声白名单才能把 `verify` 从「列给人看」升级成自动门禁，参考 `hotfix_cli.py` 的 `HOTFIX_NOISE` |
| 4 | `split-kvkmap` 自动筛选靠 `type_name` 含 kvk —— X3 的真实 `type_name` 取值是什么？ | 决定能否免去手工传 `--servers` |
