# X3 无窗口 Unity 录制期间切 Canvas 尺寸导致自动滚动假留白

- 日期：2026-12-11
- 现象：十日充值签到在 Unity batchmode 里手动滚底正常，实际到账即自动定位后，录制帧底部留白约 230 像素；同套产品代码改为稳定画布后留白消失。
- 根因：录制 helper 只在单帧抓取时临时挂 540x960 RenderTexture，输入/事件时 UGUI 使用 batch 的 640x480 backbuffer，布局阶段和录制阶段不在同一个 viewport。
- 处理：只在隔离 QA batch Play 中，先给真实相机和根 Canvas 配固定 RenderTexture，再执行真实 UI 输入与连续帧抓取；对默认、达标、重新进入分别打印 viewport/map 世界角换算，后两者实际 map 底边与视口底边同为 -486.7。
- 状态：已修正
