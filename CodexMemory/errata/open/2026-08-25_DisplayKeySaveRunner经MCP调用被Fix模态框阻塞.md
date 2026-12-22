# DisplayKeySaveRunner经MCP调用被Fix模态框阻塞

- 日期：2026-08-25
- 现象：invoke长时间无返回且后续ping排队，Unity界面实际弹出Shortcut前先有配置需要重新保存确认流程
- 根因：DisplayKeyPanel.OnEnable调用DisplayKeyGroup.Load，Load末尾Fix发现编辑表与Path运行时表不一致并打开EditorUtility.DisplayDialog；HTTP调用等待人工确认，不是AssetDatabase.Refresh死锁
- 处理：屏幕取证确认模态框后点击确定，让Save继续；以后经MCP打开DisplayKey面板前预期并处理Fix确认框
- 状态：已修正
- 强制新建理由：纠正同轮上一条errata的根因误判：前条写成Refresh阻塞，屏幕取证后证实是Fix模态确认框

- 再犯 2026-12-15：Unity 复编与导表并行，E 盘最低实测 2.61 GiB，导表被磁盘守卫中止
