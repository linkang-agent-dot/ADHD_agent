# 反射测试用 Type.GetType 未绑定已加载程序集实例

- 日期：2026-08-20
- 现象：依赖和测试程序集 LoadFrom 后仍用 Type.GetType(程序集限定名)，Windows PowerShell 报找不到 MemorialCardSpriteLoaderTests
- 根因：LoadFrom 上下文下按名称重新绑定不可靠，丢弃了 LoadFrom 的 Assembly 返回值
- 处理：保留测试程序集 Assembly 实例，直接 assembly.GetType(...) 获取类型
- 状态：已修正
