# AWM嵌套record不支持通用help开关

- 日期：2026-11-19
- 现象：awm device --help成功列子命令，awm device record --help返回unknown record command，未产生设备操作
- 根因：嵌套record子命令没有通用--help解析，不能把父命令支持help迁移到子命令
- 处理：只按awm skill已列start/stop/ls/get使用；未猜镜像管理命令，未关闭任何会话
- 状态：已修正

- 再犯 2026-11-19：awm device lease --help返回unknown command

- 再犯 2026-11-20：猜awm retry --help返回unknown command，实际子命令rerun

- 再犯 2026-11-20：只读查询尝试awm list --help被拒绝unknown command
