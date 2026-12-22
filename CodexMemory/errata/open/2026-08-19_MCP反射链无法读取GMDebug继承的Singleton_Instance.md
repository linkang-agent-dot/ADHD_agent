# MCP反射链无法读取GMDebug继承的Singleton Instance

- 日期：2026-08-19
- 现象：invoke-chain从GMDebug.GMDebug读取Instance时报MissingMemberException
- 根因：Instance定义在泛型Singleton基类，当前MCP反射GetMember未解析继承静态成员
- 处理：读取GMDebug公开命令分发接口，改从可直接访问的静态/公开入口执行，不再猜继承成员
- 状态：已修正

- 再犯 2026-08-19：改用eval表达式访问GMDebug.Instance仍被ExpressionDispatcher拆为反射链并报同一MissingMemberException

- 再犯 2026-08-20：invoke-chain从GMDebug.GMDebug取继承的Singleton Instance，MCP反射器仅查声明成员而报MissingMember

- 再犯 2026-11-16：GMDebug.Instance DispatchGM通过HTTP eval报MissingMemberException
