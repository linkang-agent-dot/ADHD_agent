# GRFal rescue 脚本不支持 help 且旧 async 端点已退役

- 日期：2026-10-31
- 现象：grfal_rescue.py --help 将 help 当任务 ID 查询旧 async/status 并返回410
- 根因：脚本用 sys.argv 而非 argparse，仍访问已退役端点
- 处理：先读脚本，任务状态改用现行 api/tasks，未尝试绕过安全拦截
- 状态：已修正
