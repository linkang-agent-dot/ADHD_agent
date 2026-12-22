# 骨骼时钟验收必须包含原Timeline clip TimeScale和ClipIn

- 日期：2026-11-20
- 现象：2009全段原生采齐后，验收脚本按Timeline减start直接比Spine TrackTime误判；源Spine clip m_TimeScale本来为0.7。
- 根因：自行假设所有原clip speed1，忽略已有原序列化JSON的m_TimeScale/m_ClipIn。
- 处理：从原SpineAnimationStateTrack.m_Clips直接读取start/timeScale/clipIn，按真实源时钟公式逐帧比对，1e-5容差不变。宿主APK、原帧、原bundle全部不改；2008首帧0.333错误仍不放行。交付记录明确原clip0.7保留，GIF全局原速。
- 状态：已修正
