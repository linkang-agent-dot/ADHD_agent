# 紧边Sprite解码图尺寸不能按m_Rect当画布

- 日期：2026-11-19
- 现象：P&S原Sprite解码57x67而m_Rect59x67，渲染前断言阻止错误对齐。
- 根因：Unity紧边网格导出按mesh边界裁切，m_Rect含未绘制留白，pivot比例不能直接套解码图。
- 处理：按原Mesh顶点bounds与PPU定位，核解码尺寸等于mesh边界；不缩放或裁丢来凑m_Rect。
- 状态：已修正
