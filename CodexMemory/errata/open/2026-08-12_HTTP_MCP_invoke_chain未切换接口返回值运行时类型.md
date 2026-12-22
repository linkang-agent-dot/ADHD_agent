# HTTP MCP invoke-chain未切换接口返回值运行时类型

- 日期：2026-08-12
- 任务：通过invoke-chain调用MemorialCardMeta.SetUpgradeTestState
- 现象：GetMeta之后下一步仍按Logic.ClientPlayer查SetUpgradeTestState，MissingMethodException
- 根因：ReflectionDispatcher链式调用没有以接口方法返回对象的实际类型继续解析
- 处理：新增Editor-only窄探针封装准备卡87与打开详情页，再用HTTP MCP直接调用静态探针
- 状态：open
- 强制新建理由：true
- 再犯 2026-08-12：重置赛米拉/柳柳两张纪念卡时，虽已读到本条记录，仍先尝试 `Logic.G.Player → GetMeta → SetUpgradeTestState` 链，桥再次把后续方法解析在 `Logic.G` 上并报 `MissingMethodException`。此后必须直接调用已编译的静态窄探针，或先补探针静态方法，禁止再试该链。

- 再犯 2026-08-28：invoke-chain 调用 GameObject.FindByFullPath 报 MissingMethodException

- 再犯 2026-09-01：调用带两个可选参数的 ShowMechaSkinStory 时只传必填 int，反射按单参签名查找并报 MissingMethodException

- 再犯 2026-09-01：用client.py eval执行Logic.G.Player.GetMeta链式表达式，反射器将GetMeta落到Logic.G类型并报MissingMethodException
