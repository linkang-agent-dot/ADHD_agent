# Datain异常文本回显URL中的API Key

- 日期：2026-09-01
- 现象：query_trino.py 连接超时时 requests 异常包含带 api_key 查询参数的完整URL，原样输出会泄露凭证
- 根因：Datain脚本把API Key放入URL query，异常处理未对URL凭证脱敏
- 处理：后续命令输出进入模型前统一正则替换 api_key 参数；基础脚本应在异常打印前脱敏；通知用户轮换已暴露的APP KEY
- 状态：open
- 强制新建理由：与已有条目仅同属Datain API Key；已有条目是环境变量未加载，本条是异常URL回显导致的凭证泄露，根因与修法不同

- 再犯 2026-10-29：query_trino.py 在 502 错误时把含 api_key 参数的请求 URL 直接打印到工具输出。

- 再犯 2026-10-31：前一次exec已加载API_KEY，后续独立exec直接调用Datain提示未配置
