# Errata README 路径误判

- 日期：2026-08-07
- 任务：记录用户纠错
- 现象：尝试读取 `errata/open/README.md`，工具报文件不存在。
- 根因：误以为 README 位于 open 子目录；实际位于 `errata/README.md`。
- 处理：改读正确路径，并按其字段要求写入纠错记录。
- 状态：open


- 再犯 2026-09-02：首次按 C:\Users\\linkang\\AppData\\Local\\Unity\\Editor.log 读取，文件不存在
