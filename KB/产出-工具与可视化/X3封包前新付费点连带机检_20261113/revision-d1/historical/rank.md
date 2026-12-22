# X3 节日封包前机检 — AO 101042 @ c8e31bf9208494981b597953e525e22438a76168

**BLOCK 9 · WARN 5 · OK 1**

读取基准：c8e31bf9208494981b597953e525e22438a76168 -> c8e31bf9208494981b597953e525e22438a76168；配置及Server代码均来自该tip，iGame仅GET。

| | 检查项 | 结论 |
|---|---|---|
| 🔴 | PAY-A01 cumulative | 6个在售真金Pack，但范围内没有cumulative AO，无法计入本节日该类进度 |
| 🔴 | PAY-A01 daily | 6个在售真金Pack，但范围内没有daily AO，无法计入本节日该类进度 |
| 🔴 | PAY-B01 主玩法累充承接 | AO 101042 Content=8511：真金Pack 212102,212104,212106,212108,212110,212112；对应累充且纳入白名单/全局900无 |
| 🔴 | PAY-C01 本服榜结算放行 | AO 101042 Type=86 ServerRank=[('ActvMarble', '2033')]；缺放行CheckCanHaveRank,HandleActivityRankInfo,SendActivityRankReward,DeleteActivityRankInfo；证据server/GameServer.Hotfix/ServerActivityMeta/ServerActivityRankMeta.cs@c8e31bf9208494981b597953e525e22438a76168 |
| 🔴 | PAY-D01 回收单价 | AO 101042 道具1214 类别draw -> R2022 实际单价[{"item": "1002", "min": 100, "max": 100, "type": "1"}]；规则{'1002': 1}；总敞口未核（无可核查存量） |
| 🔴 | PAY-D01 回收单价 | AO 101042 道具1215 类别exchange -> R2072 实际单价[{"item": "1008", "min": 5, "max": 5, "type": "1"}]；规则{'11001': 1}；总敞口未核（无可核查存量） |
| 🔴 | PAY-D01 回收单价 | AO 101042 道具1217 类别draw -> R2073 实际单价[{"item": "1008", "min": 50, "max": 50, "type": "1"}]；规则{'1002': 1}；总敞口未核（无可核查存量） |
| 🔴 | PAY-D01 回收单价 | AO 101042 道具1218 类别exchange -> R2074 实际单价[{"item": "1008", "min": 20, "max": 20, "type": "1"}]；规则{'11001': 1}；总敞口未核（无可核查存量） |
| 🔴 | PAY-F01 提单对账 main/other | AO 101042（AO-09/10b独立提单）：缺有效已提单/同窗同服单；附属项也逐个列出 |
| 🟡 | PAY-B02 bp配套 | AO 101042：[] |
| 🟡 | PAY-B02 daily配套 | AO 101042：[] |
| 🟡 | PAY-B03 上期同玩法差异 | AO 101042：[{"ao": "101030", "present": ["bp", "cumulative", "daily"], "previous_only": ["daily", "bp", "cumulative"]}] |
| 🟡 | PAY-F02 提单窗口未核 | 未给101042绝对排期，仅证明该AO有未过期的有效单，不能宣称本期起止核对通过；补--schedule-json |
| 🟡 | PAY-F03 历史后台边界 | 历史回归按完整留存列表createdAt截断，不重建已删除单或历史状态；此限制不能充当当时已部署的证据 |
| ✅ | PAY-E00 读取基准 | 全部配置及Server代码读取固定commit c8e31bf9208494981b597953e525e22438a76168；不读取工作区作为存在性依据 |