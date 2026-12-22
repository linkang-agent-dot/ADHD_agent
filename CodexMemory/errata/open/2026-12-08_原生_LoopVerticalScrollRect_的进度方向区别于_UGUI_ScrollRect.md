# 原生 LoopVerticalScrollRect 的进度方向区别于 UGUI ScrollRect

- 日期：2026-12-08
- 现象：R5 LoopVerticalScrollRect 已滚至 Lv15，验收仍用 ScrollRect 的底部 <=0.02 判失败
- 根因：项目 LoopScrollRectBase getter 按内部 offset 返回 0 顶 1 底，而 UGUI ScrollRect 方向相反
- 处理：原生战令用 >=0.98 并联合第15级在活动视口，主殿堂维持普通 ScrollRect 的底部0
- 状态：已修正
