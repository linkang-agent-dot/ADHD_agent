# 纪念卡重格式化脚本无法读取中文路径

- 日期：2026-08-11
- 任务：用 `memorial_dynamic_reformat.py` 把柳柳动态卡重输出为 1360×2048 正式规格。
- 现象：脚本仅执行一次后，`cv2.imread(str(args.static))` 将中文路径乱码化并返回 `None`，随后抛出 `FileNotFoundError`，未生成 FINAL。
- 根因：当前 Windows/OpenCV 组合下 `cv2.imread` 对含中文字符路径不可靠；脚本未使用 `np.fromfile + cv2.imdecode` 的 Unicode-safe 读法。
- 处理：遵守任务“脚本只运行一次”的硬约束，没有重跑；任务标记 failed。后续应先修脚本为 Unicode-safe 读图，再由主对话新派任务。
- 状态：open

- 再犯 2026-08-11：cv2.imread 读中文路径返回 None

- 再犯 2026-08-27：同一QA脚本后续发现cv2.imwrite对中文目录静默返回false，联系表未落盘。

- 再犯 2026-08-28：文件存在但cv2.imread对含中文路径返回None
