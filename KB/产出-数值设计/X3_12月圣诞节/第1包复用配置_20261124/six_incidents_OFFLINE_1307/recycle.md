# X3 节日封包前机检 — AO 101352 @ fd3243fd4303359b3f81b81e59998092f5b39a9a

**BLOCK 2 · WARN 0 · OK 1**

读取基准：fd3243fd4303359b3f81b81e59998092f5b39a9a -> fd3243fd4303359b3f81b81e59998092f5b39a9a；配置及Server代码均来自该tip，iGame仅GET。

| | 检查项 | 结论 |
|---|---|---|
| 🔴 | PAY-D01 回收单价 | AO 101352 道具1235 类别exchange -> R2022 实际单价[{"item": "1002", "min": 100, "max": 100, "type": "1"}]；规则{'11001': 1}；总敞口未核（无可核查存量） |
| 🔴 | PAY-F00 数据未核 | iGame快照必须complete=true、orders数组；禁止把部分分页当缺单 |
| ✅ | PAY-E00 读取基准 | 全部配置及Server代码读取固定commit fd3243fd4303359b3f81b81e59998092f5b39a9a；不读取工作区作为存在性依据 |