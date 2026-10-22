# ui_extract 语义拷贝漏掉首个组件导致后处理失败

- 日期：2026-08-12
- 现象：manifest 含 top_bar_frame，但语义拷贝批处理后该源文件不存在，ui_extract_postprocess 仅完成 34/35 并 exit 1。
- 根因：PowerShell ordered map 的首项在本次批量复制中未实际落盘，执行后只核对了复制计数，没有按 manifest 逐项预检源文件。
- 处理：补拷 top_bar_frame，并在重跑后处理前逐项验证 manifest 对应的 _nobg_trimmed.png 全部存在；后续媒体批处理不要只信计数。
- 状态：open
