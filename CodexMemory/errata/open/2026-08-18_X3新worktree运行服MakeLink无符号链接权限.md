# X3新worktree运行服MakeLink无符号链接权限

- 日期：2026-08-18
- 现象：python MakeLink.py在Windows报WinError 1314，Resource/ProtoGen等链接未建立
- 根因：当前终端未启用Developer Mode/管理员符号链接权限，os.symlink不可用
- 处理：不提权，按MakeLink.py同一映射用PowerShell Directory Junction建立目录链接后再编译
- 状态：已修正

- 再犯 2026-08-31：提交6个互动视频时质量钩子识别3个SBS为24fps、1个视频码率超限；自动转码完成后替换源文件报WinError 5拒绝访问

- 再犯 2026-10-29：在隔离 worktree 运行 ScanTID 扫描时因 xlwt 模块未安装，尚未进入重复码验证。

- 再犯 2026-12-03：计划将大模型文件放 E 且以 C 文件软链接导入，E 盘临时探针 os.symlink 返回 WinError 1314。

- 再犯 2026-12-12：Windows symlink 返回 WinError 1314，表代码生成器缺 ProtoGen 路径仍返回 exit 0，客户端引用共享工作区旧 SDK 产生基线错误

- 再犯 2026-12-16：运行环境复制报 WinError 3，旧 ProtoGen.previous-junction 没有目标
