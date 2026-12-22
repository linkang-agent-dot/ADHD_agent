# 纪念卡图片修复只验 Editor 未闭环 Android 包内加载

- 日期：2026-08-20
- 现象：静态路径、DisplayKey、Resources.Load 在 Unity Editor 均通过，但用户反馈 Android 真机图片仍不显示。
- 根因：上一轮把编辑器运行时与 Git 路径存在当成 Android 生效证据，未确认 QA 实际提交、APK/Bundle 资源收录以及真机加载日志。
- 处理：Android 资源问题必须补齐三层新鲜证据：目标构建分支包含修复提交、产物内含目标资源、adb 真机日志确认实际加载分支与失败点；三层未齐不得宣称修复完成。
- 状态：已修正

- 再犯 2026-11-17：DW原资源图解析将unity default resources当外部CAB查询，KeyError停止
