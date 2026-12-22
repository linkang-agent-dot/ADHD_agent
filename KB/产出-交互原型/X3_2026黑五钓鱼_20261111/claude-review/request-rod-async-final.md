真实Claude只读专项验收，不改文件，不碰Unity/桌面，不读40MB HTML或MP4。
根目录C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/

最新用户截图否定灰色三列鱼竿面板，明确“这个界面改错了，要改回去”。用户原话优先于此前通用X3组件替换，所以仅鱼竿恢复native_rod0..3原完整整页美术（上方阿米娜、下方蓝紫金权益柱），保留新礼包配置、顺买/确认/全购互斥等逻辑。不要因旧图不采用通用X3面板要求再次改回灰色三列。

另根据新Chrome trace/只读native-call probe，结算同窗toDataURL同步13+38ms，已把reward.js renderHarvest和x3_views.js targetArt两处改为toBlob+FileReader异步PNG；targetArt单调paintToken并在编码完成后再次防旧结果覆盖。HARVEST原有serial防重置/过期覆盖保持。

请只查当前revision-v2/reward.js、x3_views.js这两处以及实际证据：
- reports/x3-subviews/after-rod.png、before-rod.png（原视觉）、performance-recheck/rod-restored-tier0..3.png、mobile-rod.png；有些图片仍在最后写入，先看存在的。
- reports/x3-subviews/final-video-contact.jpg、results.json、boundary-results.json、x3-checks.json、review-fix-checks.json：已刷新全套三竿/全部子页73.60秒连续录屏，238项过。
- performance-recheck/pixel-verification.json：4种固定结算fixture，逐RGBA通道比较。**不声称原始PNG或RGB绝对零差**：异步编码透明边缘原始RGB最多差1/255，alpha一致；黑/白合成差0，海蓝最多1级。文字/尺寸/位置和原图内容保持。测试改正了Pillow RGBA getbbox默认只看alpha的误区。
- performance-recheck/async-fix/{before,after}/run-1.json、run-2.json：同一普通整竿，前长任务63/54ms各1次，后两轮0次；rAF最大仍99.8/100ms，不得把去掉结算主线程阻塞吹成整页无卡顿。该组仅异步改动，鱼竿回退在它之后；最终HTML会另绑定新证据。

给结论：恢复原鱼竿是否正确/热点和业务是否回退出错；异步编码的竞态/内存/取消/表现是否有真实P0/P1。优先给客观可复现问题，没发现就明确无P0/P1。PNG仅1级边缘色值舍入是披露的编码差别，不按原图重绘或丢失算问题。原定0.17秒短溶解、V7d、A猪、甲板篮子、其它子页均不变；待机→咬钩用户裁定不做，不派c6。
