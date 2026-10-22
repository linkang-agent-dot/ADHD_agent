# client.py invoke参数格式仍凭记忆猜测

- 日期：2026-08-27
- 现象：传入完整JSON类型数组后仍被当成一个类型名解析并报TypeAccessException
- 根因：没有先查看当前client.py invoke子命令帮助，误以为arg-types接收JSON数组
- 处理：立即查看invoke --help并严格使用当前版本声明的参数格式
- 状态：已修正
