# X3 节日封包前机检 — AO 106153 @ 1a1d148d0f694886bd53ab3d9f062ec8edf8d86d

**BLOCK 2 · WARN 1 · OK 1**

读取基准：1a1d148d0f694886bd53ab3d9f062ec8edf8d86d -> 1a1d148d0f694886bd53ab3d9f062ec8edf8d86d；配置及Server代码均来自该tip，iGame仅GET。

| | 检查项 | 结论 |
|---|---|---|
| 🔴 | PAY-E01 分支tip主活动 | 指定Group/AO在tip没有活动行；不能以空范围通过 |
| 🔴 | PAY-E01 分支tip主活动 | AO 106153 不存在于 1a1d148d0f694886bd53ab3d9f062ec8edf8d86d；只在工作区存在 |
| 🟡 | PAY-F03 历史后台边界 | 历史回归按完整留存列表createdAt截断，不重建已删除单或历史状态；此限制不能充当当时已部署的证据 |
| ✅ | PAY-E00 读取基准 | 全部配置及Server代码读取固定commit 1a1d148d0f694886bd53ab3d9f062ec8edf8d86d；不读取工作区作为存在性依据 |