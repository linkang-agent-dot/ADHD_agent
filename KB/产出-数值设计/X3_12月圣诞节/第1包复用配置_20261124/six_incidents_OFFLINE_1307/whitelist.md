# X3 节日封包前机检 — AO 108204,100614,100646,100647,100648,100649,100650,100651,100660,100661,100662 @ 02140f49dbbb018e1e04f0c25ec289da7734992e

**BLOCK 11 · WARN 1 · OK 1**

读取基准：02140f49dbbb018e1e04f0c25ec289da7734992e -> 02140f49dbbb018e1e04f0c25ec289da7734992e；配置及Server代码均来自该tip，iGame仅GET。

| | 检查项 | 结论 |
|---|---|---|
| 🔴 | PAY-A01 daily | 3个在售真金Pack，但范围内没有daily AO，无法计入本节日该类进度 |
| 🔴 | PAY-A02 cumulative | AO 100614：在售同窗/待核窗Pack 3，缺白名单 820029，显式豁免0（逐项原因见JSON） |
| 🔴 | PAY-A02 cumulative | AO 100650：在售同窗/待核窗Pack 3，缺白名单 820029，显式豁免0（逐项原因见JSON） |
| 🔴 | PAY-A02 cumulative | AO 100651：在售同窗/待核窗Pack 3，缺白名单 820029，显式豁免0（逐项原因见JSON） |
| 🔴 | PAY-A02 cumulative | AO 100660：在售同窗/待核窗Pack 3，缺白名单 820029，显式豁免0（逐项原因见JSON） |
| 🔴 | PAY-A02 cumulative | AO 100661：在售同窗/待核窗Pack 3，缺白名单 820029，显式豁免0（逐项原因见JSON） |
| 🔴 | PAY-A02 cumulative | AO 100646：在售同窗/待核窗Pack 3，缺白名单 820029，显式豁免0（逐项原因见JSON） |
| 🔴 | PAY-A02 cumulative | AO 100647：在售同窗/待核窗Pack 3，缺白名单 820029，显式豁免0（逐项原因见JSON） |
| 🔴 | PAY-A02 cumulative | AO 100648：在售同窗/待核窗Pack 3，缺白名单 820029，显式豁免0（逐项原因见JSON） |
| 🔴 | PAY-A02 cumulative | AO 100649：在售同窗/待核窗Pack 3，缺白名单 820029，显式豁免0（逐项原因见JSON） |
| 🔴 | PAY-F00 数据未核 | iGame快照必须complete=true、orders数组；禁止把部分分页当缺单 |
| 🟡 | PAY-A03 售卖窗口未核 | AO 100614,100646,100647,100648,100649,100650,100651,100660,100661 缺绝对排期，未用未知窗口排除任何包；补--schedule-json后可消除跨期误报 |
| ✅ | PAY-E00 读取基准 | 全部配置及Server代码读取固定commit 02140f49dbbb018e1e04f0c25ec289da7734992e；不读取工作区作为存在性依据 |