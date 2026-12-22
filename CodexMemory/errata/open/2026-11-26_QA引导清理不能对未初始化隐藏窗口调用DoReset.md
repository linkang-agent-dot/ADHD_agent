# QA引导清理不能对未初始化隐藏窗口调用DoReset

- 日期：2026-11-26
- 现象：新QA跳过引导后CloseGuide(true)在mGuideArrow.Hide空引用
- 根因：复制旧QA清场脚本，忽略新QA窗口未初始化的差异
- 处理：仅对活动窗口CloseGuide(false)，不走未初始化DoReset；读取余额后继续，不重复GM发放
- 状态：已修正

- 再犯 2026-12-16：新 QA 已跳过引导后旧脚本在 DoReset 抛空引用
