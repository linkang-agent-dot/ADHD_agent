# HTTP MCP eval链式实例调用丢失target

- 日期：2026-08-12
- 任务：读取非泛型MemorialCardMeta运行时实例
- 现象：eval链GetMeta(...).GetType().FullName触发Non-static method requires a target
- 根因：ExpressionDispatcher对该链式实例返回值没有正确传递target
- 处理：改用client.py invoke-chain逐步保留target，仍保持HTTP MCP
- 状态：open
- 强制新建理由：true

- 再犯 2026-08-25：GameObject.Find(猜测完整路径).GetInstanceID() 在 Find 返回 null 后继续链式调用，报 Non-static method requires a target
