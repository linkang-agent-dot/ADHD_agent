# headless报告交互验收等待decode未写入结果DOM

- 日期：2026-10-30
- 现象：首次桌面和窄屏dump-dom均无browser-qa-result，不能据截图推断交互通过。
- 根因：验收脚本在写结果前await所有Image.decode，Chrome虚拟时间dump早于该异步链完成；需要在加载边界观测而非把截图当交互结果。
- 处理：先写installed结果节点，改window.load收集图片naturalWidth、计算器6组合和原图开关；本轮两宽度结果均pass，实际窄屏viewport500而非请求390，按实测口径记录。
- 状态：已修正

- 再犯 2026-11-21：SS848849 image为空，沿参考卡封面选择器点击超时；可见施工中标签原本正确。
