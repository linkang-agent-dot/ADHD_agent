# Unity全量导入产生大批meta尾空格阻断后续合并

- 日期：2026-08-24
- 现象：首轮Unity导入后仅清理了mp4.meta，随后git merge origin/dev_festival被大量UI图片meta本地改动阻断
- 根因：低估Unity AssetPostprocessor会重写所有导入资产meta的空字段尾空格，清理范围按媒体类型缩得过窄
- 处理：merge已安全中止；stash保护用户改动后，以git diff --ignore-space-at-eol机械识别纯尾空格噪音，精确恢复这些文件再重试
- 状态：已修正
