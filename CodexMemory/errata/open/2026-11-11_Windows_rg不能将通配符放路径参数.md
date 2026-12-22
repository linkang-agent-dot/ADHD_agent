# Windows rg不能将通配符放路径参数

- 日期：2026-11-11
- 现象：老虎机验收搜索UISlotMachine*.cs时将通配符写入路径导致os error123。
- 根因：忽略已知rg路径通配符规则。
- 处理：后续使用rg -g UISlotMachine*.cs 搜索真实SlotMachine目录。
- 状态：已修正
