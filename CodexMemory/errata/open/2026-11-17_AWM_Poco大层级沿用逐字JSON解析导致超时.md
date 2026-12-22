# AWM Poco大层级沿用逐字JSON解析导致超时

- 日期：2026-11-17
- 现象：getplayerid和serverid成功，但Dump收到131072字节后超时；不能据此判手机无Unity层级
- 根因：旧pocorpc最小客户端为兼容中文字符长度前缀，对每个字节截断反复json.loads，复杂层级触发高开销
- 处理：仅在本地诊断适配中改每次recv后JSONDecoder.raw_decode判完整JSON、UTF8字节正确消费、16MB上限；本轮大Dump成功，未改产品或绕过AgentUI debug_only。复用说明在X3云Unity接入_20261117/Codex_行军套装实测补充_20261117.md
- 状态：已修正
