# UnityPy外部引用对象不能用vars读取

- 日期：2026-11-20
- 现象：原材质只读检查对FileIdentifier调用vars，因对象为slots结构报TypeError。
- 根因：先确认了类型名但未确认其支持__dict__。
- 处理：改用dir列出真实可用属性，再读取path字段；不假定第三方对象都有__dict__。
- 状态：已修正
