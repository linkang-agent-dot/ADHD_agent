# rg 在 Windows 绝对路径中使用通配符失败

- 日期：2026-08-10
- 任务：查找 x3-media 动态卡面视频说明
- 现象：命令将 `C:\...\references\*.md` 直接作为 rg 路径，报“文件名、目录名或卷标语法不正确”。
- 根因：Windows 下 rg 不展开该绝对路径通配符。
- 处理：直接把 `references` 目录作为搜索根，或用 `-g '*.md'` 过滤；后续不在 rg 路径参数中写 Windows 通配符。
- 状态：open


- 再犯 2026-11-09：TgsHelper*.cs作为rg路径报os error123
