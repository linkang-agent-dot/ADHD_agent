# Unity batchmode 的 WaitForEndOfFrame 不用于验收气泡定位

- 日期：2026-12-11
- 现象：原生气泡已收到点击，批处理 DX11 中定位任务仍不执行
- 根因：正常图形 PlayerLoop 并不表示 WaitForEndOfFrame 在编辑器批处理时可用，和 UPM/程序集依赖无关
- 处理：仅 Application.isBatchMode 走 LastPostLateUpdate，正常模式原样；核实际截图和日志
- 状态：已修正
- 强制新建理由：误匹配无UPM微型工程；本次是标准工程已运行后协程执行时机差异，不是缺依赖
