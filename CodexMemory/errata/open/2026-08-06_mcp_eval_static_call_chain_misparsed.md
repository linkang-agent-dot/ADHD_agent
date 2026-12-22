# Unity MCP eval 静态方法返回值链被误解析

- 日期：2026-08-06
- 场景：尝试 `WndMgr.GetByTypeName(...).gameObject.name` 读取活动 UI 根节点。
- 现象：反射派发器错误地在静态类型 `UI.WndMgr` 上查找 `gameObject`，报 MissingMemberException。
- 原因：轻量 eval 解析器未正确处理带字符串参数的静态调用后继续成员链。
- 正确做法：用 `invoke-chain` 分步骤调用静态方法再读成员，或通过允许多命令/变量的 probe/feval 工具处理。
- 防复发：MCP eval 对“方法调用返回值继续链式取成员”不稳定，改用明确的链式调用接口。

- 再犯 2026-08-14：表达式 WndMgr.GetByTypeName(...).IsActive 被错误解析为在 WndMgr 类型上读 IsActive，返回 MissingMemberException。

- 再犯 2026-08-26：Unity HTTP eval 读取 UI.UIHeroClub.I.GameObject 报 MissingMemberException

- 再犯 2026-08-27：批量脚本五个样本均在Hide布尔单参处抛ContainsGenericParameters异常

- 再犯 2026-08-27：WndMgr.GetByTypeName后读取IsActive仍在UI.WndMgr类型查找并报MissingMemberException

- 再犯 2026-08-28：尝试用eval执行WndMgr.Get(typeof(UIItemReceive))，解析器报无法解析typeof

- 再犯 2026-08-31：尝试通过 eval 调 GameObject.SendMessage 并内联 new PointerEventData 时，表达式解析器报无法解析字面量 new。
