# DisplayKeySaveRunner经Editor HTTP调用卡住不落盘

- 日期：2026-08-25
- 现象：MCP invoke TFW.DisplayKeySaveRunner.SaveRuntimePathAssets 长时间无返回，后续ping也排队；Path_Video未更新且无SaveRunner日志
- 根因：SaveRuntimePathAssets 内部打开EditorWindow并AssetDatabase.Refresh，经Editor HTTP主线程调用可能阻塞HTTP请求链
- 处理：确认单条生成结果后仅补对应Path_*.asset映射；后续优先由用户点Unity菜单或用非HTTP编辑器自动化验证官方全量Save
- 状态：已修正
