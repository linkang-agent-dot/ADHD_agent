# Playwright临时目录父路径须先创建

- 日期：2026-11-21
- 现象：新SS验收批使用E私有中间目录，首次local在BrowserType.launch的mkdtemp报ENOENT，原媒体构建已PASS。
- 根因：流水线将TEMP/TMP指向evidence/browser-temp但未先创建父目录；此前批路径存在掩盖了前置条件。
- 处理：保留首次FAIL回执与日志，确认确缺目录后仅补建该目录；保持已apply/已build结果，重跑local与全站local，不重apply/重构建/抢发。新私有验收目录须在设置TEMP/TMP前创建browser-temp。
- 状态：已修正
