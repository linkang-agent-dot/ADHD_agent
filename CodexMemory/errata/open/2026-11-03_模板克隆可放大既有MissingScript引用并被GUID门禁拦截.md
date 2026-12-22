# 模板克隆可放大既有MissingScript引用并被GUID门禁拦截

- 日期：2026-11-03
- 现象：R4阶段prefab从现役UIActvTaskTemplate克隆并复制标题，原1处悬空渐变脚本GUID变3处，pre-commit阻断。
- 根因：只核布局绑定，未在克隆后核MissingScript与完整GUID拥有者；现役模板也可能带历史空脚本。
- 处理：查明源模板本就有孤儿GUID，保存已录原prefab，限定清理3个MissingScript块与组件引用后重跑门禁；不跳过GUID检查，明确清理后未运行复验；后续Builder应在保存前检查缺失脚本。
- 状态：已修正
