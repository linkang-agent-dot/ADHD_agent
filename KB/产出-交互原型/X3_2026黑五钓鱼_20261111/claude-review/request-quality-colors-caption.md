只读Claude复审：请仅复核你上一轮quality-colors提出的结算大卡鱼名P1。不要拓展范围、不写代码、不处理别的窗口任务。

项目C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111。
上一轮报告claude-review/review-quality-colors.md已读，P1确实成立。

最小修正：
- revision-v2/quality_modules.py 的保护区由(48,55,272,340)延到(48,55,272,377)，保留原羊皮纸鱼名底条，外框品质染色不变。
- revision-v2/reward_modules.py 鱼名恢复原#522E12深字、原浅色细描边；鱼名不再当品质标签。品质由标题/卡框/列表原生格表达，金币/NEW不变。
- 新增reports/quality-colors/caption-contrast.json：32条鱼在实际卡片底图、完整字形核心下的背景像素，对名义#522E12前景计算最低对比；最低4.819、各品质最小分别4.819/4.819/5.458/5.277。明确在WebP编码及旋转前测量，不谎称手机最终抗锯齿像素对比或原理想色块证明真实卡面。
- 四品质31状态重新拍摄，compare.png与contact-mobile-results.jpg已重新生成，verification.json与after.json同一最新HTML指纹；其余32状态/玩法数据/原鱼图/视频仍不变。

请实际看reports/quality-colors/compare.png、contact-mobile-results.jpg和after/q4-mobile-results.png，核对以上两份源码和caption-contrast.json。只判断原P1是否关闭，以及是否有新的P0/P1。原P2已知：dark/halo是网页辅助色，不当Unity规格；大卡保留原雕花框染色，是网页变体；native.css旧色被更高优先级覆盖；通用选中框金色不代表鱼品质；构建外部依赖历史沿用。这些会明确写入交付，不擅改其他UI。
