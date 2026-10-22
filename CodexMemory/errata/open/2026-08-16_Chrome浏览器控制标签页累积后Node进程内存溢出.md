# Chrome浏览器控制标签页累积后Node进程内存溢出

- 日期：2026-08-16
- 任务：在火山新版语音控制台读取自动创建的API Key
- 现象：同一页面因控制会话重置留下多张受控标签；claimTab和tabs.get持续超时，新建受控标签后Node在约20MB堆上限触发OOM并退出
- 根因：浏览器控制进程对受控标签和页面资源的外部内存未及时释放，重复重建会话导致每次接管或新开页耗尽受限堆；巨大domSnapshot进一步放大内存压力
- 处理：停止重复 claim/new；用 `tabs.finalize` 清掉半加载与重复受控页，只保留一张已加载 Key 页为 handoff。下一回合从 `user.openTabs()` 精确匹配并 claim，之后只做定点 DOM 读取，不取整页 snapshot。该路径成功读取 Key 并完成本地配置。
- 状态：已修正
- 强制新建理由：true
