**Draft：实机并排图（定稿 vs Unity 截图）过了再转正式。**

## 改了什么
远航赛界面原生化，以效果图 v4.4 / v4.5 为定稿，用户 11-16 放行。
原则：背景、数据图（段位章、军衔章、船、帆、任务图标、功勋币）和排名页领奖台都不改，只把里面的 UI 换成 X3 现役原生切图。全部复用现有 GUID，不新增资源；33 张引用图都已在 dev_festival 核过存在。

| 界面 | 改动 |
|---|---|
| 主页 | 底栏换 IPO 斜角牌（Ledger fenye/fenye2）+ 图标 + 文字，照 Common/PanelNew/BottomPublicTabList 横滑：新增 Root/TabBar/TabScroll/Viewport/Content，挂 ScrollRect、RectMask2D、ScrollRectFilter、HLG、CSF。顶部 5 入口去胶囊；倒计时换黑胶囊。 |
| 任务 / 排名 / 奖励 / 功勋 | 胶囊 → Common_frame_blackBg；行/卡 → img_ledger_bg_taizhangliebiao(2)；小节标题 → img_cm_bg_biaoti3。排名行本来就是原生 UIRankTemplate，不动。 |
| 船队 BP | 照「公會集結令」：列顺序改为 等级 → 免费 → 远航 → 船长；表头为色带 + 铜银金船 + 锁；「当前功勋」胶囊换成木条进度条（显示 当前 / 下一档）；锁压在道具左上角。 |
| 段位介绍 / 名次奖励 / 本期功勋 | 弹窗底板换 img_cm_bg_tanchu，加原生标题条和关闭钮。 |
| 军衔晋升 | 原标题横幅带南瓜灯，换成 Vip/img_VIP_bg_4。 |
| 不动 | 通行证购买、登船票、规则说明。 |

代码改动：
- UIActvGuildRegatta.cs、Auto_UIActvGuildRegatta.cs：页签路径同步改到新节点；新增 ScrollTabIntoView，选中的页签自动滚进视口。
- Merit.cs、RankReward.cs：着色常量改深色。原来的浅色在米色底上看不清。
- Fleet.cs：进度条 RefreshMerit(passes, data)；表头锁按 passLevel 显隐。

## 验证
- 离线 csc 全量编译：7627 个源文件，exit 0，0 错。
- prefab YAML 一致性检查（父子/组件引用）全部通过。
- ⏳ 共享 Unity 静态档截图对照：排队中。
- ⏳ 本地服实机：待做。

## 发布方式
- 客户端：只改 Res/UI prefab 和热更 UI 脚本 → 预计只发 DLC，正式提交前跑 x3-mr-effect-check 复核。
- 服务端：不动。
- 本期 iGame 15461 11-18 结束，改动随下一期上线。master 版等用户确定后再提。
