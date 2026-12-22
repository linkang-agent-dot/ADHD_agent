# 钓鱼网页还原 · 最终第二批并排画廊

用途：请 leader 逐模块审图，决定是否批准进入录像。此画廊只支持静态视觉审核，不能据此认定交互、支付或领奖链路通过。

左为真实QA32660，右为当前网页参考。客户端候选 source `464722bf`（root受控覆盖并重编）；网页交付 index SHA256 `cbc7f249df8732daffe23e4154ff02af75afd0ae7445bd31d3b8701332db6e7e`。

使用既有 compare_views.py 生成11组，每图完整保留双方画幅、等比例缩放至720×1280展示，不裁图、不拉伸；各图旁JSON保存源路径、原始尺寸、SHA、真实节点dump路径与本组差异。第一批文件未覆盖。

本轮已消除的原静态block：图鉴重新显示钓鱼海景；两榜不再挤中心；鱼篓/选鱼名称区与控件已重排；猪已购CD独立显示。以下仍列本轮可见残差与未覆盖范围，不代表像素一致。

[打开可滚动并排画廊](index.html)

## 逐组审阅

### 主界面

[打开完整并排图](01-main.png) · [来源与校验](01-main.json)

- 实机：`E:\X3FishingRestore_20261112\views-final2\01-main.png`
- 完整节点：`E:\X3FishingRestore_20261112\views-final2\01-main.json`
- 网页：`C:\ADHD_agent\KB\产出-交互原型\X3_2026黑五钓鱼_20261111\reports\result-quality-only\after\q1-targets.png`

- 业务：QA为Lv7、鱼币9740、鱼饵585；网页为演示等级、库存与目标。
- 视觉：目标标题4+2、猪金牌底已落；原生返回保留，跳过动画/选鱼外观仍有差异。
- 几何：开钓按钮实框300×82与网页一致；视频截帧不同，不据此改角色或原片。

### 图鉴

[打开完整并排图](02-atlas.png) · [来源与校验](02-atlas.json)

- 实机：`E:\X3FishingRestore_20261112\views-final2\02-atlas.png`
- 完整节点：`E:\X3FishingRestore_20261112\views-final2\02-atlas.json`
- 网页：`C:\ADHD_agent\KB\产出-交互原型\X3_2026黑五钓鱼_20261111\reports\x3-subviews\after-book.png`

- 业务：QA已收集28/32且选珍珠贝第1页；网页4/32、选蓝刺尾鱼第2页。
- 视觉：海景已恢复，8格/分页/双纪录可审；实机海景未作网页轻模糊，普通标签浅蓝。
- 范围：此图不覆盖未知页、翻页、领取及查看详情交互。

### 鱼篓

[打开完整并排图](03-basket.png) · [来源与校验](03-basket.json)

- 实机：`E:\X3FishingRestore_20261112\views-final2\03-basket.png`
- 完整节点：`E:\X3FishingRestore_20261112\views-final2\03-basket.json`
- 网页：`C:\ADHD_agent\KB\产出-交互原型\X3_2026黑五钓鱼_20261111\reports\x3-subviews\after-basket.png`

- 业务：QA真实28种及其库存、选中抹香鲸；网页4种、选中椰子蟹。
- 视觉：三列卡/左右详情结构已落；实际品质、名称与数量决定卡色和排布内容。
- 范围：只审本帧可见布局，不把库存或详情差异当视觉错位。

### 选鱼

[打开完整并排图](04-select.png) · [来源与校验](04-select.json)

- 实机：`E:\X3FishingRestore_20261112\views-final2\04-select.png`
- 完整节点：`E:\X3FishingRestore_20261112\views-final2\04-select.json`
- 网页：`C:\ADHD_agent\KB\产出-交互原型\X3_2026黑五钓鱼_20261111\reports\x3-subviews\after-select.png`

- 业务：QA有6个召唤道具且已发现更多鱼；网页演示库存与未知剪影不同。
- 视觉：三列卡与右侧详情可审；实机“召唤鱼群/召唤”与网页标题/按钮文案仍不同。
- 范围：此图不证明消耗或召唤协议；真实名字、品质与个人纪录保留。

### 存钱罐 · 第1档

[打开完整并排图](05-piggy-tier1.png) · [来源与校验](05-piggy-tier1.json)

- 实机：`E:\X3FishingRestore_20261112\views-final2\05-piggy-tier1.png`
- 完整节点：`E:\X3FishingRestore_20261112\views-final2\05-piggy-tier1.json`
- 网页：`C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼优化开发_20261105\Unity网页还原_20261112\reports\piggy\web-piggy-settled.png`

- 业务：QA第1档60/60且今日已购；网页固定第1档0/60未购初态。
- 视觉：QA展示金色已购CD，窗口更高、关闭装饰及脚注字号与网页有差异。
- 范围：网页参考仅有第1档；真实奖励与CD保留，不把状态差异标成价格错误。

### 存钱罐 · 第2档

[打开完整并排图](05-piggy-tier2.png) · [来源与校验](05-piggy-tier2.json)

- 实机：`E:\X3FishingRestore_20261112\views-final2\05-piggy-tier2.png`
- 完整节点：`E:\X3FishingRestore_20261112\views-final2\05-piggy-tier2.json`
- 网页：`C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼优化开发_20261105\Unity网页还原_20261112\reports\piggy\web-piggy-settled.png`

- 业务：QA第2档120/120且今日已购；右图仍是网页第1档0/60样例。
- 视觉：QA展示金色已购CD，窗口更高、关闭装饰及脚注字号与网页有差异。
- 范围：档位门槛、奖励量不同属业务；此图不证明切档/购买协议。

### 存钱罐 · 第3档

[打开完整并排图](05-piggy-tier3.png) · [来源与校验](05-piggy-tier3.json)

- 实机：`E:\X3FishingRestore_20261112\views-final2\05-piggy-tier3.png`
- 完整节点：`E:\X3FishingRestore_20261112\views-final2\05-piggy-tier3.json`
- 网页：`C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼优化开发_20261105\Unity网页还原_20261112\reports\piggy\web-piggy-settled.png`

- 业务：QA第3档180/180且今日已购；右图仍是网页第1档0/60样例。
- 视觉：QA展示金色已购CD，窗口更高、关闭装饰及脚注字号与网页有差异。
- 范围：档位门槛、奖励量不同属业务；此图不证明切档/购买协议。

### 每日排名

[打开完整并排图](06-daily.png) · [来源与校验](06-daily.json)

- 实机：`E:\X3FishingRestore_20261112\views-final2\06-daily.png`
- 完整节点：`E:\X3FishingRestore_20261112\views-final2\06-daily.json`
- 网页：`C:\ADHD_agent\KB\产出-交互原型\X3_2026黑五钓鱼_20261111\reports\x3-subviews\after-daily.png`

- 业务：真实榜仅2人，QA第一名9740分；网页5名演示玩家且“我”未上榜。
- 视觉：页签、表头、榜行、底部本人行已分区；本人黄底与网页普通棕行状态不同。
- 范围：服务器前缀/长姓名原样显示；此图只审当前榜单帧。

### 世界排名

[打开完整并排图](07-world.png) · [来源与校验](07-world.json)

- 实机：`E:\X3FishingRestore_20261112\views-final2\07-world.png`
- 完整节点：`E:\X3FishingRestore_20261112\views-final2\07-world.json`
- 网页：`C:\ADHD_agent\KB\产出-交互原型\X3_2026黑五钓鱼_20261111\reports\x3-subviews\after-world.png`

- 业务：真实世界榜无人上榜、本人0分；网页有5行演示玩家。
- 视觉：页签/表头/底栏恢复分区，不再挤在中心；空态与有榜行不作伪对齐。
- 范围：真实上榜门槛与排名状态保留，此图不证明积分刷新或领奖。

### 成就礼包

[打开完整并排图](08-achievement.png) · [来源与校验](08-achievement.json)

- 实机：`E:\X3FishingRestore_20261112\views-final2\08-achievement.png`
- 完整节点：`E:\X3FishingRestore_20261112\views-final2\08-achievement.json`
- 网页：`C:\ADHD_agent\KB\产出-交互原型\X3_2026黑五钓鱼_20261111\reports\x3-subviews\after-achievement.png`

- 业务：QA正式等级礼包、奖励与美元价格；网页演示等级、锁态和价格不同。
- 视觉：羊皮板/木桌行已落；原生支付价签、积分角标与网页平面按钮仍有差异。
- 范围：不伪造奖励或已购态；此图不证明购买/领取协议。

### 鱼竿权益

[打开完整并排图](09-rods.png) · [来源与校验](09-rods.json)

- 实机：`E:\X3FishingRestore_20261112\views-final2\09-rods.png`
- 完整节点：`E:\X3FishingRestore_20261112\views-final2\09-rods.json`
- 网页：`C:\ADHD_agent\KB\产出-交互原型\X3_2026黑五钓鱼_20261111\reports\x3-subviews\after-rod.png`

- 业务：QA已持最高竿，最高档已购买且无全购按钮；网页未购初态含全购。
- 视觉：三列权益结构保留；竿图、文字字效与原生价格/积分控件仍可见差异。
- 范围：保留正式礼包与专属皮肤奖励，此图不证明购买锁态或支付协议。

## 总入口与边界

- 实机目录：`E:\X3FishingRestore_20261112\views-final2`（原始截图1080×1920）。
- 网页根：`C:\ADHD_agent\KB\产出-交互原型\X3_2026黑五钓鱼_20261111`；主界面参考沿用第一批01-main.json指向的q1-targets.png。
- 猪3档共用一张网页第1档稳定样例，各图明确标注档位/状态不一致。
- [完整路径与全组图SHA](manifest.json)
- 补充缩略图：[主界面/图鉴/鱼篓/选鱼](contact-main-atlas-basket-select.png)、[猪3档](contact-piggy.png)、[两榜/成就/鱼竿](contact-ranks-achievement-rods.png)。正式判图请打开单组大图。

本轮未改客户端源码、资源、Unity、桥、主仓或既有报告。尚待主对话独立覆盖：图鉴未知态/翻页/领取详情，以及各页真实操作链路。批准录像与最终验收由 leader 决定。
