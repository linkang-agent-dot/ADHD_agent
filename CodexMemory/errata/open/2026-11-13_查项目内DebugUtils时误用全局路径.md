# 查项目内DebugUtils时误用全局路径

- 日期：2026-11-13
- 现象：读取全局DebugUtils及猜测Video分文件、媒体type文档路径失败；首条Coplay execute_code超时，HTTP eval方法链报MissingMember。
- 根因：未先按文件名定位真实项目级入口和成员调用协议。
- 处理：已定位C:/x3-project/.agents/skills/DebugUtils，bootstrap确认21891；改用文档化invoke-chain call/get并先rg文件名定位。
- 状态：已修正
