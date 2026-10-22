# Unity标题等待条件漏判busy状态

- 日期：2026-08-26
- 现象：等待条件只排除Completing Domain和Compiling Scripts，把拷贝热更代码 (busy...)误判为READY
- 根因：就绪条件采用不完整的阶段黑名单
- 处理：就绪必须同时排除busy/Compiling/Completing，并要求标题回到client -常态
- 状态：已修正
