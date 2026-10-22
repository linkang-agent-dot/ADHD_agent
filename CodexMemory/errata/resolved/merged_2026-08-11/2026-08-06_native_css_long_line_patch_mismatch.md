# 原生 CSS 长行补丁再次失配

- 日期：2026-08-06
- 任务：至尊皮肤 Demo 最终交互收口
- 现象：替换压缩 CSS 与 HTML 长行时，`apply_patch` 上下文校验连续失败；随后误把 README 位置写成 `errata/open/README.md`。Chrome 无头截图命令返回前进程仍在落盘，紧接着 `Get-Item` 产生“文件不存在”的假失败，实际数秒后图片均成功写出。
- 根因：对压缩长行使用大段精确替换过于脆弱，同时未先核对 errata 目录结构。
- 处理：拆分补丁；CSS 只在文件末尾追加更高优先级覆盖，HTML 使用更小锚点修改；errata 模板从 `errata/README.md` 读取。截图生成与文件检查拆成两次命令，避免 Chrome 子进程异步落盘竞态。
- 状态：open，待本轮 Demo 验证通过后复核。
