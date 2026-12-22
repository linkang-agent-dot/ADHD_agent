# 十日充值签到 · 第 6 轮返工九态对照

左列是用户确认的 demo，中列是本轮测试客户端，右列说明实现与剩余差异。

共通差异：元旦 131 只是隔离测试用包装，不是正式 1 月。原型横幅写明 10 天并点名示例皮肤，实机用独立 N/10 表达天数，不把未定皮肤写进规则。外围标签、余额和加号由活动组容器控制。德、俄长组名靠近旧元旦「2026」装饰，正式包装另验。

领取使用完整 ButtonOrangeMid，前往用 ButtonGreenMid。两件同为 296×100，保留各自原生文字效果，同样按 38→22 自适应。原型暖色为示意，两者不宣称逐像素相同。

| demo | 实机 | 差异和依据 |
| --- | --- | --- |
| ![initial demo](./checkin10_r6_state_images/initial_demo.png) | ![initial runtime](./checkin10_r6_state_images/initial_runtime.jpg) | **首开**。元旦私服替身，仅作验收。沿用独立规则入口、红底大奖标识、$50 门槛和可见皮肤预览。 首开旧元旦 131 替身组，路线实例 7717977797616467968；客户端 L15。客户端文字 L18 |
| ![balance demo](./checkin10_r6_state_images/balance_demo.png) | ![balance runtime](./checkin10_r6_state_images/balance_runtime.jpg) | **余额未满**。本轮实际购买 $19.99 后跨 UTC，按原业务保留余额。 拨钟跨 UTC 0 点，余额未清零，游戏服 L10009。客户端文字 L115 |
| ![today_done demo](./checkin10_r6_state_images/today_done_demo.png) | ![today_done runtime](./checkin10_r6_state_images/today_done_runtime.jpg) | **当天完成**。完成牌保留原生深灰语义和绿勾，demo 是红底，正式取舍待确认。底栏换成原件暖色中号确认。 底部显示今日已完成，暖橙色领取与红点同时出现。客户端文字 L198 |
| ![claimable demo](./checkin10_r6_state_images/claimable_demo.png) | ![claimable runtime](./checkin10_r6_state_images/claimable_runtime.jpg) | **可领气泡**。沿用原生节点贴锚和点外关闭，原型的自绘 × 不移植。完整列表从 Reward 读取。 原生气泡显示本节点完整奖励和领取按钮。客户端文字 L203 |
| ![claimed demo](./checkin10_r6_state_images/claimed_demo.png) | ![claimed runtime](./checkin10_r6_state_images/claimed_runtime.jpg) | **已领**。原生完成牌、代表奖励置灰、底栏恢复绿色前往。下一站仍用独立黄色高亮。 已领节点及贴锚提示，服务端领取 L10455。客户端文字 L393 |
| ![unreached demo](./checkin10_r6_state_images/unreached_demo.png) | ![unreached runtime](./checkin10_r6_state_images/unreached_runtime.jpg) | **未抵达**。沿用贴站提示，显示还差天数。占位奖励种类不同于原型，正式数值未定。 点击未抵达的 Day 3 原生节点，贴锚气泡。客户端文字 L25 |
| ![day10_claimable demo](./checkin10_r6_state_images/day10_claimable_demo.png) | ![day10_claimable runtime](./checkin10_r6_state_images/day10_claimable_runtime.jpg) | **终点可领**。气泡绑定原生 Day10 站名，不移动地图。保留完整头像，气泡按站名下方的可用高度适配。占位奖励只有皮肤一件，demo 展示三件。 Day10 仅待领，原生气泡指向 Day10 站名。取证 L1281 |
| ![terminal demo](./checkin10_r6_state_images/terminal_demo.png) | ![terminal runtime](./checkin10_r6_state_images/terminal_runtime.jpg) | **10/10 终态**。实领后宝箱开启、底栏恢复前往。现役预览进入测试替身皮肤，正式皮肤未定。 正常领取终点皮肤 530201；服务端 L13696。客户端文字 L1297 |
| ![milestone_3 demo](./checkin10_r6_state_images/milestone_3_demo.png)<br>![milestone_6 demo](./checkin10_r6_state_images/milestone_6_demo.png)<br>![milestone_9 demo](./checkin10_r6_state_images/milestone_9_demo.png) | ![milestone_3 runtime](./checkin10_r6_state_images/milestone_3_runtime.jpg)<br>![milestone_6 runtime](./checkin10_r6_state_images/milestone_6_runtime.jpg)<br>![milestone_9 runtime](./checkin10_r6_state_images/milestone_9_runtime.jpg) | **3/6/9 大奖**。独立星标仍表达里程碑。地图使用原生日站方牌，不把当前站黄框当大奖；完成态船标移到站牌正上方，避开道具列。 点击未抵达的 Day 3，原生大奖气泡。客户端文字 L28／点击未抵达的 Day 6，原生大奖气泡。客户端文字 L40／点击未抵达的 Day 9，原生大奖气泡。客户端文字 L52 |

## 中段与终点领取气泡补证

第 5 轮中段气泡曾遮住横幅，现在按地图视口定位。以下 demo 都单独设置成同站可领取，而非拿未达到态替代。皮肤、奖励和配色仍看产品待定项。

| demo | 实机 | 差异和依据 |
| --- | --- | --- |
| ![station_claim_3 demo](./checkin10_r6_state_images/station_claim_3_demo.png) | ![station_claim_3 runtime](./checkin10_r6_state_images/station_claim_3_runtime.jpg) | **Day 3 可领**。实机气泡距地图上沿 2.50px，横幅、计时、进度及立绘交叠均为 0。里程碑标签交叠也为 0。坐标源 L583。 |
| ![station_claim_5 demo](./checkin10_r6_state_images/station_claim_5_demo.png) | ![station_claim_5 runtime](./checkin10_r6_state_images/station_claim_5_runtime.jpg) | **Day 5 可领**。实机气泡距地图上沿 2.50px，横幅、计时、进度及立绘交叠均为 0。坐标源 L766。 |
| ![station_claim_6 demo](./checkin10_r6_state_images/station_claim_6_demo.png) | ![station_claim_6 runtime](./checkin10_r6_state_images/station_claim_6_runtime.jpg) | **Day 6 可领**。实机气泡距地图上沿 90.99px，横幅、计时、进度及立绘交叠均为 0。里程碑标签交叠也为 0。坐标源 L887。 |
| ![station_claim_7 demo](./checkin10_r6_state_images/station_claim_7_demo.png) | ![station_claim_7 runtime](./checkin10_r6_state_images/station_claim_7_runtime.jpg) | **Day 7 可领**。实机气泡距地图上沿 2.50px，横幅、计时、进度及立绘交叠均为 0。坐标源 L980。 |
| ![station_claim_9 demo](./checkin10_r6_state_images/station_claim_9_demo.png) | ![station_claim_9 runtime](./checkin10_r6_state_images/station_claim_9_runtime.jpg) | **Day 9 可领**。实机气泡距地图上沿 140.14px，横幅、计时、进度及立绘交叠均为 0。里程碑标签交叠也为 0。坐标源 L1169。 |
| ![station_claim_10 demo](./checkin10_r6_state_images/station_claim_10_demo.png) | ![day10_claimable runtime](./checkin10_r6_state_images/day10_claimable_runtime.jpg) | **Day 10 可领**。实机气泡距地图上沿 171.69px，横幅、计时、进度及立绘交叠均为 0。弹泡前后头像矩形不动且未被裁切。坐标源 L1262。 |

德语替身素材中，横幅副标题尾字落在帆船图上，没有在本轮改动临时图。换成正式 1 月素材时单查四语正文安全区。

## 四语领取

[claim_lang_cn runtime](./checkin10_r6_state_images/claim_lang_cn_runtime.jpg) · [claim_lang_en runtime](./checkin10_r6_state_images/claim_lang_en_runtime.jpg) · [claim_lang_de runtime](./checkin10_r6_state_images/claim_lang_de_runtime.jpg) · [claim_lang_ru runtime](./checkin10_r6_state_images/claim_lang_ru_runtime.jpg)

## 过站对照

[passed_3 runtime](./checkin10_r6_state_images/passed_3_runtime.jpg) · [passed_6 runtime](./checkin10_r6_state_images/passed_6_runtime.jpg) · [passed_9 runtime](./checkin10_r6_state_images/passed_9_runtime.jpg)

## 更多状态

[today_after_claim runtime](./checkin10_r6_state_images/today_after_claim_runtime.jpg) · [day10_overview runtime](./checkin10_r6_state_images/day10_overview_runtime.jpg) · [mail_attachment runtime](./checkin10_r6_state_images/mail_attachment_runtime.jpg) · [mail_claimed runtime](./checkin10_r6_state_images/mail_claimed_runtime.jpg) · [rules_cn runtime](./checkin10_r6_state_images/rules_cn_runtime.jpg) · [rules_de runtime](./checkin10_r6_state_images/rules_de_runtime.jpg) · [rules_ru runtime](./checkin10_r6_state_images/rules_ru_runtime.jpg) · [rules_zh runtime](./checkin10_r6_state_images/rules_zh_runtime.jpg)
