# 工具定位广扫ProgramFiles碰受保护子目录

- 日期：2026-11-19
- 现象：定位blender.exe时rg扫描Program Files遇Windows Defender拒绝访问，同时已找到D盘工具
- 根因：工具已在D盘目录，附带扫描受保护Program Files产生无关错误
- 处理：使用已找到D:\tools\Blender\blender.exe，后续只在已知工具或缓存窄目录检索
- 状态：已修正
