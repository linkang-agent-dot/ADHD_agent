# X3新worktree运行服MakeLink无符号链接权限

- 日期：2026-08-18
- 现象：python MakeLink.py在Windows报WinError 1314，Resource/ProtoGen等链接未建立
- 根因：当前终端未启用Developer Mode/管理员符号链接权限，os.symlink不可用
- 处理：不提权，按MakeLink.py同一映射用PowerShell Directory Junction建立目录链接后再编译
- 状态：已修正
