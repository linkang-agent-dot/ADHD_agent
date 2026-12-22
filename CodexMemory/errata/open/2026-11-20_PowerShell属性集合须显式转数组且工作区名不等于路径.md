# PowerShell属性集合须显式转数组且工作区名不等于路径

- 日期：2026-11-20
- 现象：SS批量原生jobs的native_input实际是工作区修订名；诊断把PSObject.Properties集合直接下标后取到null，Test-Path拒绝空路径。
- 根因：没有区分属性集合索引语义与实际JSON字段含义，未先沿原stage脚本追查路径根。
- 处理：已读现成stage脚本真根E:CompetitorRender/SSCity_01a1f316_20261120/原生输入，改由Python按native_input修订名读每个真实batch.json；55个全部存在且逐组取runs.id，没有把元数据无ID误判为未开始。
- 状态：已修正

- 再犯 2026-11-21：只读检查manifest时把native_input目录当JSON文件读取PermissionError
