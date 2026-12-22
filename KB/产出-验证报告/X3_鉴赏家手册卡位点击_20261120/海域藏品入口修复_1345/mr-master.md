海域藏品按钮在上次选择节日册或新册优先时，把自动选册结果当显式BookId传给UICardBookEntrance，绕过普通册自动过滤，导致跳到节日册。本MR恢复普通入口：有普通册时从玩家信息“海域藏品”进入原主书架，再由原CardGroupItem进入原UICardBook详情；当前普通册为1081001，未硬编码册号。

## 改动与影响

- UIPlayerInfo.cs:421：选册结果经UICardBookEntrance.ResolveOrdinaryEntryBookId筛选，窗口与新册提示共用最终ID。
- UICardBookEntrance.cs:450：抽出既有普通册优先筛选供两入口复用，原try/finally事件抑制、排序、只剩节日册兜底均保留。
- 不回退51ee；主动选择节日册、AO106113活动页签/日历直达、HUD组宿主、黑金功能保持既有行为。不改CardMgr全局选册、配置、协议或服务端。
- 按leader13:45指令删除!5940旧OnLoad补引用3行（UICardBookHandbook.cs）。本MR共3个C#文件；!5944也有相同删除，合并时保留删除，不再恢复旧方案。撤旧代码必须与!5944的17行资源修复同批发DLC，避免只发代码撤回而丢掉克隆卡位的现有补救。

## 验证

- 本commit冻结Git源全量GameMainLogic离线编译exit0、0错误，7724源文件。日志：D:/SeaEntry_20261120/master/compile.log；输入SHA与tree回执：同目录result.json。
- 原筛选逻辑仅抽方法，不改节日判据/排序；git diff --check通过。没有启动Unity，也未向共享工程复制DLL。
- **未实机**：共享Unity当前B在用，已向leader申请排队/交接及专项临时C#叠加验证，尚未获交接；原首格资源测试视频不能当成本入口MR已实测。

## 关联手册修复

AO106113仍进UICardBookFestival，而点章节/底栏手册/每日礼包资格跳转仍到UICardBookHandbook。因此按leader判据，手册17行仍需合入：df !5941 / master !5944已去Draft审查，本MR不重复带prefab。原UICardBook.prefab虽已有监听，不能证明节日手册不再需要修。

证据与接管：C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/海域藏品入口修复_1345/README.md
master交zhangli，df交leader审查后合；本窗口不合并、不发DLC。服务器不动，客户端相关热更代码随DLC生效（手册资源另随关联MR的AB）。
