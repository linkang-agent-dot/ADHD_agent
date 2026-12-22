# Windows PATH 的 dws 撞名网站工具

- 日期：2026-12-07
- 现象：直接 dws chat message list 命中网站部署 CLI，返回 Unknown arguments。
- 根因：PATH 的 dws.ps1 与钉钉 dws 命令重名。
- 处理：查监控脚本既有路径 C:/Users/linkang/bin/dws.exe，先读真实子命令 help 再调用。
- 状态：已修正
