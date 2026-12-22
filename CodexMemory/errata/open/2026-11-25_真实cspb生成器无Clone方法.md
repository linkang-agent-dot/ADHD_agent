# 真实cspb生成器无Clone方法

- 日期：2026-11-25
- 现象：客户端helper对真实DTO调用Clone导致独立编译CS1061
- 根因：把标准Google.Protobuf DTO克隆API套到项目TFW自定义生成器
- 处理：使用真实IMessage.Encode/Decode round-trip深拷贝，并用真实GameMainLogic与Protobuf引用编译测试，已0错且96断言通过
- 状态：已修正

- 再犯 2026-12-09：分享行只调用 pointerClick 没下发，已领取礼包的灰化逻辑关闭事件后 helper 断言失败
