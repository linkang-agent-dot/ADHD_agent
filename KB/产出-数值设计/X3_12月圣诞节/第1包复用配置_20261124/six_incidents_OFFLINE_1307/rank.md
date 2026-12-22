# X3 节日封包前机检 — AO 101042 @ c8e31bf9208494981b597953e525e22438a76168

**BLOCK 9 · WARN 3 · OK 1**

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
| 🔴 | PAY-F00 数据未核 | iGame快照必须complete=true、orders数组；禁止把部分分页当缺单 |
| 🟡 | PAY-B02 bp配套 | AO 101042：[] |
| 🟡 | PAY-B02 daily配套 | AO 101042：[] |
| 🟡 | PAY-B03 上期同玩法差异 | AO 101042：[{"ao": "101030", "present": ["bp", "cumulative", "daily"], "previous_only": ["daily", "bp", "cumulative"]}] |
| ✅ | PAY-E00 读取基准 | 全部配置及Server代码读取固定commit c8e31bf9208494981b597953e525e22438a76168；不读取工作区作为存在性依据 |