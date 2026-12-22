# P2老虎机界面搬运 R4

目标：把 P2 当期老虎机的结构、可复用素材搬入 X3，修掉 R3 视觉缺陷；保留 104404 视频、服务器奖励和数值。

当前：六页prefab已生成，六条连续实录、7张P2/X3并排图及视觉问题清单已交付；主仓1318条状态逐条还原、17偏好及原MVID恢复，Unity已交回leader。生成资产提交`072224e4092`已推[WIP !4876](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4876)，未合入；GUI仍有失败项，阶段MissingScript清理后未运行复验。

**唯一交付与接管入口：[R4六条录屏、对照图和问题](实机录屏_R4_20261103/README.md)。** 下方搬运表与21:32盘点为来源/历史，当前结论以上述入口为准。

| P2界面元素 | X3怎么落 | 当前问题与本轮处理 |
|---|---|---|
| UIActivityGachaSlotsModule / Left | UISlotMachine / GrandPrize | 保留左侧大奖位置，改挂104404视频和已有皮肤详情入口；不用P2机甲立绘和机甲名牌 |
| Machine / Bk、Mask、三列、BtnGacha、倍率 | SlotPanel机器框体、Reel0～2、Spin、Bet | 按P2机器区相对位置拼X3组件，保留服务器停轴；移除裸色块观感 |
| Machine上方Progress与当前阶段奖 | StageSummary与累计阶段入口 | 按机器上方累计条结构呈现；X3保留现有累计总览及真实领奖逻辑 |
| 左上Btns / Rank、BtnTask、兑换入口 | Rank、Daily、Shop | 三入口成组，保留红点与原生跳转；使用P2布局关系和X3安全区 |
| P2奖品预览 | Preview / 横向ScrollRect | 修复左锚Content位置及图标/名称边界；保持可横滑、可点道具 |
| Ui1666DailyTask | UISlotMachineDaily六档 | 符号、进度、奖励、右侧领取/前往/已领/未解锁；沿P2行结构统一 |
| Ui1666CollectTask | UISlotMachineRules概率/13档 | P2实际为规则页；按框体、标题、滚动行和四图关系落X3；保留六符号概率与13档奖励分组 |
| Ui1666SlotShop | UISlotMachineShop | 复用X3真实兑换货架；未开放时仍有完整框体、标题、说明和返回，不展示假商品 |
| P2排行榜入口 | UIHelper.ShowActivityRank | 保留X3现役排行窗，入口布局照P2；不搬机甲专属排行装饰 |
| Ui1666SlotGachaReward / TitleBar、Item、Pop、HitBG | UISlotMachineResult | 搬紧凑浮层结构与背景压暗，显示倍率、三个符号、服务器到账总奖励；取消整片橙底和过大留白 |
| P2活动名称LC_EVENT_slot_2026anni_name | 暂名“老虎机抽奖” | P2配置名为“周年庆2026-老虎机抽奖”；去掉P2年份/节日前缀，最终名称待用户定 |
| X3累计页旧背景 | 独立老虎机背景与标题 | 不再显示万圣南瓜背景；不改变任务/RewardList/领奖协议 |

P2原版为横向2340×1080；X3为竖版1080设计宽。本轮保持左右分区、机器内控件关系及入口归属，按安全区适配，不将P2整屏强行拉伸。

证据：当前X3序列化检查 `D:/X3SlotP2Port_20261103/inspection.json`（1793节点）；P2固定源prefab只读参考 `D:/X3SlotP2Port_20261103/p2_main_reference.txt` 及同目录三个弹窗reference。素材逐张检查由本轮独立只读核对收集，结论和落库清单补入本目录；未看过的图不得落库。

约束：只改WT `C:/x3p-wt-bf-week3-mech-20261030`，MR !4876保持WIP。共享Unity等待正式交窗，不改任何.unity场景文件，不控制电脑。新prefab通过Editor Builder生成；离线结构检查不计实机验收。

## 21:32 接管盘点（历史；后续已按用户直接录屏指令接手并交回）

接管窗口UUID `01a1a18e-921e-7fd2-ae14-4b887a404003`。主仓-uall为1346，对照R3基线1318恰多28项，均命中R4叠加清单；41份原像SHA全对，GameBoot磁盘仍等于HEAD。62项apply中54项字节相同，8项新PNG meta只发生压缩设置/序列化空白变化，GUID不变，无未知新增或AutoScan漂移。

倾向直接续接(a)，不重复apply、不复用R3还原原像。旧请求停在R4叠加成功后，尚无Builder或新鲜编译完成证据。当前owner仍旧窗01a19b0c，本窗尚未连接Unity，Play/模态状态待交窗后核；6条R4成片、逐界面P2并排图、视觉问题清单与还原尚未做。所有审计与owner门禁脚本：`D:/X3SlotP2Port_20261103/takeover_01a1a18e/`，机器盘点副本见`接管盘点_01a1a18e.json`。共享owner必须由leader切到本窗口后才继续。
