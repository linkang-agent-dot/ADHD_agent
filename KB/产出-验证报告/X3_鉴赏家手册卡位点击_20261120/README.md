> **用户最新确认：海域藏品里主动选黑五，也必须走原主书架和原UICardBook详情。**
>
> [当前4文件修订与重验入口](C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/黑五走原界面_用户确认/README.md)。!5953 / !5954已收回Draft，最新master `c24fd61b3bb`、df `86482982f7d`，最终全量编译均0错、正常push并核远端SHA一致。新范围未实机，旧50秒录像只证明旧默认入口方案，不能作为完整预期通过。
>
> 上轮主仓文件/HEAD/index/status/偏好已还原、原MVID93900a16加载、共享owner已leader。新范围需临时叠4个C#，已向leader申请新增CardGroupItem/UICardBook两文件的专项授权与新时段，当前未重新占Unity、不合任何MR。下方默认入口试录/待实机旧状态均为历史，以本段为准。

> **13:45批准后最新交付：海域藏品入口已按最小方案提交；新MR master !5953 / df !5954 均Draft，双支全量离线编译0错，未实机。**
>
> [本轮交付与待实机入口](C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/海域藏品入口修复_1345/README.md)。master最新 `1629490afc1`、df `ee59aedd4b0`；两入口MR净差异均仅UIPlayerInfo+Entrance两文件。13:58修正已恢复master手册原3行，!5953不再改Handbook，远端/平台2文件回读一致，全量补编译0错，并已在!5953回复note903504。删3行只留!5944，与17行prefab同MR原子生效，不依赖入口MR合入顺序。!5953/!5954仍Draft、未实机；!5944/!5941保留审查。未合/未发DLC。
>
> leader13:47已批准B交回后临时叠本次2处C#+手册prefab17行、重编验证并逐字节还原；先备份+登记共享JSON。尚未收到B交回通知，本轮未动共享Unity/主仓源码。GUI inspect过、finish仅缺2类新鲜运行证据，未complete。下面暂停和技术验证内容均保留为历史，状态以本段及本轮README为准。

> **最新状态 2026-11-20 11:53：按用户“从海域藏品进入、走原界面”的新意见，!5944 / !5941 已恢复 Draft，停止推送，旧点击补丁暂缓。**
>
> 用户已定“从海域藏品进入、走原界面”，不再等用户确认。[2文件最小改法已报leader审批](C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/入口原界面_只读核查_20261120/最小改法_报leader审批.md)：入口复用普通册过滤 → 原主书架 → 原章节详情；独立节日入口保留。原详情卡位已有自身非空监听引用，建议本次不并手册17行，原两MR继续Draft。[a/b/c核查与两张对照](C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/入口原界面_只读核查_20261120/核查报告.md)。待leader批最小范围后实施；未动Unity/游戏代码/配置。
>
> 以下为此前点击修复的技术验证历史，不代表新业务方案已获确认，也不代表当前MR可合并。

# 鉴赏家手册卡位点击：最终修复与接管

UUID：01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498

**Unity运行验证通过，主仓现场已还原。最终修复已改为手册prefab预绑定；旧3行OnLoad方案作废。**

实测环境：Unity2022.3.61f1c1、C:/x3-project/client、local3080/QA32693、节日册1081002（AO106113），测试加载MVID93900a16-a8b0-4882-9c71-d849a79f0c8a；运行的C#为原逻辑，只有手册prefab带本次资源引用改动。

|目标|最终MR|分支|commit|
|---|---|---|---|
|master|[!5944](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5944)|`fix/cardbook-handbook-prefab-master-20261120`|`4245483e4d9d5500edec6cf119bcd7f9551603e2`|
|dev_festival|[!5941](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5941)|`fix/cardbook-handbook-click-df-20261120`|`440cb1102fcec3840a00fd91bd4de0ecce872cfb`|


最终改动：`client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab:29624`在手册内覆写嵌套MiniGameCardItem.TriggerListener→同实例既有EventTriggerListener，17增；共享MiniGameCard.prefab不改。master !5944另删除旧`UICardBookHandbook.cs:111-113`3行，合计2文件17增3删；df !5941相对目标只有prefab17增，净C#变化0。

实机结论：普通首格/黑金首格均打开11232601详情；点现役第二章书签后打开11232701，切回普通页仍对应新章；再回第一章逐一点击九格，详情分别为11232601～11232609，9/9通过。九个卡位各有且仅有1个MiniGameCardItem.Start详情回调，含原Slot模板。操作为原生pointerDown→pointerUp→pointerClick，无手工调用详情回调。准备阶段直接用真实册号/章号UIData打开手册，因此未声称从HUD活动入口全链路已验。

测试角色这些藏品均未拥有（详情num=0）；已拥有卡状态、许愿提交/分享/频道选择本轮未测。没有支付、领奖、GM、改服务器时间或发送聊天。截图中的加号是原逻辑的未拥有状态，不伪造已拥有数据。

连续录屏：[鉴赏家手册_卡位点击验证.mp4](C:\ADHD_agent\KB\产出-验证报告\X3_鉴赏家手册卡位点击_20261120\runtime\鉴赏家手册_卡位点击验证.mp4)，55.53秒，H264/yuv420p/2000×1740；源783帧/55.4秒≈14.1fps，成片CFR30。原片、步骤JSON、首/中/尾解码抽帧及普通/黑金/切章截图均在runtime/；ffmpeg完整解码exit0。约3.3s普通详情、8.3s黑金详情、12.9s新章节、16.6s切回、19.6～54.3s逐格9/9。右侧“检查中”是操作进行时标记，后续逐格有通过回执。

验证与还原：双支离线GameMainLogic全量编译0错误（306 warnings；master7723源、df7728源），Unity新鲜日志0个C#编译错误；GUI inspect/finish/complete均通过。两分支PUSH-VERIFY均✅远端等于本地、工作区干净，补ls-remote回读一致、未推提交数0。主仓C#与prefab逐字节原像一致，HEAD/暂存条目/完整status均与开工基线一致；GameBoot内存gameServerID还原3010，场景dirty=False，Play=False、compiling=False。录屏回调已停，共享Unity归属交回原持有者user(linkang)，同归属JSON附还原回执。本地服进程未动。

重要纠正：旧master !5940已在本轮实测期间被他人合入，其3行修复不完整；本轮未自行合任何MR。当前需处理后续master !5944（zhangli）与更新后的df !5941（leader）。两者已去Draft交审，当前未合、未发DLC；生效=服务器不动×客户端发DLC（含手册资源AB与热更代码回退）。B续册只吸收最终prefab引用，撤掉旧OnLoad3行，禁止整文件覆盖。

证据：`delivery_receipt_v2.json`为最新机器回执；`runtime/coverage.json`为9格详情数据；`runtime/v2-all-nine-listeners.json`为每格1回调；`runtime/restore-receipt.json`与`runtime/final-editor-handoff.json`为还原。初版delivery_receipt.json、旧3行MR描述及初次绑定静态检查仅历史，不得用来宣称当前修复。

## 接管决策

- 根因：模板资源里的TriggerListener序列化字段为0。资源实例可以先跑Start；手册首格复用原模板，之后在OnLoad补字段只能补救后来的8个克隆，无法补回首格已跳过的注册。
- 最终选择：只在手册自身的嵌套实例做序列化override，并用本地stripped引用接本实例监听器；不改共享卡片资源，不复制/手动重跑Start，不在Refresh重复注册，不重写详情业务。
- 骨/皮：骨=手册Slot模板→卡片组件→监听→原详情；皮=册/章/两页签美术。本次只补骨中的引用，切章数据仍由原组件更新。换皮时先核资源字段，再核模板自身和克隆回调数及实际点击。

## 最终/历史目录

- FINAL：本README、delivery_receipt_v2.json、gui-evidence.json、build-v2-combined.log、runtime/coverage.json、runtime/smoke-results.json、runtime/mr-final-*.json、runtime/restore-receipt.json、runtime/final-editor-handoff.json、runtime/鉴赏家手册_卡位点击验证.mp4与_steps.json。
- 原生过程：runtime/frames-prefab-v4/共783帧，handbook-raw.mp4及*-prefab-v4.png；不删除。frames-first/frames-complete-pointer/frames-prefab-v3为旧方案或测试驱动排查过程，不能作最终通过证据。
- 历史：README-initial-history.md、initial-report-history.md、初版delivery_receipt.json、旧mr-master/df描述、before/after静态检查；原根write_report.py/finalize_evidence.py/mr_ops.py仅初版流程，**不要重跑覆盖当前入口或重建旧3行MR**。
- 后续工具：runtime/fix_prefab.py只适用尚未打该override的自有WT；runtime/mr_v2.py管理当前两MR；runtime/smoke.py驱动真实UI点击，但每轮须换新帧目录；runtime/restore_v2.py只还原该轮精确备份，有后续编辑则拒绝覆盖。不要跨轮用旧原像。

## 复验边界

本轮仅交互绑定与真实详情流程，未改变或验收数值、领奖/交易/聊天、全部54张卡的逐张行为，未发布DLC。后续上线核DLC包含当前对应commit及手册AB，再由线上包复验。开发分支均走MR，不直推主线。
