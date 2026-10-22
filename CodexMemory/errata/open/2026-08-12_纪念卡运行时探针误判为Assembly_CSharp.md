# 纪念卡运行时探针误判为Assembly-CSharp

- 日期：2026-08-12
- 任务：调用SamiraMemorialCardRuntimeProbe重置卡等级
- 现象：HTTP invoke返回TypeAccessException无法解析UI.SamiraMemorialCardRuntimeProbe, Assembly-CSharp；未执行重置
- 根因：探针位于Assets/Scripts/GameMainLogic.asmdef作用域，实际程序集是GameMainLogic而非Assembly-CSharp
- 处理：读取最近父级asmdef确认程序集名，改用UI.SamiraMemorialCardRuntimeProbe, GameMainLogic调用
- 状态：open
- 强制新建理由：true
