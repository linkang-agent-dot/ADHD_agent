# HTTP MCP eval不支持CSharp泛型语法

- 日期：2026-08-12
- 任务：给运行时玩家注入柳柳纪念卡87满级验收态
- 现象：表达式GetMeta<MemorialCardMeta>()在字符<处触发FormatException
- 根因：EditorDebugMCP ExpressionParser不支持泛型调用语法
- 处理：改用非泛型公开入口、invoke链或窄口径Editor调试探针，禁止退回feval
- 状态：open
- 强制新建理由：true

- 再犯 2026-08-12：client.py eval 解析包含 != 的表达式时报无法识别字符

- 再犯（由 2026-08-12_HTTP_MCP_eval链式实例调用丢失target.md 合并，2026-08-12）

- 再犯 2026-08-13：eval PrefabStageUtility.GetCurrentPrefabStage() == null 报无法识别字符 '='

- 再犯 2026-08-19：用 eval 设置 UnityEditor.EditorApplication.isPlaying=false 返回无法识别字符等号

- 再犯 2026-08-19：用多个 Transform child name 加号拼接时 ExpressionParser 报无法识别字符加号

- 再犯 2026-08-20：用 eval 执行 CHeroSkin.I(id) == null / != null 时 ExpressionParser 对等号和感叹号报 FormatException。

- 再犯 2026-08-20：用 eval 设置 UnityEditor.EditorApplication.isPlaying=false 返回无法识别字符等号

- 再犯 2026-08-21：表达式 GetMeta<HeroMeta>() 被 parser 拒绝

- 再犯 2026-08-26：eval --code UnityEditor.EditorApplication.isPlaying = false 返回FormatException，无法识别等号

- 再犯 2026-08-27：PushPopupPackCommon(GetMeta().GetGiftInfoByID()) 报 FormatException

- 再犯 2026-08-28：client.py eval 调用 UI.WndMgr.Show<T>() 返回无法识别字符 <

- 再犯 2026-09-01：client.py eval 调 UnityEngine.Object.FindObjectOfType(typeof(UI.UIActvTaskTemplate)) 返回 FormatException 无法解析 typeof

- 再犯 2026-11-23：4078只读Editor基线查询使用字符串加号拼接，ExpressionParser返回FormatException无法识别加号
