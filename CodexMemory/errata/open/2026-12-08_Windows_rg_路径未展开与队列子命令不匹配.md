# Windows rg 路径未展开与队列子命令不匹配

- 日期：2026-12-08
- 现象：rsync-free R10 只读排查：rg 路径带通配符 os error 123，队列 status 不存在
- 根因：把文件名通配符放在路径位置，未核 CLI argparse 子命令
- 处理：文件名用目录加 -g，队列按已读 README 使用 board 或 check
- 状态：已修正
