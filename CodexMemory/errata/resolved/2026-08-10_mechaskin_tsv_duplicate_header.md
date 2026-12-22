# `Mecha__MechaSkin.tsv` 无法直接 `ConvertFrom-Csv`

- 日期：2026-08-10
- 任务：盘点海妖皮肤资源字段
- 现象：将远端 TSV 文本传给 PowerShell `ConvertFrom-Csv -Delimiter tab` 时提示成员 `cs` 重复。
- 根因：X3 导表 TSV 含多行元数据表头，其中字段类型/端标记行存在重复值，不能把第一行直接当唯一属性名解析。
- 处理：改为先查看前几行确定真正字段名行，再按列序号拆分目标字段和数据行。
- 状态：open

- 再犯 2026-08-14：使用 -split tab,-1后访问第5列得到null。

- 复核：LESSONS 已收录，计入再犯（2026-08-14 周蒸馏）

- 再犯 2026-08-17：用 -like ID`t* 定位TSV表头时没有命中，后续对null调用Split并产生错误。

- 再犯 2026-11-02：对主仓MechaSkin__MechaSkin.tsv只读失败，未修改任何源。
