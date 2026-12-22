# 原报告source_bundle本地路径与bundle索引逻辑路径需规范化

- 日期：2026-11-19
- 现象：多rig r2准备按report source_bundle字符串查cabmap发生StopIteration
- 根因：报告是本地bundle路径而索引是install_time_pack逻辑路径，直接整串匹配错误
- 处理：按已观察bundle文件名唯一匹配并核源SHA，禁止硬猜cab
- 状态：已修正

- 再犯 2026-11-21：只读预检在stage原生束查找时StopIteration
