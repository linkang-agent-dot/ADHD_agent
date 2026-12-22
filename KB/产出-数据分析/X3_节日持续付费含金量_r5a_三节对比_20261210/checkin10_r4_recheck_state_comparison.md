# 十日充值签到 · 第 4 轮验收返工九态对照

元旦仅是替身。左列为用户 demo 原图，中列为本轮原生离屏截图，右列写变更、保留差异和依据。

各行共通差异：原型横幅直说 10 天和具体皮肤，实机短说明只写「指定礼包满额即前进」，10 天由进度数字单列，正式皮肤未定，不把示例皮肤名写进横幅。原型右上余额及加号、底部五签不属本子页。实机沿用旧元旦 131 容器样式，隔离服当前开通两个可用页签。德语组标题保持单行，但与旧元旦背景的「2026」装饰很近，换正式素材时复查。
金色底栏复用 ButtonGoldSmall 的原有文字节点与字体、尺寸、颜色、锚。原装 (1,−1) 描边实机偏淡，改为现役金色战令领奖按钮的深棕描边 (3,−3)。仍有描边差异，不称完全原样继承。

| 定稿 demo | 原生游戏截图 | 差异与依据 |
| --- | --- | --- |
| ![initial demo](./checkin10_r4_recheck_state_images/initial_demo.png) | ![initial runtime](./checkin10_r4_recheck_state_images/initial_runtime.jpg) | **首开**。按返工第 6、9 条补红底终极大奖角标、当前充值进度和满额提示。红角标取原生小转盘大奖标题对。用元旦替身和配置立绘，依据用户 1 月口径。 首开旧元旦 131 替身组，路线实例 7717929423310685037；客户端 L15。客户端文字 L18 |
| ![balance demo](./checkin10_r4_recheck_state_images/balance_demo.png) | ![balance runtime](./checkin10_r4_recheck_state_images/balance_runtime.jpg) | **余额未满**。显示当前充值进度，实付余额跨 UTC 保留。金额字体和布局为现役组件，未改变门槛与未满结转规则。依据 demo 余额态与返工第 9 条。 拨钟跨 UTC 0 点，余额未清零，游戏服 L10000。客户端文字 L143 |
| ![today_done demo](./checkin10_r4_recheck_state_images/today_done_demo.png) | ![today_done runtime](./checkin10_r4_recheck_state_images/today_done_runtime.jpg) | **当天完成**。显示今日已前进及明天继续。原生通过牌和通过字体与绿勾一起切换。完成牌偏深色而非 demo 红底，保留现役通过语义，不自染；精确颜色取舍待确认。 底部显示今日已完成，金色领取与红点同时出现。客户端文字 L219 |
| ![claimable demo](./checkin10_r4_recheck_state_images/claimable_demo.png) | ![claimable runtime](./checkin10_r4_recheck_state_images/claimable_runtime.jpg) | **可领气泡**。节点贴锚、展示全部奖励与原生领取，点外部关闭。原型画的×未移植，独立验收第 2 节已明确接受此原生行为。 原生气泡显示本节点完整奖励和领取按钮。客户端文字 L224 |
| ![claimed demo](./checkin10_r4_recheck_state_images/claimed_demo.png) | ![claimed runtime](./checkin10_r4_recheck_state_images/claimed_runtime.jpg) | **已领**。原生完成牌、奖励变灰、原生按钮回前往。船在最近抵达站，金框指下一可推进站。下一站使用 HeroUpRouteLevelItem 的 LvBgNow 并加大，保留原生形状，不自画圆光。 已领节点及贴锚提示，服务端领取 L10299。客户端文字 L340 |
| ![unreached demo](./checkin10_r4_recheck_state_images/unreached_demo.png) | ![unreached runtime](./checkin10_r4_recheck_state_images/unreached_runtime.jpg) | **未抵达气泡**。贴节点露出状态及还差几天，原型的皮肤与奖励只是示例。占位奖励按本轮配置，正式值待定。 点击未抵达的 Day 3 原生节点，贴锚气泡。客户端文字 L25 |
| ![day10_claimable demo](./checkin10_r4_recheck_state_images/day10_claimable_demo.png) | ![day10_claimable runtime](./checkin10_r4_recheck_state_images/day10_claimable_runtime.jpg) | **Day10 可领**。真实未领取时可在终点看圆头像、宝箱及金色领取。气泡改锚至原生站名，仍可挡住进度小标题的上缘，终点状态、按钮和下方说明完整；关气泡恢复。原型气泡内三格，现行 `Reward` 占位只有 530201 一件，原生件会上下分行显示标题、状态和列表。实机 10/10 写「已抵达终点」，单独用红点与金色按钮区分待领奖。原型立绘和箱体不照抄，1 月未定。 Day10 仅待领，原生气泡指向 Day10 节点。客户端文字 L1062 |
| ![terminal demo](./checkin10_r4_recheck_state_images/terminal_demo.png) | ![terminal runtime](./checkin10_r4_recheck_state_images/terminal_runtime.jpg) | **10/10 终态**。全程真实累计后已领，开箱和已抵达终点。保留原生皮肤预览入口。替身美术不是正式 1 月资产。 正常领取终点皮肤 530201；服务端 L13511。客户端文字 L1078 |
| ![milestone_3 demo](./checkin10_r4_recheck_state_images/milestone_3_demo.png)<br>![milestone_6 demo](./checkin10_r4_recheck_state_images/milestone_6_demo.png)<br>![milestone_9 demo](./checkin10_r4_recheck_state_images/milestone_9_demo.png) | ![milestone_3 runtime](./checkin10_r4_recheck_state_images/milestone_3_runtime.jpg)<br>![milestone_6 runtime](./checkin10_r4_recheck_state_images/milestone_6_runtime.jpg)<br>![milestone_9 runtime](./checkin10_r4_recheck_state_images/milestone_9_runtime.jpg) | **3/6/9 大奖**。三个未解锁同态气泡分别比较。原生当前态不借给里程碑，以独立星标表达大奖。原型尺寸差未采用，保留原生日站统一尺寸。 点击未抵达的 Day 3，原生大奖气泡。客户端文字 L28／点击未抵达的 Day 6，原生大奖气泡。客户端文字 L40／点击未抵达的 Day 9，原生大奖气泡。客户端文字 L52 |

金色领取：[claim_lang_cn runtime](./checkin10_r4_recheck_state_images/claim_lang_cn_runtime.jpg) · [claim_lang_en runtime](./checkin10_r4_recheck_state_images/claim_lang_en_runtime.jpg) · [claim_lang_de runtime](./checkin10_r4_recheck_state_images/claim_lang_de_runtime.jpg) · [claim_lang_ru runtime](./checkin10_r4_recheck_state_images/claim_lang_ru_runtime.jpg)

原生通过牌、下一站和红色航线：[passed_3 runtime](./checkin10_r4_recheck_state_images/passed_3_runtime.jpg) · [passed_6 runtime](./checkin10_r4_recheck_state_images/passed_6_runtime.jpg) · [passed_9 runtime](./checkin10_r4_recheck_state_images/passed_9_runtime.jpg)

中段滚动不残留字形：[milestone_map_6 runtime](./checkin10_r4_recheck_state_images/milestone_map_6_runtime.jpg) · [milestone_map_9 runtime](./checkin10_r4_recheck_state_images/milestone_map_9_runtime.jpg)

其他：[rules_cn runtime](./checkin10_r4_recheck_state_images/rules_cn_runtime.jpg) · [rules_en runtime](./checkin10_r4_recheck_state_images/rules_en_runtime.jpg) · [rules_ru runtime](./checkin10_r4_recheck_state_images/rules_ru_runtime.jpg) · [rules_de runtime](./checkin10_r4_recheck_state_images/rules_de_runtime.jpg) · [skin_preview runtime](./checkin10_r4_recheck_state_images/skin_preview_runtime.jpg) · [day10_overview runtime](./checkin10_r4_recheck_state_images/day10_overview_runtime.jpg) · [mail_attachment runtime](./checkin10_r4_recheck_state_images/mail_attachment_runtime.jpg)
