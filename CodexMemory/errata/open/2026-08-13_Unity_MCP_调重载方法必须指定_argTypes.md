# Unity MCP 调重载方法必须指定 argTypes

- 日期：2026-08-13
- 现象：调用 GameObject.GetComponent(string) 时因 3 个重载触发 AmbiguousMatchException
- 根因：DebugMCP 反射调用未显式提供参数类型，无法自动选择重载
- 处理：对重载方法调用补充 argTypes=System.String，或改用静态测试桥
- 状态：已修正

- 再犯 2026-08-13：给 OpenActivityPanel 传 System.Int32 后报方法不存在，前次不指定类型可成功

- 再犯 2026-08-19：用eval调用CalculateTransformPath并传入GameObject.Find嵌套表达式解析失败；GetComponent字符串重载出现AmbiguousMatchException

- 再犯 2026-08-19：GetComponent字符串调用触发 AmbiguousMatchException，候选含泛型、Type、String 三个重载

- 再犯 2026-09-01：反射调用GameObject.GetComponent时即使传了字符串实参仍报3个重载AmbiguousMatchException
