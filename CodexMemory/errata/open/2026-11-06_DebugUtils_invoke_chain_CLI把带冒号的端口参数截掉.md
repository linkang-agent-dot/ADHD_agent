# DebugUtils invoke-chain CLI把带冒号的端口参数截掉

- 日期：2026-11-06
- 现象：GateAddrList Add的IP:10011经--steps传入后仅存入IP，导致客户端报Gateway endpoint null。
- 根因：client.py链式CLI参数用raw.split冒号，只取第三段，端口被丢弃。
- 处理：改走同一DebugUtils client.http_post的标准/invoke JSON steps数组，args完整传IP:端口并读回确认，不再用CLI冒号语法传含冒号参数。
- 状态：已修正
