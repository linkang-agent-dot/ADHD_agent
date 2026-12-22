# 一月替身「藏宝图航线」 · 逐状态界面对照

对照同一个玩法阶段。两列保留完整原图，差异与实机日志位置在右栏。

定稿 Demo SHA256 5525468c1904d86c5b2204b70abbb44497e927fdd68b74ac4cf883f898c21f1f · 实机版本 d986965913b53c0e555cd20d15c8ce8f87da032c

| 定稿 Demo | 游戏实机 | 差异 |
|---|---|---|
| ![初始 · 定稿 Demo · 450×830](./checkin10_r4_state_comparison_images/initial_demo.png) | ![初始 · 游戏实机 · 540×960](./checkin10_r4_state_comparison_images/initial_runtime.jpg) | **初始**。核对项：1 月方向下的元旦替身包装、横幅、0/10、倒计时、当前站、规则及预览入口。差异：原型的旧节日包装、原型人物换成中性航海横幅、元旦替身分组与阿米娜占位；现役木质日站而非网页圆牌。布局仍是横幅→可滑地图→底栏。。取证：首开旧元旦 131 替身组，路线实例 7717886636773081841；客户端 L20。客户端文字 L23 |
| ![有余额未满 · 定稿 Demo · 450×830](./checkin10_r4_state_comparison_images/balance_demo.png) | ![有余额未满 · 游戏实机 · 540×960](./checkin10_r4_state_comparison_images/balance_runtime.jpg) | **有余额未满**。核对项：未满实际余额和跨日保留说明。差异：原型将余额和阈值用左右文本分组，实机用原生单行金额；都在 UTC 跨日后保留 $19.99，同样显示累计说明。。取证：拨钟跨 UTC 0 点，余额未清零，游戏服 L9994。客户端文字 L84 |
| ![当天完成 · 定稿 Demo · 450×830](./checkin10_r4_state_comparison_images/today_done_demo.png) | ![当天完成 · 游戏实机 · 540×960](./checkin10_r4_state_comparison_images/today_done_runtime.jpg) | **当天完成**。核对项：DAY 1 已点亮、走过航段、当前站高亮、今日停止累计。差异：原生红点、完成勾和下一站用不同模板语义；今日文案与原型一致；当前页使用金色领取。。取证：底部显示今日已完成，金色领取与红点同时出现。客户端文字 L107 |
| ![可领 · 定稿 Demo · 450×830](./checkin10_r4_state_comparison_images/claimable_demo.png) | ![可领 · 游戏实机 · 540×960](./checkin10_r4_state_comparison_images/claimable_runtime.jpg) | **可领**。核对项：原生气泡贴节点、可领状态、金色领取。差异：原型在气泡右上放自画 ×，实机保留现役贴锚气泡并点外部收起。奖励以真实数量格显示，领取走原生 CTA。。取证：原生气泡显示本节点完整奖励和领取按钮。客户端文字 L112 |
| ![已领 · 定稿 Demo · 450×830](./checkin10_r4_state_comparison_images/claimed_demo.png) | ![已领 · 游戏实机 · 540×960](./checkin10_r4_state_comparison_images/claimed_runtime.jpg) | **已领**。核对项：领取后红点消失、奖励置灰、单按钮前往。差异：真实格沿用原生置灰语义和当前下一站框，已领后 CTA 换回绿色；原型人物及具体占位奖励与 1 月实机不同。。取证：已领节点及贴锚提示，服务端领取 L10290。客户端文字 L144 |
| ![未到达节点气泡 · 定稿 Demo · 450×830](./checkin10_r4_state_comparison_images/unreached_demo.png) | ![未到达节点气泡 · 游戏实机 · 540×960](./checkin10_r4_state_comparison_images/unreached_runtime.jpg) | **未到达节点气泡**。核对项：未到达、还差 N 天、无领取。差异：相同 Day3 球泡行为和剩余天数；实机位置由原生避让做偏移，具体奖励按配置。。取证：点击未抵达的 Day 3 原生节点，贴锚气泡。客户端文字 L30 |
| ![Day 10 可领 · 定稿 Demo · 450×830](./checkin10_r4_state_comparison_images/day10_claimable_demo.png) | ![Day 10 可领 · 游戏实机 · 540×960](./checkin10_r4_state_comparison_images/day10_claimable_runtime.jpg) | **Day 10 可领**。核对项：头像、闭合宝箱、皮肤名、待领、金色领取。差异：原型旧节日闭箱和方裁立绘换成原生中性晕光、金边圆头像及 1 月皮肤占位。实机按复查要求使 10/10 优先显示终点提示，无“明天继续”。。取证：Day10 仅待领，原生气泡指向 Day10 节点。客户端文字 L478 |
| ![10/10 终态 · 定稿 Demo · 450×830](./checkin10_r4_state_comparison_images/terminal_demo.png) | ![10/10 终态 · 游戏实机 · 540×960](./checkin10_r4_state_comparison_images/terminal_runtime.jpg) | **10/10 终态**。核对项：宝箱打开、10/10、终态不提示明天继续。差异：原型底栏未写终态，按复查要求升级为明确已抵达终点，开箱、10/10 与已领取一致。。取证：正常领取终点皮肤 530201；服务端 L5701。客户端文字 L494 |
| ![Day 3 · 大奖励 · 定稿 Demo · 450×830](./checkin10_r4_state_comparison_images/milestone_3_demo.png) | ![Day 3 · 大奖励 · 游戏实机 · 540×960](./checkin10_r4_state_comparison_images/milestone_3_runtime.jpg) | **Day 3 · 大奖励**。核对项：Day 3 大奖标识和代表奖励。差异：两边均把第三站标为大额奖励；实机用独立星标文字和原生数量格，未借用下一站指示框。。取证：路线手动滑到 Day 3 周边。客户端文字 L37 |
| ![Day 6 · 大奖励 · 定稿 Demo · 450×830](./checkin10_r4_state_comparison_images/milestone_6_demo.png) | ![Day 6 · 大奖励 · 游戏实机 · 540×960](./checkin10_r4_state_comparison_images/milestone_6_runtime.jpg) | **Day 6 · 大奖励**。核对项：Day 6 大奖标识和代表奖励。差异：第六站保留独立大额奖励。原型与实机的占位道具不同，实机显示占位奖励的真实数量。。取证：路线手动滑到 Day 6 周边。客户端文字 L42 |
| ![Day 9 · 大奖励 · 定稿 Demo · 450×830](./checkin10_r4_state_comparison_images/milestone_9_demo.png) | ![Day 9 · 大奖励 · 游戏实机 · 540×960](./checkin10_r4_state_comparison_images/milestone_9_runtime.jpg) | **Day 9 · 大奖励**。核对项：Day 9 大奖标识和代表奖励。差异：第九站的星标与 Day10 木箱分离。实机航线继续到第十站，不把第九站当终点。。取证：路线手动滑到 Day 9 和终点。客户端文字 L47 |
| ![预览皮肤 · 定稿 Demo · 450×830](./checkin10_r4_state_comparison_images/skin_preview_demo.png) | ![预览皮肤 · 游戏实机 · 540×960](./checkin10_r4_state_comparison_images/skin_preview_runtime.jpg) | **预览皮肤**。核对项：可见按钮进入原生皮肤预览。差异：原型为设计示意弹层，实机打开现役整页皮肤预览，展示本轮占位皮肤及属性。。取证：点击常显按钮进入原生角色皮肤预览。客户端文字 L485 |
