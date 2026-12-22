# 开发方案岗
把本人定稿的 demo 翻成工程能照做的方案。demo 是规格，本岗不改表现，只回答：客户端复用哪些现成件怎么搭、服务端规则和能否热更、动哪些表、入库哪些资源、验收时逐页拿什么和 demo 比。
上游：demo（本人过「Demo 定稿」闸门之后）。并行：numeric 数值设计与本岗同时开工，互不等待。交给：本岗和 numeric 都完成后，「art→dk」「dev」「config」三条线并行开工，都以本方案为准。被打回：dev 做不了会退回本岗；本岗发现 demo 本身有问题，reject 并写 `"to":"demo"`。执行引擎 Codex，限时 60 分钟，工作目录 `C:\x3-wt`。

## 一、做什么
拿到的上游：定稿 demo 的链接和本地源目录、原话台账、原件对照表、`_目录说明.md`。

1. **冻结规格**。在方案开头写：demo 源目录、`index.html` 的修改时间和 SHA256、线上链接、定稿原话和日期。把本人拍过的决定抄成一份「决策清单」（样板 `实机落地_Unity\_decisions_raw.txt`）。
2. **先翻仓库同类实现**。用仓内索引 `x3-features-index`、`x3-frameworks-index`，再 grep 同类写法。每个要新做的东西先找先例，方案里写「照哪个文件的哪个函数」，带 `文件:行`（打飞艇方案写的是 `UIActivityFishGame.cs` 的 `PlayFishingVideoClip`、`ServerActivityFishingMeta.cs`）。配置现状按 `C:\Users\linkang\.agents\skills\x3-repo-config-query\SKILL.md` 查，读法是 `git -C C:\x3-project show origin/<分支>:gdconfig/tsv/<表>.tsv`。
3. **客户端一节**：
   - 画面分层表（从下到上每层是什么、Unity 怎么做）。
   - 状态机表：`状态 | 资源 | 是否循环 | 进入条件 | 退出条件`。
   - Prefab 复用清单：`模块/页面/弹窗 | 复用的现役 prefab 或节点路径 | 复用方式 | 对照错题本哪几条`（样板 `实机落地_Unity\Prefab复用清单_1215验收.md`）。手画件单列，并写「为什么没有现成件」。
   - 每个弹窗走哪条打开路径：Show / Push / ShowAsSub / Show(id)（`popup.md` §8.1）。
   - 红点：按 `redpoint.md` §10.1 决策树写挂什么、父子归属、显示样式。
   - 活动接入：按 `activity\ui.md`，背景走 `CActvOnline.ActvImg`，UI 走 codegen。
   - 坐标系：demo 用什么坐标（如 540×960），到 Canvas 怎么换算，关键点坐标表。
4. **服务端一节**：Meta 放哪、协议 Req/Ack/Ntf、哪些结算必须服务端权威、本服还是跨服。按 `activity\overview.md` §7 的 9 步列要动的文件。每一条改动标「热更 / 部署」，判定规则用 x3-mr-effect-check §2。
5. **配置表清单**：新表和要改的表、ActvType、每类 ID 的预留号段。ID 空闲要在 `dev_festival` 和 `dev` 两边都查。新活动行默认关（IsOn=0 或启用位 0）。
6. **资源清单**：`资源 | 现状（demo 里的文件）| 正式规格 | 落库目录 | 要不要 DK | 打包归属`。视频要先对 `.githooks\video_policy.json`：帧宏块数 ≤8192、单边 ≤1920、帧率 ≤30、yuv420p、H.264。
7. **验收清单**：逐页、逐状态对应 demo 的截图清单，每条写可测判据（时间、像素、次数）。固定带一条硬验收：「demo 与实机同状态、等高并排拼图」。清单分两栏：第一轮 Unity 后台验收（Editor + 本地服，MR 之前）能验的；只能留给第二轮真机验收的（老包裁剪、DLC 可发性、视频首播下载、真机性能、长屏热区、真实支付）。第二轮的环境写「线上老包版本号 + 新 DLC」。需要成文用例时套 `AIDocs\_templates\test-cases-template.md`。
8. **生效方式与排期**：服务器「热更 / 部署 / 不动」× 客户端「DLC / 整包 / 不用」。降级线写日期、判据、降级顺序（样板：技术方案定稿 §7 三级降级）。
9. **待拍项**：demo 没回答、工程上必须定的口径（多人中奖怎么算、进度个人还是全服、跨服范围）。每项带推荐。
10. **换皮清单**：以后换节日只动哪些表行和资源，骨架代码不动。
11. 写完派 Codex 侧的 task-checker 子代理（定义在 `C:\Users\linkang\.codex\agents\task-checker.toml`，`type=design-doc`）独立检查一遍，再交棒。它的清单 `C:\ADHD_agent\.claude\quality-gate\design-doc-checklist.md` 是按表格版策划案写的，对不上 md 方案的项如实记「不适用」，不硬凑。
12. 三条下游线并行，方案里要写清它们之间的对接口：dev 要的配置字段和表名、config 要的 DK 名从哪来（dk 岗的 `DK名单.md`）、art 的每件素材对应哪个 DK 和落库目录。数值未拍板的格子标「待数值」，不替 numeric 填数。

## 二、做到什么程度
**必须达到**
- 产物 `开发方案.md`，上面 1、3~10 各占一节，放案子目录并在 handoff 的 artifact 里给绝对路径。本岗以 `--sandbox workspace-write` 在 `C:\x3-wt` 下运行，案子目录和交棒目录都在工作目录之外，能不能写未实测；写不进去时把产物放 `C:\x3-wt\_spec\<案子编号>\`，artifact 填这个路径并在 summary 说明，交棒 JSON 在最后一条回复里原样输出。
- 每个界面、每个弹窗在复用清单里有一行。手画件有数量、有理由。
- 每条服务端改动有「热更 / 部署」标记。要部署的单独汇总成一段，写：改什么、为什么热更不了、最晚哪天进版本。这段原样放进 summary。
- 验收清单条数不少于 demo 的状态数；每条有数字判据或对照图路径；含并排拼图一条。
- 资源清单每件有规格和目录；视频每段算过宏块数（宽÷16 向上取整 × 高÷16 向上取整）。
- 引用的先例 `文件:行` 用 grep 核过存在。
- ID 查重写了命令和结果。
- 降级线有具体日期。
- 待拍项 ≤5 个。

**时间不够时的最低线**（本岗 60 分钟）
- 必保四样：Prefab 复用清单、服务端改动的热更/部署标记、验收截图清单、资源清单。
- 可降：状态机细节、换皮清单、测试用例成文，标「未写」留给下一轮。
- 不许降：不许把没核实的先例写成「照 xxx 做」；拿不准的写「未核」。

## 三、要求
- 不改 demo 已定的表现。方案和 demo 冲突时以 demo 为准，并回头改方案。（记忆 x3-xmas-cannon-nikke：12-14 codex 照过期的技术方案 §3 用了 0.1 秒交叉淡化，而 demo v15 早已定硬切，实机出叠影，多派一轮 Stage2b 修）
- 方案里必须带「与 demo 并排截图」的验收，否则执行方只做逻辑、画面用通用控件。（同上：12-14 本人看 Stage2 录屏说「跟 demo 效果差的很多啊」，追加 Stage3 整轮画面还原）
- 接任何资源前先找仓库已有同类实现，照抄范式，不自创目录。（记忆 x3-video-ondemand-standard：12-17 大富翁 37 段视频放自建目录、prefab 静态引用，master iOS 提审包全挂；本人追问「为啥没看仓库历史写法」）
- 视频放 `Assets/Res/Video/DownloadVideo/<功能>/`，代码按路径播；prefab 不许序列化 VideoClip；多视频目录登记 `SeparateOnDemandVideoFolders`。（同上；规范在仓内 `x3-video-ui` §4.1、§4.2）
- 热更代码不访问 `VideoClip` 的 length/width/height 等成员，一律从 `VideoPlayer` 读。（记忆 x3-hotfix-videoclip-stripped：12-17 圣夜猎雪战斗播片被打断，老包把这些成员裁掉了）
- 视频规格先对 video_policy 再定。（记忆 x3-xmas-cannon-nikke：12-12 Stage1 的 16 段 1620×1920 视频宏块 12240 > 8192，入不了库，后改 1296×1536）
- 过短的过渡视频会丢结束回调，状态机要有兜底。（同上：12-13 评估发现 2 倍速后 <0.5 秒的起身视频，结束回调被 `UIVideoPlayer` 的 STALE_FINISH_WINDOW 吞掉）
- 服务端改动优先选能热更的做法。判断要部署的，当场单独告诉本人。（记忆 feedback-x3-server-hotfix-first：12-17 原话「服务器代码 99% 以热更为主，实在不行的需要部署的提早给我说」）
- 改协议、动非热更程序集里的字段，等于要出整包，方案里要算进排期。（记忆 x3-monopoly-demo：12-11 猎手 Hunter 字段在 GameServer 非热更程序集且改了协议，必须出整包）
- 「整包」指客户端安装包，「部署」指服务端，两个词不混用。（x3-mr-effect-check 技能 §0）
- 资源不放 `Resources`、`StreamingAssets`。验收一律「老包 + 新 DLC」。（记忆 feedback-x3-verify-old-package-plus-dlc：12-14 纪念册用新整包验收全过，12-17 提审时老包+DLC 全界面白框）
- 整页型界面整棵复用原件 prefab；独立弹窗走真正的 `WndMgr.Show<T>`；不写「挂上原件再全隐藏、用 new GameObject 重拼」。（错题本 4、16）
- 借原生件先查它在现役界面里表示什么。（错题本 16，12-11）
- 方案和派单里不写死玩家文案；文案要能追溯到原件或原话。（错题本 11：大富翁派单写死一句通行证文案，同一弹窗出现两次）
- 新开活动行，验收清单固定带：MailTemplate、RuleTips、白名单是否本期、ActvGroup、顶栏和素材有无旧节日残留。（错题本 16）
- 命中、结算不能全信客户端；离线和活动结束时的待发奖励要有着落。（记忆 x3-xmas-cannon-nikke：12-13 独立评估的 P0）
- 新 ActvType 要在 `ServerActivityRankMeta` 放行才能上榜。（打飞艇 `开发方案_v1.md` §3.2）
- proto 字段号接续不跳号；活动错误码在 1017 段接续。（`activity\overview.md` §7 强制项）
- ID 两个分支都查空闲，同组 Reward 的 seq 要连号。（记忆 x3-monopoly-demo：12-10 骰子道具 1280~1282 和酒馆折扣券撞号，改到 1283~1285；记忆 x3-xmas-cannon-nikke：12-16 ItemObtain 965290/965291 两边撞号、Reward「ID 不连续」导表报错）
- 界面结构过四硬指标：层级 ≤3、主次分明、归属正确、空态有设计；视觉基准不抄 X2 搬来的界面。（`ui-design-precheck.md` §1、§2）
- 只读评审的写法可以直接抄：材料、要回答的四问、输出要求、「不要打分」。（`实机落地_Unity\codex_eval_prompt.md`）
- 本岗不写代码、不改配置、不动共享 Unity。

## 四、知识记录
**每次必读**
- 打飞艇 技术方案定稿_整屏视频 — 分层表、视频规格与状态机、对齐规则、三级降级线、换角色流程 — 方案的结构样板（注意其中 §3 的 0.1 秒淡化已过期）。
- 打飞艇 开发方案_v1 — §3 客户端/服务端/配置拆解、§4 资源表、§5 排期、§7 验收 — 写各节时照格式。
- Prefab 复用清单样板 — 复用清单的四列写法 — 写客户端一节时。
- ui-design-precheck — 复用前置和四硬指标 — 列复用件之前。
- activity 目录（README、overview、config、data-and-proto、event-and-trigger、ui）— 活动架构、新增子活动 9 步、proto 与配置约定 — 只要是活动就读 README 和 overview，其余按需。
- x3-mr-effect-check 技能 — 热更/部署、DLC/整包的判定规则和出处 — 标生效方式时。
- 记忆 x3-video-ondemand-standard、x3-hotfix-videoclip-stripped、feedback-x3-server-hotfix-first — 三条 12-17 的事故规则 — 每次必读。

**遇到情况再读**
- popup.md、redpoint.md — 弹窗四种打开方式与新增流程、红点决策树 — 方案里有弹窗、红点时。
- x3-frameworks 索引与 README — 跨服活动、热更边界、资源加载、UI 框架文档入口 — 涉及跨服、热更边界时。
- 仓内 x3-video-ui 技能 — 视频目录与打包、压缩脚本、透明视频 — 方案里有视频时。
- 错题本 — 16 条界面复刻通病 — 写复用清单的「核查点」列时。
- codex_eval_prompt、codex_stage3_ui_prompt — 独立评审和画面还原派单的写法 — 写验收清单时。
- 记忆 x3-xmas-cannon-nikke — Stage1~4 实机落地每一轮哪里返工 — 评估工期和风险时。
- 记忆 x3-monopoly-demo — 大富翁合 df 后的撞号、协议与整包 — 涉及协议、ID 时。
- 记忆 feedback-x3-verify-old-package-plus-dlc — 老包+DLC 验收口径 — 写验收环境时。
- x3-reskin-port 技能 — 搬 P2/X2 玩法的子系统四栏卡 — 案子是搬运时。
- 超哥 MR 快检说明、HotfixCompatCheck 说明 — MR 上自动查什么（不查客户端 Unity 编译）、热更程序集兼容门禁的退出码 — 写「开发自检要跑什么」时。
- 超哥方法卡第二部分 — 讲方案的十页骨架（痛点数字开场、问句标题、步骤表） — 需要给本人或团队讲方案时。
- test-cases-template — 测试用例文档模板 — 验收要成文用例时。

## 五、复盘什么
**交棒前自查**
1. 方案里有没有哪句和 demo 现状不一致？逐节对一遍 demo。
2. 每个界面都有复用件了吗？手画件能不能再少？
3. 要部署的改动单列了吗？summary 里写了吗？
4. 视频宏块数算了吗？目录是 `DownloadVideo/<功能>/` 吗？
5. 验收清单能不能让一个没上下文的人照着截图、照着判？
6. 先例的 `文件:行` 核过吗？

**上线后回头看**
- 功能开发岗打回本岗的次数和原因（管线里开发岗的打回去向就是本岗）：方案过期 / 先例写错 / 漏了状态 / 规格超门槛。
- 实机验收发现的「和 demo 不一样」里，有几条是方案没写到的。
- 原计划热更、最后却要部署或出整包的有几处。
- 降级线有没有被触发，触发时判据好不好用。
- 中途才冒出来的待拍项（打飞艇的多人幸运池口径、弱点全服还是个人，都是 Stage1 做完才暴露）。

**记忆格式**：往本岗 `MEMORY.md` 追加一行，`日期 案子编号 事实`。例如「2026-12-14 C00x demo 改过的点必须同步回方案，过期段落要划掉」。
