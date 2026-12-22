# AWM官方技能zip读取遇到curl TLS35

- 日期：2026-11-18
- 现象：从手册指定的https://awm.tap4fun.com/skill/awm.zip只读取官方说明，curl返回35，未取得文件。
- 根因：当前curl TLS握手失败，尚未定位；不应据此断言AWM任务接口不可用。
- 处理：保持证书校验，改用Python标准TLS客户端读取同一官方URL；AWM已认证CLI与KB接管文档继续作为真机接口依据，不加insecure参数。
- 状态：已修正

- 再犯 2026-11-19：独立curl到awm.tap4fun.com根地址也在8秒连接阶段超时，connect/appconnect均0；没有提交设备任务。
