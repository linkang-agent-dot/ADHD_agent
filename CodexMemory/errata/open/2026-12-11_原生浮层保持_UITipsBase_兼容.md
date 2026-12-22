# 原生浮层保持 UITipsBase 兼容

- 日期：2026-12-11
- 现象：充值签到独占提示的首版改了 UIFloatTips 泛型入参，Unity EditMode 测试编译 CS0311
- 根因：已有测试以 UITipsBase<UIFloatTips,string> 读取原生队列，泛型是现有契约
- 处理：保留原生 string 契约，仅在播放器给签到专用文案排独占队列，重新跑官方 Unity batchmode
- 状态：已修正
