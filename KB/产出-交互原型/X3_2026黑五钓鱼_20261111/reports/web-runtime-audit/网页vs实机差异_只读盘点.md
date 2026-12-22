> **范围已更新：本文件是全活动历史快照。** 用户15:45要求仅展示钓鱼大师，当前有效差异请看[大师内13项](../master-only/大师范围差异.md)；兑换/战令/每日补给/拼图已隐藏，不再作为当前待对齐范围。历史原始证据保留。

# 网页 vs 实机差异 · 只读盘点

用户要确认的是网页哪里还不能作为实机复刻基准。**确有业务规则与窗口模板差异，不能再按3–5小时小修收尾估算。** 旧104项只证明当时网页实现的闭环，不证明它与现役客户端一致。此前五单完成，仍指V7d、用户批准的结算方案、场景鱼篓、A猪图标和录像这些具体范围。

本轮不改网页、客户端或配置，不操作Unity，不读取大图/视频进上下文；仅新增审计报告和只读取证脚本。推荐先定目标规则/刷新、排行、鱼竿礼包的优先级，再排其他界面。

## 真源与证据边界

- 按leader指定合并基线读取Git对象：`f6c7136e730eebc837eb6152f41d4e798a064cd2`，不是猜测工作树就是实机。
- 本机工作树分支实为`local/bf-df11-merge-20261027`，且有其他窗口在途修改；没有切分支、改源文件或把这些在途改动当成正式基线。
- 客户端、prefab、TSV均从该提交读取。TSV采用提交内`gdconfig/tsv/`；缺失的旧配置仓路径未被当成有效来源。
- [audit-evidence.json](audit-evidence.json)保存31份代码/配置摘录及4个prefab节点证据，带原路径、提交、行号和源指纹。TSV引用使用**物理行号**，已处理引号内多行表头。
- 网页证据统一为`revision-v2/native.js`，下文记为W，指审计时快照SHA `efde818bafaf60a99d66f8eb32a19f0b69c5eba1ddbeed487fff822f21ef4a12`。后续天气专项已修，当前入口见reports/legend-weather-fix/交付与剩余清单.md；仅改天气，未实施本表17项业务对齐。新增helper使当前W后续行号+2，本表仍保留原快照行号。
- 以下“实机基线”是代码/配置可证的行为。**当前Unity/设备实际加载哪个包、逐像素外观、未打开的既有截图画面均为实机未核。** 找到文件名不等于看过画面。

## 逐界面差异表

估时为可复用现有原生素材前提下的网页适配工时，不是已开工排期；不要求网页连接生产支付或真实服务端，本地模拟也应遵循实机字段、条件和状态。

| ID／项 | 网页现在是什么 | 实机基线是什么 | 证据（该提交原文件:行；W为网页） | 改要多久 |
|---|---|---|---|---|
| D01 排行榜 | 日榜/总榜同一通用小弹窗，固定5人，同读累计S.score；无排行/奖励切换、入榜门槛、未上榜/空榜态 | 总榜走原生通用排行；日榜有排行/奖励页、头像/自己名次、空榜、分批取前100名；总榜2086门槛10000，日榜按活动日2087等、门槛1200 | W:196；FishingGameNavigation.cs:99；FishingWeightRank.cs:48、104、123；ActvFishingGameRank表:7–14；FishingWeightRank.prefab:79、6379、6752、8202 | 3–4小时 |
| D02 鱼竿礼包 | 三档顺买和全购互斥已有；用静态图＋热区，单买直接改rod，无单买确认；全购热区始终存在，售罄仍留礼包 | 已退役UiFishingRodPkg；走ChainPack960、mode5原生UICombinationPack，三包4903086/87/88＋全购4903089；单买前确认、买过任一档隐藏全购，售罄独立窗关闭，价签/限购/奖励取实际礼包配置 | W:187、222–223；FishingGameNavigation.cs:151–168；UICombinationPack.cs:118、140、183、187、238；UICombinationPack.PackWidget.cs:34–51；Pack__ChainPack.tsv:326；UICombinationPack.prefab:2392 | 2–3小时 |
| D03 成就礼包 | 固定7行、每20耗饵升一级，硬写奖励；购买直接入账 | 入口走现役UIMonopolyAchievementPkg；按活动绑定列表10包，含Lv8新增两包；展示真实等级、配置奖励/价格、解锁/已买/限购态 | W:200、226；FishingGameNavigation.cs:83–95；UIMonopolyAchievementPkg.FishingGame.cs:38–59；ActivityMeta.FishingGame.Gift.cs:12–17、45–54；ActvOnline表:936 | 2–3小时，与D08共用等级模型 |
| D04 补饵礼包 | 每日补给页塞固定50/100饵购买，没有正式补饵礼包原生窗口/配置状态 | 正式礼包筛选当期实际下发的4903076–4903084范围，使用UIPackCommonPop多页礼包；是否显示取当前gift实例，不能凭范围全画出 | W:206、230；FishingGameNavigation.cs:124–145；ActvOnline表:936 | 1–2小时 |
| D05 额外目标·抽取规则 | 固定从FISH第6项开始，每轮顺序后移3项 | 先按轮档权重100/50/10抽档，再按该档鱼品质权重抽当前渔场已解锁鱼，最多三种且不重复；不是固定鱼序列 | W:28；FishingGameRules.cs:184–209；ActvFishingGameOrderRule表:7–12；UIActivityFishGame.cs:376–380 | 2–3小时；D05–D07合做约4–6小时 |
| D06 额外目标·刷新时机及刷新后显示 | 集齐后保留旧组三勾；下一次cast才换组。十连只处理这一组，余鱼不进入新目标组 | 当前TARGET_REFRESH=1，集齐时当批立即重抽；十连按鱼顺序结算，剩余鱼继续命中新组。客户端按ACK的orderFishIds/targetHitFishIds重绑，旧勾清除后可能已有新组命中勾，不是一律保持空白或等下竿 | W:94、100、178–180；Catch.cs:198–224、266–270；FishingGameRules.cs:135；ActvFishingGameOrderRule表:30；UIActivityFishGame.cs:371–380 | 1–2小时，与D05共用逻辑；刷组动效具体停留时长实机未核 |
| D07 额外目标·奖励与排行 | 只集齐后固定+3鱼饵，没有每种首次命中奖；累计分仅加基础鱼币 | 每种目标首次命中、集齐分别派奖；按本轮档位及钓鱼等级选奖励行。当前配置发鱼币，TARGET_SCORE=1时也加排行；不是固定3饵 | W:178–182；Catch.cs:190–195、211–224、258–265；FishingGameRules.cs:126–136；ActvFishingGameOrderRule表:25–34 | 1–2小时，包含在D05–D07联合估时 |
| D08 等级/解锁进度 | 等级=1+floor(spent/20)，每级固定20，显示最多8；礼包也沿用这个等级 | 当前渔场累计经验阈值0/20/70/170/320/520/820/1320；UI展示当前等级差与下一档差额；影响成就解锁和可抽目标鱼池 | W:95–96、200；UIActivityFishGame.cs:365–370；ActvFishingGameLevel表:8、10、12、14、16、18、20、22 | 1–2小时；先统一状态模型，避免各页再硬写 |
| D09 鱼币兑换商店 | 固定6件；有自设海螺、鱼饵兑换，遗漏大量实机SKU | 内容8502配置16件，含耳语信物5000币、纪念卡300币，以及各自限次/标签；每项按真实兑换ID/成本/数量/剩余次数显示 | W:204、227；UIActvExchange.ExchangeItem.cs:84–123；ActvOnline表:938；ActvExchange表:889–904 | 2–3小时 |
| D10 每日补给/任务 | 免费20饵＋付费50/100饵的三档购买页，没有任务进度 | 当前子活动10072109是type5任务、内容34304，共10任务：登录、其他玩法及耗饵1/5/10/20等，按配置奖励与任务完成态领取。具体日切时刻实机未核 | W:206、230；ActivityConst.cs:33；FishingGameNavigation.cs:79–81；ActvOnline表:939；ActvTask表:1349–1358 | 2–3小时；不是只换页面皮肤 |
| D11 战令 | 固定10级，spent/5决定等级，三轨恒定6/14/20鱼饵，直接解锁和领取 | type22积分BP9203，任务501等及9301驱动积分，使用奖励组9230共20级，两档礼包4903130/31；有真实进度、不同等级奖励、购买/一键领取等原生状态 | W:205、228–229；ActivityConst.cs:67；UIActvBattlePassScore.cs:149–204、341–345；ActvBattlePassScore表:92；BattlePassScoreReward表:1713–1732 | 3–4小时 |
| D12 拼图 | 5×5外形有，但每两次耗饵解一格，固定总奖励 | 拼图1846确实启用，5×5正确；任务组117含25个具体条件：累计登录、建造/招募/研究加速、公会捐献等，部分有FinishCost；奖励组1117配置驱动 | W:207、231–232；UIActvPuzzle.SquareItem.cs:35–60；ActvOnline表:988；ActvPuzzle表:52；ActvPuzzleTask表:436–460 | 2–3小时 |
| D13 鱼篓弹窗 | 场景鱼篓落板已完成；点开仍是通用四列图名数量网格，没有选中鱼详情和明确空态 | 原生UIFishBasket三列鱼卡列表，右侧选中鱼卡/名称/描述/数量，空/满分支；普通查看与订单选择是不同打开参数 | W:197；UIFishBasket.cs:17、23–24、39–74；UIFishBasket.prefab:849、1903、2748、3437 | 2–3小时；不重做已确认的场景篮子坐标 |
| D14 图鉴重量纪录 | 个人/世界记录都硬写3.425kg，无列表、玩家、时间或空态 | 按鱼请求真实纪录，记录行含排名、玩家/联盟/头像、kg及捕获时间，空纪录独立显示，弹窗锚定点击点 | W:220；UiFishingAtlas.cs:160；UiFishWeightRank.cs:28–58、116–145 | 1–2小时；可用同结构模拟数据，无需网页真接服 |
| D15 结算与结果分支 | 已接用户确认的普通/传奇/个人NEW拍立得卡；无升级解锁面板、世界纪录分支，失败仅toast/返回 | 当前客户端UiFishingResult区分普通与升级解锁；UiFishGet区分失败/世界纪录等，包含重量、解锁鱼等字段。个人NEW与世界纪录不是同一条件 | reward.js:30起；W:169–183；UiFishingResult.cs:33–43、110–116；UiFishGet.cs:35–47；UIActivityFishGame.cs:203–211；UiFishingResult.prefab:9767、10389 | 补分支约3–5小时；已批准after视觉保留，不擅自退回旧模板 |
| D16 存钱罐业务/现役版本 | 网页已用批准A猪，并展示60/120/180三档，本地每档永久一次 | **实机未核：基线内部不一致。** 客户端UIFishPiggyBank仍固定4903076单档，主入口也查此gift；同提交服务端/TSV已定义三档4903120/21/22及购买后日切规则，活动绑定有新三档。不能据旧类名把网页退回单档，也不能宣称现役包已跑通三档 | W:199、225；UIFishPiggyBank.cs:16、88–103；UIActivityFishGame.cs:327–335；FishingGameRules.cs:145–153；ActvFishingGameOrderRule表:65–67；ActvOnline表:936 | 先核实际加载版本/旧单档入口0.5–1小时，再定改哪侧和工时；A图标不重做 |
| D17 倒计时/跨日展示 | 多页hero固定04:26:39，本地daily领取标记无日期模型 | 礼包按gift结束时间启动原生倒计时，日榜按活动自然日选榜；不是所有页面永久显示同一静态时间。任务/猪的具体日切运行表现另列未核 | W:201、230；UICombinationPack.cs:130–138；FishingWeightRank.cs:48–56、90–98；ActvFishingGameRank表:8–14 | 时间模型与展示约1–2小时，跨日联动计入相关页回归 |

## 不能误修的点

- 用户原话“钓鱼这个OK的，感觉到位”批准的after.png结算样式继续保留。此轮发现数据/分支缺口，不等于要求把该卡片退回旧版Unity奖励板。
- 图鉴、排行壳页10072120/21在这份配置均关闭；拼图10072111开启。不能只读DirectTabs旧注释就删网页主界面图鉴入口，或认定拼图页不该存在。
- 原UIFishingShop市集和UiFishingRodPkg窗口都已从当前主入口退役，分别见UIActivityFishGame.cs:44、FishingGameNavigation.cs:153。不能看到旧prefab存在就拿它作新实现真源。
- 鱼竿×1/5/10和积分倍率1/1.2/1.6/2与当前Rod表一致，不作为本轮已核差异；已定稿咬钩→收线约0.17秒短溶解也不列返工。
- 104项网页自测、真实Claude无P0/P1只覆盖当时具体改动与验证范围，不能外推成上述窗口/配置全部已按实机还原。

## 现役模板的结构证据

- FishingWeightRank.prefab的Tab1/Tab2、Rank1/Rank2、MyRank1/2与B2Empty均已解析；不是凭截图印象认定缺页签。
- UICombinationPack.prefab:2392有全购按钮，布局/已购/确认逻辑由该类和PackWidget维护，不使用退役RodPkg。
- UIFishBasket.prefab:1903为列表区，另有Empty/Full及右侧按钮；原生结构不是网页通用四列网格。
- UiFishingResult.prefab:9767、10389存在升级Board2/ApprovedLevel，网页当前单一拍立得状态未包含这个分支。
- prefab嵌套实例的所有子节点未全部展开；本表不把未展开节点当“实机没有”。像素位置、既有截图内容与当前设备实际包版本仍实机未核。

## 排序与估时口径

建议先做D05–D08目标/等级/积分模型，再做D01排行和D02鱼竿礼包；否则修界面后仍会被错误状态驱动。目标刷新＋排行榜＋鱼竿礼包及一轮联合回归，粗估约10–15小时，等级统一/其他礼包和页面按实际优先级另排。D05–D07共享工时，不把分项机械相加。

**原“3–5小时收口”总估撤回。** 它没有包含这次发现的业务与模板对齐；表内都是未实施的改动估算。存钱罐冲突、实际运行像素等未核项不纳入确定承诺。全部修改仍等leader/用户定优先级，本窗口仅盘点。

可复查取证：`collect_evidence.py`只读指定提交和网页指纹，`read_commit.py`读带物理行号的代码，`read_table.py`按字段筛行并给物理行号，`inspect_prefab.py`解析同提交节点，不启动Unity。原始文件完整路径均在audit-evidence.json的sources/prefab_nodes键中。


## 配置证据原文件名索引

表内简写以此对应，所有行号均为指定提交中的物理行号；切勿用当前在途工作树替换该版本。

| 原文件 | 此次取到的有效行数 |
|---|---:|
| `gdconfig/tsv/ActvOnline__ActvOnline.tsv` | 7 |
| `gdconfig/tsv/Pack__ChainPack.tsv` | 1 |
| `gdconfig/tsv/ActvFishingGameCfg__ActvFishingGameCfg.tsv` | 1 |
| `gdconfig/tsv/ActvFishingGameLevel__ActvFishingGameLevel.tsv` | 8 |
| `gdconfig/tsv/ActvFishingGameRank__ActvFishingGameRank.tsv` | 8 |
| `gdconfig/tsv/ActvFishingGameOrderRule__ActvFishingGameOrderRule.tsv` | 49 |
| `gdconfig/tsv/ActvExchange__ActvExchange.tsv` | 16 |
| `gdconfig/tsv/ActvTask__ActvTask.tsv` | 10 |
| `gdconfig/tsv/ActvBattlePassScore__BattlePassScore.tsv` | 1 |
| `gdconfig/tsv/ActvBattlePassScore__BattlePassScoreReward.tsv` | 20 |
| `gdconfig/tsv/ActvPuzzle__ActvPuzzle.tsv` | 1 |
| `gdconfig/tsv/ActvPuzzle__ActvPuzzleTask.tsv` | 25 |
