# OpenCV 直接读取中文路径导致动态卡规格脚本失败

- 日期：2026-08-11
- 任务：并行把柳柳两条动态卡重输出为 1360×2048 正式规格
- 现象：`cv2.imread(str(path))` 在 Windows 中文路径上返回 `None`，脚本随即报 `FileNotFoundError`，首轮没有生成 FINAL。
- 根因：OpenCV Windows 文件接口对 Unicode 路径支持不稳定；脚本直接把中文路径交给 `imread` / `VideoCapture`。
- 处理：静态图改为 `np.fromfile + cv2.imdecode`；视频若路径含非 ASCII 字符，先复制到系统临时英文路径读取，处理后自动清理临时目录。首轮未产出坏文件，修复后以新 task ID 重新并行执行。
- 状态：已修正
