---
name: reference_x3_server_meta_hotfix_reload
description: X3 服务端实体 Meta 热更时的字段拷贝/OnReload 时机、旧 async 迟到回包，以及公会启动清理会把「未开始」活动置 actvFinish 的坑
metadata:
  node_type: memory
  type: reference
  originSessionId: 81128a76-89a3-405e-b0a7-605d48186b88
  modified: 2026-10-30T03:34:12.551Z
---

**热更时 Meta 怎么换实例**（`client/Assets/TFWCore/Script/Common/Entity/ComponentBasedEntity.Reload.cs`）：OnPreReload 取消实体 async 调用 → OnReloading 对类型变了的组件 `Activator.CreateInstance` + `reloadContext.CopyFields(old,new)` → 再对新实例调 `IReloadEvent.OnReload`。**不调 OnStart**。
- 后果：`mPulling` 这类在途锁会被原样拷过来，但旧实例 async 里的 finally 只会给旧实例解锁 ⇒ 新实例永远卡在「正在拉」。要在 OnReload 里清零并重挂计时器（`StartPullTimer` 要先 DelTimer 掉拷过来的旧 id）。
- 旧 async 迟到返回：用 `ReferenceEquals(Master.GetMeta(name), this)` 判断自己还是不是当前挂载的 Meta，不是就丢弃。
- 范例：`ServerActivityGuildRegattaMeta.OnReload`（MR !4726）。

**公会启动清理 `UnionActivityMeta.HandleServerActivityInfo`**：原逻辑 `now < startTime || now > endTime` 都会走 RemoveActivity ⇒ 提前投放、还没开始的活动被置 actvFinish；有榜活动会留展示壳，海域列表回填时只做 update 不重建 ⇒ 开赛后公会侧一直判结束。!4726 只对 ActvType=93 远航赛豁免，**其他公会活动类型仍有此行为**，再遇到「公会活动提前投放 + 重启后开赛不可用」先查这里。

**回拉 Center 的 serverId 筛选**：`PullGuildRegattaMatchReq.unionIds` 传空时，Center 按 `serverId == req.serverId` 返回 ⇒ 合服后被合并公会（Center 里还是旧服号）不在结果里。见 [[project_x3_alliance_mobilization]]。

**Why:** 2026-10-30 远航赛正式池故障排查（KB `X3_公会远航赛_灰度监控_20261029/20261030_正式池故障排查/`）。
