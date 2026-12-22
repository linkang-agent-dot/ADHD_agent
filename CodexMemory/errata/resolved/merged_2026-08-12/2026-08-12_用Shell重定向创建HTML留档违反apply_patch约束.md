# 用Shell重定向创建HTML留档违反apply_patch约束

- 日期：2026-08-12
- 现象：为保存废弃结构稿，用git show管道Set-Content写入HTML
- 根因：把复制Git对象内容当成普通拷贝，忽略Set-Content仍属于文本文件写入
- 处理：后续文本新增修改统一用apply_patch；当前文件只作历史留档并立即通过git diff与脚本校验内容，不再使用Set-Content写文本
- 状态：open

- 再犯 2026-09-01：媒体任务复制参考图后用Set-Content写了tmp_city_ripple_ledger_path.txt

- 再犯 2026-12-15：Set-Content 无 NoClobber
