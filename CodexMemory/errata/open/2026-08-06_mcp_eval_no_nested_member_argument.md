# Unity MCP eval 不支持复杂成员表达式作调用参数

- 日期：2026-08-06
- 场景：把 `RewardInfos[81901].IDs[0]` 直接作为 `CReward.I(...)` 的参数。
- 现象：表达式解析器报 FormatException，无法解析嵌套成员字面量。
- 原因：EditorDebugMCP 的轻量表达式语法不等同完整 C#，调用参数不支持该复杂链。
- 正确做法：分两次求值：先读取 ID，再把得到的常量传给下一次 `CReward.I(<id>)`；复杂链使用 invoke-chain。
- 防复发：MCP eval 遇到嵌套调用参数时拆成原子步骤，不假设支持完整 C# 语法。

- 再犯 2026-08-13：用 typeof(UI.UIActvVoyage) 作为 eval 参数时表达式解析器报无法解析 typeof

- 再犯 2026-08-13：用 mRoot!=null&&mRoot.activeSelf 查询反馈状态时报 FormatException 无法识别字符 !

- 再犯 2026-08-17：FindObjectOfType(typeof(UI.UIActvVoyage))解析报FormatException

- 再犯 2026-08-24：用client.py eval设置PackageManager.Client.LogLevel时，解析器在等号处FormatException

- 再犯 2026-09-01：用 CShopItemCfg.I(1661001).Price 反查运行时价格时报 TypeAccessException，无法解析类型起点。

- 再犯 2026-09-01：用 eval 直接设置 LocalizationMgr.CurrentLanguage 时解析器拒绝等号赋值

- 再犯 2026-09-01：client.py eval执行Logic.G.Player == null，ExpressionParser在等号处报FormatException
