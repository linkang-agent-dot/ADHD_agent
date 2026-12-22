# 只隐藏 UIGMButton 会在主界面再显示时复活

- 日期：2026-12-09
- 现象：录像开始前已隐藏 GM 窗，但活动卡册、战令和开包画面左下出现白色 GM 调试入口。
- 根因：UIMain.OnShown 按 PanelTabRecord.TabIndex.ShowGM 再次派发 WndMgr.Show，单次 Hide 不改可见状态真源。
- 处理：只在 QA 拍摄期间通过桥接临时置 ShowGM=false、关现有窗、截屏逐次检查未激活，结束还原原开关。不改产品代码，不后期盖掉图标。
- 状态：已修正
