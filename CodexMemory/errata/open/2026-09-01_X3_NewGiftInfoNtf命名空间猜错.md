# X3 NewGiftInfoNtf命名空间猜错

- 日期：2026-09-01
- 现象：telnet脚本用cspb.NewGiftInfoNtf编译失败，而cspb.GiftInfo可用
- 根因：消息类可能生成在不同命名空间/程序集，按同类命名空间推断
- 处理：先在生成proto C#中定位该消息的真实全名，或通过运行时GiftMeta方法参数反射构造类型
- 状态：已修正
