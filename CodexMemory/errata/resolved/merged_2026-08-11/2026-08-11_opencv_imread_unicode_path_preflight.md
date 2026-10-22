# OpenCV imread 中文路径未预检导致确定性脚本首跑失败

- 日期：2026-08-11
- 任务：动态纪念卡正式规格重输出
- 现象：用户要求 supplied script exactly once；脚本内部 `cv2.imread(str(path))` 在当前 Windows 编码环境无法读取中文路径，唯一一次运行以 `FileNotFoundError` 失败。
- 根因：执行前虽确认文件存在并阅读了脚本，却未识别 `cv2.imread` 的 Windows 中文路径兼容风险，也未先把输入复制到 ASCII 临时路径。
- 处理：任务按“脚本只跑一次”要求停止并标记 postprocess 失败，不擅自第二次执行。以后凡一次性确定性媒体脚本包含 `cv2.imread/imwrite`，首跑前先做中文路径兼容预检；必要时预先 staging 到 ASCII 临时路径并让最终输出仍写目标路径。
- 状态：已修正
