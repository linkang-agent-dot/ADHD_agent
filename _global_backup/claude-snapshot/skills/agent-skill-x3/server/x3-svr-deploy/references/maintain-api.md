# iGame 停服维护部署流程与接口契约

> 所属 skill：`server/x3-svr-deploy`，主文件见 `../SKILL.md`。
>
> **事实源**（内网 mkdocs，`curl -k` 可直接取）：
> - 流程与接入责任：<https://web-doc.tap4fun.com/ark/function_description/servers-maintenance/>
> - 项目组接口契约：<https://web-doc.tap4fun.com/ark/request_gs/service-maintenance/>
> - 平台内部逻辑（状态机/时序/表结构）：<https://web-doc.tap4fun.com/igame-doc/服务器管理/>
> - 操作手册 8300-8340：<https://web-doc.tap4fun.com/ark/user_guide/server-management/>
>
> 下文凡标「📗 文档」的来自上述官方文档；标「⚠ 未验证」的是 X3 侧尚未实跑确认的。

## 一、三层架构（先搞清谁调谁）

```
iGame 前端  https://igame.tap4fun.com/#/server/maintenance
    │  用户配置维护信息 → 提交审批 → 逐步推进
    ▼
ARK-Flow（iGame 后端）              ← x3-svr-deploy 调的是这一层
    │  /maintain/submit · /maintain/batch/next · /maintain/{id}/process …
    │
    ├──→ Kadmin      停服 /api/application-key/offline
    │                起服 /api/application-key/deploy      📗「走平台，项目组无需接入」
    │
    ├──→ 游戏服(gs)  /ark/maintain/servers          获取可维护服务器   📗 项目组需实现
    │                /ark/maintain/start_cover      保护罩            📗 按需实现
    │                /ark/maintain/clear_zombie_player 清僵尸玩家     📗 按需实现
    │                /ark/maintain/serve            放服              📗 项目组需实现
    │                /ark/maintain/serve/release/time 改预计放服时间  📗 项目组需实现
    │                /ark/server/{id}/maintain_countdown 停服倒计时   📗 项目组需实现
    │
    └──→ 运维系统    关闭/开启报警、数据库备份
```

**关键**：容器的真实起停是 **Kadmin** 干的，iGame 只负责编排。这解释了为什么维护流程里
「停服」「启动服务器」两步标着「走平台，项目组无需接入」。

## 二、完整生命周期 📗

```
配置维护信息 → 提交审批 →（审批通过）→ 维护开始
                   │
                   └─ 驳回 → 回到配置

每个批次内部（顺序固定）：
  聊天广播通知
    → 开启停服前保护罩
    → 停服              (Kadmin offline)
    → 关闭运维报警
    → 备份数据库
    → 更新数据库
    → 清理僵尸玩家
    → 启动服务器         (Kadmin deploy)  ← 新版本在这一步生效
    → 测试验证
    → 开启放服前保护罩
    → 放服
    → 开启运维报警
  ↓
还有下一批次？→ 等待间隔时间 → 下一批次（重复上面）
             → 否 → 维护完成
```

## 三、维护批次状态枚举 📗（`process` 判定的真值表）

```java
public interface MaintainBatchStatus {
    Integer NOT_STARTED             = 1;   // 未开始
    Integer CHAT_BROADCAST          = 2;   // 聊天广播
    Integer OPEN_COVER_BEFORE_STOP  = 3;   // 开启停服前保护罩
    Integer STOP_SERVICE            = 4;   // 停服
    Integer CLEAN_ZOMBIE_PLAYER     = 5;   // 清理僵尸玩家
    Integer START_SERVER            = 6;   // 启动服务器
    Integer TEST                    = 7;   // 测试
    Integer OPEN_COVER_BEFORE_START = 8;   // 开启放服前保护罩
    Integer RELEASE                 = 9;   // 放服
    Integer END                     = 10;  // 结束          ← 唯一终态
    Integer CLOSE_OPS_ALERT         = 11;  // 关闭运维报警
    Integer OPEN_OPS_ALERT          = 12;  // 开启运维报警
    Integer BACKUP_DATABASE         = 13;  // 备份数据库
    Integer UPDATE_DATABASE         = 14;  // 更新数据库
    Integer INTERVAL_NOTIFY         = 15;  // 停服间隔通知
    Integer MIGRATE_SERVER          = 16;  // 迁服
}
```

⚠ 注意 **11~16 的编号顺序与执行顺序无关**（是后加的），别拿数值大小当进度百分比。
终态只有 `END=10`。

## 四、配置维护信息的 19 个字段 📗

这就是 `/maintain/submit` 的请求体。JSON 键以 `scripts/pipeline.py` 的 `build_payload` 为真值
（2026-09-24 对照前端 bundle 逐行复刻，beta 实调通过）。**`run` 固定关闭备份库 #17、更新库 #18、聊天广播**，
需要时改 `build_payload`，不是加参数。

| # | 字段 | 说明 | payload 键 |
|---|---|---|---|
| 1 | 维护类型 | 「正常维护」每批单独放服；**「强更」所有批次在最后一批时统一放服**（跨大版本/协议不兼容必选） | `releaseAfterAllDone` |
| 2 | 维护模式 | 手动 / 自动，见 §五 | `autoProcess`（pipeline 固定 1） |
| 3 | 服务器集群 | 来自项目组，**只能单选** | `regionId` |
| 4 | 服务器类型 | 多选，**可调维护顺序**。X3 = PlayService / MapService / CenterService / KvkMapService | `serverTypeNameOrder`（逗号分隔） |
| 5 | 需要维护的服务器 | 列表来自项目组 `/ark/maintain/servers` | `servers[]` + `batches[].batchServers[]` |
| 6 | 自定义维护批次 | 可单独配置维护时长和顺序 | `batches[].batchType` / `customBatchMaintainTime` |
| 7 | 已选服务器详情 | 核验用 | — |
| 8 | 维护批数 | **自动生成** —— 按 `db_cluster` + `classify_key` 分批，相同的不进同一批 | `batchNumber`；分批结果来自 `POST /maintain/batch_info` |
| 9 | **需要更新的服务器版本** | **部署的镜像 tag**（X3 gold 常年 `master`）。旁边的「镜像预热」按钮见下方「镜像预热契约」 | `srcType="tag"` + `serverVersion`；预热过且 `imageTag == serverVersion` 时加 `warmUpId` |
| 10 | **自定义参数** | Kadmin 服务器启动参数，不填用默认（P2 侧是 `--csv`） | `batches[].command` |
| 11 | 第一批停服时间 | **UTC 毫秒**；配了停服前通知则为「通知开始时间」 | `firstBatchStopTime`；逐批 `notifyTime` / `stopTime` / `servingTime` |
| 12 | 预计每批维护时长 | 用于算放服时间 | `batchMaintainTime`（分钟） |
| 13 | 每批时间间隔 | 可设 0 | `batchIntervalTime`（分钟） |
| 14 | 保护罩 | 停服前/放服前各可设时长。**需项目组实现** ⚠ X3 待确认 | `beforeStopCover(Time)` / `beforeServingCover(Time)` |
| 15 | 停服前通知时间配置 | 多个分钟节点倒计时，对应 `/ark/server/{id}/maintain_countdown` | `openCountdown` + `countdownInterval[]` |
| 16 | 屏蔽运维报警监控 | | `closeOpsAlert` |
| 17 | 备份数据库 | 由运维实现，「快照」或「全部」 | `backupDb` / `backupDbType`（pipeline 固定关） |
| 18 | 更新数据库 | 调平台部工作流，可选 tag/commit/branch | `updateDb` / `updateDbVersion`（pipeline 固定关） |
| 19 | 清理僵尸玩家 | 停服后开始。**需项目组实现** ⚠ X3 待确认 | `clearZombiePlayer` |

### 镜像预热契约（2026-11-17 取自 igame-dev 前端 bundle，dev 实测失败路径）

前端组件 `mirror-warm-up`（字段 #9 的输入框 + 按钮）与 `maintenance_config/submit` 的逻辑：

1. 主机 = 已选 service 在 `/maintain/servers` 里的 `hostName` 去重，再加迁服目标 `migrationServices[].dstServer`。一台都没有时前端提示「当前服务器主机数量为 0，无法预热镜像」。
2. `GET /maintain_image/warmUpList?imageTag=<tag>`：同 tag 进行中的预热。非空时弹「已存在进行中的预热任务，确认继续预热？」，确认后照样发起。
3. `POST /maintain_image/warmUp`，body `{imageTag, hostNames[], serverIds[]}`，返回预热记录。
4. 每 10 秒轮询 `GET /maintain_image/getImageWarmUp/{id}`，`status` 为 `END_WARM_UP` 时停止。进行中是 `WARMING_UP`。进度条 = `successCount / totalCount`（**按主机计**），`opsUrl` 是运维侧详情。
   离开页面预热继续，结果走钉钉通知。
5. 提交维护单时，只有当前预热记录的 `imageTag === serverVersion`，才在 payload 里带 `warmUpId: <id>`。预热**不是**必填项，表单必填的只有版本号。

预热记录字段：`id, maintainId, gameId, imageTag, totalCount, successCount, opsUrl, status, createdAt, createdBy, createdByName`。

dev 实测（2026-11-17）：
- POST 返回 `500「404 Not Found: Cannot POST /api/rpc_proxy/system」`，说明 dev 的运维端没有这个接口。但平台**已先落一条记录**（id=12），之后一直是 `WARMING_UP`、`opsUrl=null`、进度 0；更早的 id=10、11 也是这样留下来的。所以 POST 失败不等于没有记录，残留记录不能当作预热成功。
- dev 上 402 个 service 有 393 个 `hostName` 为空（`classifyKey=T4F-PC-*`，跑在个人机上），只有 CD151 / 成都171 上的服有主机名。

工具实现见 `scripts/warmup.py`，调用时机与失败策略见 `../SKILL.md`「镜像预热」。

### 📗 全局串行约束（重要）

> 「由于服务器影响的是整个项目组，所以**一个项目组在一个时间段内，只能处理一起"停服维护"**」

这是**平台级**约束，比脚本里的「同 env 串行」更硬 —— 别人正在跑 X3 的维护，你就发不了。
开跑前先 `current` 查一眼。

### 📗 审批环节

配置完点「下一步」→ **普通运营、研发需要审批**（按钮是「提交审批」）→ 预览 → 「完成配置」。
需审批的人等审批人通过后**自动**进入「服务器维护」阶段。

这意味着 `submit` 之后可能不是立刻开跑，而是挂在审批队列上。

## 五、手动模式 vs 自动模式 📗

| | 手动模式 | 自动模式 |
|---|---|---|
| 推进 | 每步人工点（可跳过某些步） | 到点自动跑完 |
| 异常 | 人工处理 | 解决后**手动继续**，记录操作人 |
| 通知 | — | 全程钉钉 **@全体成员**：配置完成 / 每批开始 / 每批结束 / 异常 / 全部结束 |

本工具只发自动单、不提供触发步骤的子命令；手动模式的逐步推进只在 iGame 页面操作。

📗 **「修改预计放服时间」的用途**：放服一定在启动服务器之后。若预留的维护时长不够，
用它把放服时间推后，保证放服晚于启动服务器。**普通运营/研发改这个也要审批。**

📗 **中断维护**：面板右上角。中断后**此前已进行的操作不会做任何处理**（不回滚），
只在 iGame 记录中断状态。
本工具的 `interrupt` 因此加了窗口门禁：停服之前或启服成功之后才放行，见 `../SKILL.md`。

## 六、接口清单

### iGame 后端（ARK-Flow）—— 本 skill 调的层

路径来自 `igame-skill/igame-routes.json` 的 `maintenance` 模块。
完整 URL = `<网关>/ark<path>`。

**只读**（路径可信，返回结构待实跑）：

| Method | Path | 用途 |
|---|---|---|
| GET | `/maintain/servers` | 可维护服列表 |
| GET | `/maintain/serversGroup` | 服分组 |
| GET | `/maintain/current` | 当前维护单 |
| GET | `/maintain/history` | 历史 |
| GET | `/maintain/{id}` | 详情 |
| GET | `/maintain/{id}/process` | **单维护单进度** |
| POST | `/maintain/batch_info` | **自动分批**（只计算不落库，与前端「获取批次信息」同接口） |
| GET | `/maintain/batch_limit_range` | 每批 service 数上限范围与默认值 |
| GET | `/maintain/batch/{id}/process` | **批次进度** |
| GET | `/maintain/configurator` | 维护流程配置 |
| GET | `/maintain/lastMaintainType` | 上次维护类型 |
| GET | `/maintain/database/backup/{batchId}/status` | 库备份状态 |
| GET | `/maintain_image/getImageWarmUp/{id}` | 预热记录（轮询进度，`status=END_WARM_UP` 结束） |
| GET | `/maintain_image/warmUpList?imageTag=` | 同 tag 进行中的预热 |

**写**（`submit` 请求体见 §四；`batch/next` 参数走 **query string** `maintainId/id/nextStatus/skip`，少一个报 500；其余字段未实抓）：

| Method | Path | 用途 |
|---|---|---|
| POST | `/maintain/submit` | 提交维护配置（→ 审批） |
| POST | `/maintain/batch/next` | 手动模式推进下一步 |
| POST | `/maintain/serving_time` | 改预计放服时间 |
| POST | `/maintain/{id}/interrupt` | 中断维护 |
| POST | `/maintain_image/warmUp` | 镜像预热，body `{imageTag, hostNames[], serverIds[]}` |
| POST | `/maintain/generate_auto_command` | 生成自动参数（对应字段 #10） |
| POST | `/maintain/handCountDownNotify` | 倒计时通知 |
| PUT | `/maintain/clear/autoException` | 清异常 |

### 游戏服（gs）侧 —— iGame 回调项目组，**本 skill 不调**

📗 报文结构已确认，列在这里是为了排障时看得懂 iGame 在对 gs 干什么：

| Path | Method | Body |
|---|---|---|
| `/ark/maintain/servers` | GET | url 参数 `regionId`（若存在）；返回 `id/type_id/type_name/group_id/group_name/cluster_name/db_cluster/classify_key/status/en/cn` |
| `/ark/maintain/batch_info` | POST | `{gameId, serverIds(逗号分隔), serverCluster}` → `[{batchNum, serverIds[]}]` |
| `/ark/maintain/start_cover` | POST | `{regionId, batchNum, serverIds, duration(分钟)}` |
| `/ark/maintain/clear_zombie_player` | POST | `{regionId, batchNum, serverIds}` |
| `/ark/maintain/serve` | POST | `{regionId, batchNum, serverIds}` |
| `/ark/maintain/serve/release/time` | POST | `{regionId, batchNum, serverIds, releaseTime(UTC时间戳), reason}` |
| `/ark/maintain/release/time/notify` | POST | **数组** `[{regionId, batchNum, serverIds, releaseTime}]` |
| `/ark/server/{serverId}/maintain_countdown` | POST | `{stopTime:[5,4,3,2,1]}`（间隔分钟） |
| ~~`/ark/maintain/kadmin/accesskey`~~ | GET | **已弃用**，改为在 iGame 后台配置 |

gs 侧统一返回：`{msg:"success", timestamp, data}`。

## 七、X3 侧待确认

单一出处在 `../SKILL.md`「待确认」，不在此重复。

> P2 侧参考：`p2-devops-maintain` 记着 gs 侧维护的本质是一个 `GSMeta.MaintainEndTs`
> 时间戳，放服后最长约 10 秒玩家才进得来（gate 轮询兜底，**不是 bug，别重复调 release**），
> 且改预计放服时间会**再踢一次人**。X3 的 gs 实现是否同构，未验证。
