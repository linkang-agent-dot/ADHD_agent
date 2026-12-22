# 日报数据查询漏载用户级DATAIN_API_KEY

- 日期：2026-11-21
- 现象：首次查询脚本报缺DATAIN_API_KEY
- 根因：自行猜测环境变量名而未复用现役日报wrapper加载逻辑
- 处理：按run_blackfriday_daily.ps1读取User环境的DATAIN_API_KEY，再查询且不打印密钥
- 状态：已修正
