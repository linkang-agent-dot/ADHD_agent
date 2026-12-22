# x3_gm.py不支持--help会把参数当GM脚本执行

- 日期：2026-08-19
- 现象：调用python x3_gm.py --help后，--help被发送到telnet并触发CompilationErrorException，命令等待超时
- 根因：未先读取脚本参数入口，误按常规CLI猜测其支持--help
- 处理：先Get-Content读取x3_gm.py参数解析，再按其位置参数格式执行GM
- 状态：已修正

- 再犯 2026-08-31：直接传 GMPrintServerActivityByCfgId 105607 被 Telnet 当 C# 脚本解析并报缺少分号
