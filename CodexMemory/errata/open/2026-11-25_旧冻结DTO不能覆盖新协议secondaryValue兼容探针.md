# 旧冻结DTO不能覆盖新协议secondaryValue兼容探针

- 日期：2026-11-25
- 现象：扩展BSON探针到事件field5时M1 DLL没有secondaryValue编译失败
- 根因：M1冻结DTO仍旧valueAfter字段，本轮协议已重命名
- 处理：不以旧DLL测试新事件，等待本轮真实新DLL后统一编译探针与服务测试
- 状态：已修正
