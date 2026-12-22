# X3 节日封包前机检 — AO 101042 @ 482c26fa931e4087559eef5e1ae01c7bd8553288

**BLOCK 8 · WARN 4 · OK 3**

读取基准：origin/dev_festival -> 482c26fa931e4087559eef5e1ae01c7bd8553288；配置及Server代码均来自该tip，iGame仅GET。

| | 检查项 | 结论 |
|---|---|---|
| 🔴 | PAY-A01 cumulative | 6个在售真金Pack，但范围内没有cumulative AO，无法计入本节日该类进度 |
| 🔴 | PAY-A01 daily | 6个在售真金Pack，但范围内没有daily AO，无法计入本节日该类进度 |
| 🔴 | PAY-B01 主玩法累充承接 | AO 101042 Content=8511：真金Pack 212102,212104,212106,212108,212110,212112；对应累充且纳入白名单无 |
| 🔴 | PAY-D01 回收单价 | AO 101042 道具1214 类别draw -> R2022 实际单价[{"item": "1002", "min": 100, "max": 100, "type": "1"}]；规则{'1002': 1}；总敞口未核（无可核查存量） |
| 🔴 | PAY-D01 回收单价 | AO 101042 道具1215 类别unknown -> R2072 实际单价[{"item": "1008", "min": 5, "max": 5, "type": "1"}]；规则未核，须补真实用途链；总敞口未核（无可核查存量） |
| 🔴 | PAY-D01 回收单价 | AO 101042 道具1217 类别draw -> R2073 实际单价[{"item": "1008", "min": 50, "max": 50, "type": "1"}]；规则{'1002': 1}；总敞口未核（无可核查存量） |
| 🔴 | PAY-D01 回收单价 | AO 101042 道具1218 类别unknown -> R2074 实际单价[{"item": "1008", "min": 20, "max": 20, "type": "1"}]；规则未核，须补真实用途链；总敞口未核（无可核查存量） |
| 🔴 | PAY-F01 提单对账 main/other | AO 101042（AO-09/10b独立提单）：缺有效已提单/同窗同服单；附属项也逐个列出 |
| 🟡 | PAY-B02 bp配套 | AO 101042：[] |
| 🟡 | PAY-B02 daily配套 | AO 101042：[] |
| 🟡 | PAY-B04 上期对比未核 | 未传--prev-group，缺上期同玩法对比；不据此报完全覆盖 |
| 🟡 | PAY-F02 提单窗口未核 | 未给101042绝对排期，仅证明该AO有未过期的有效单，不能宣称本期起止核对通过；补--schedule-json |
| ✅ | PAY-B03 上期同玩法差异 | AO 101042：[] |
| ✅ | PAY-C01 本服榜结算放行 | AO 101042 Type=86 ServerRank=[('ActvMarble', '2033')]；缺放行0（四条路径均有case）；证据server/GameServer.Hotfix/ServerActivityMeta/ServerActivityRankMeta.cs@482c26fa931e4087559eef5e1ae01c7bd8553288 |
| ✅ | PAY-E00 读取基准 | 全部配置及Server代码读取固定commit 482c26fa931e4087559eef5e1ae01c7bd8553288；不读取工作区作为存在性依据 |