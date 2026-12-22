# X3 圣诞节日收藏册（黑五册 1081002 换皮）· 唯一入口

> 受众关心：①换装礼包里该填哪几个道具号；②这本册能不能纯配置上、卡在哪；③要拍板什么。
> 起因：用户 11-30「圣诞收藏册找个 agent 开干，然后这些道具都是那个里面的」——凌霜圣诞换装礼包 2081008（奖励组 826843，另一个窗口在 `D:/X3Worktrees/xmas-reprise-df-20261130` 做）里的鉴藏箱/自选箱/鉴赏星，改用本册道具。
> 范围：只进 dev_festival。与「集卡册×纪念卡_球星卡化」（另一套藏品系统）无关，不混做。
> 基线：df `53b0cd35b12b41a4781d99bcc48e2cc56c8ce097`（11-30 `git ls-remote` 核）；dev `37eed8207b8`（GitLab API 读）；master `746b187dd7c`。

## 一、给礼包窗口的道具号（三分支 + 在途 WT 均查空）

| 用途 | 黑五原件 | **圣诞新号** | 中文名（待定稿） | 说明 |
|---|---|---|---|---|
| 鉴藏宝箱·蓝 | 230012 | **230021** | 圣诞鉴藏宝箱·蓝 | 开 1 张 3★（奖励组 827001） |
| 鉴藏宝箱·紫 | 230013 | **230022** | 圣诞鉴藏宝箱·紫 | 1 张 4★ + 随机槽（827002→827005） |
| 鉴藏宝箱·橙 | 230016 | **230025** | 圣诞鉴藏宝箱·橙 | 1 张 5★ + 2 随机槽（827003→827006） |
| 鉴藏宝箱·红 | 230017 | **230026** | 圣诞鉴藏宝箱·红 | 1 张 6★ + 2 随机槽（827004→827007） |
| 自选宝箱 | 230014 | **230023** | 圣诞鉴藏自选宝箱 | CustomCard **2330003** → 册 1081003 |
| 鉴赏星（册专属回收币） | 230015 | **230024** | 圣诞鉴赏星 | 册 RecycleCoin；入口活动结束时回收 |
| 藏品礼盒蓝/紫/橙（资源盒） | 230018/19/20 | **沿用不新建** | 藏品礼盒 | 名称/内容无节日词，图标待开图确认（见五-5） |

号位与黑五一一对应（蓝紫自选星橙红 = +9），礼包窗口可直接替换 826843 里的 23001x。

## 二、编号总表

| 表 | 黑五 | 圣诞 | 备注 |
|---|---|---|---|
| CardGallaryBook | 1081002 | **1081003** | RecycleCoin=230024，OpenReq=actvstart 10072301 |
| CardGallaryGroup | 11071017~022 | **11071023~028** | 6 章，卡/组不跨册共享 |
| CardGallary | 11232601~11233109 | **11233201~11233709**（54 张，排布见表下） | DisplayOrder=卡号+6000（11239201~11239709，与黑五 11238601~11239109 不重叠） |
| CustomCard | 2330002 | **2330003** | Item 230023，Duration 照抄 86400000（实际被服务端延到册截止） |
| Item | 230012~017 | **230021~026** | 见一 |
| Reward 组 | 826147~153 / 826155~169 / 826162~165 / 826178 / 826182~187 | **827001~827046**（明细见三） | 8270xx 三分支+在途 WT 全空；8268xx 被圣诞其他窗口占用 |
| Reward 行 | 16191xxx | **16192001 起** | 16192xxx 全空 |
| ShopItemCfg | 1603001~007 / 1602001~004 | **1603011~017 / 1602011~014** | 新行先 IsOn=0（开关见待拍板 P3） |
| Pack | 2081001~006 | **2081101~2081106** | 2081008 已被换装礼包占用，故跳到 21011xx |
| ChainPack | 920 | **922**（921 已占） | 每日礼包三档 + 一键全买 |
| ActvOnline | 106113（黑五狂欢页签入口，GroupId 168） | **10072301**（GroupId 10024 圣诞狂欢） | TimeController=0（iGame 控时，本单不提 iGame） |
| Privilege | 120（黑金鉴赏证，21d，商店 1602） | **待拍板 P1** | 代码写死 120，见四 |
| 文本 key | `TXT_<表>_<字段>_<ID>` | 按新 ID 全套 16 语新建 | |
| 整本大奖（11-30 晚） | 铭牌 PlayerTitle 330 / 道具 82050；家具 31001110 / 道具 151110 | **PlayerTitle 334「圣夜鉴藏家」/ 道具 82062；家具 31001111「永冬王座」/ 道具 151111** | 三分支+在途 WT 查空 |
| 鉴赏证权益 | Privilege 120（21d） | **121（28d，待 !6427 合入后落）** | 查空 |
| 商店显示窗 TimeCycle | — | **723001**（黑五旧行，至 12-06）/ **723002**（圣诞行，12-08~01-04） | 查空 |

卡号排布：章 1 `11233201~209`，章 2 `11233301~309`，章 3 `11233401~409`，章 4 `11233501~509`，章 5 `11233601~609`，章 6 `11233701~709`。

## 三、换皮清单（骨 / 皮）——逐表行号段

> 骨 = 结构/数值照抄；皮 = 换 ID、换名、换图、换指针。数值一律照黑五现网（df 53b0cd35），不改。

| 模块 | 黑五源（df 行） | 骨（照抄） | 皮（换） |
|---|---|---|---|
| 册 | CardGallaryBook `1081002` | DisplayOrder 段、CardPackID 结构(4箱)、OpenTime、PrestigeOpen=0 / MaxRounds=3 / PrestigeBookRewards=[826188,826188]（续册奖资源组无节日道具，直接复用） | Id、6 组号、4 个 DK、名称描述、Rewards→827017、OpenReq→10072301、RecycleCoin→230024 |
| 章 | CardGallaryGroup `11071017~022`（df 行 23~28） | 9 卡/章、RewardsFirst/RewardsFollow/RewardsFollowExtra 结构 | 卡列表、DK（主题封面 + 组框）、名称描述、RewardsFirst→827011~016、RewardsFollow/Extra→827041~046 |
| 卡 | CardGallary `11232601~11233109`（df 行 157~210） | 星级分布 3★32/4★13/5★6/6★3 **逐位照抄**（章 1 全 3★ … 章 6 4★×3/5★×4/6★×2）、SendHonorCoin=100、Recycle 1/5/20/50、FirstGotRewards 826173~826177/826175 | Id、DK、卡名、BpFirstGotRewards 中含红箱的 826178→827022（其余 826174/826176/826179/826180 无节日道具，复用） |
| 开箱奖励 | Reward 826150~153（蓝紫橙红开包）+ 826147~149（随机槽） | 概率/星级/张数 100% 照抄 | ItemID(箱号) 与 ExtParams2(册号 1081002→1081003)；组号→827001~007 |
| 章奖 | Reward 826155~160 | 数量照抄 | 230014→230023；组号→827011~016 |
| 整本奖 | Reward 826169（铭牌 82050 黑金鉴藏家 + 家具 151110 黑金古王座） | — | **待拍板 P4**：圣诞铭牌 / 家具；先建 827017 占位 |
| 手册（鉴赏证 BP）特殊格 | Reward 826165（7001+**230017**）、826178（→826165 + 230020×2） | 数量照抄 | 230017→230026；组号 827021/827022 |
| 每日礼包 | Pack 2081001~005 + ChainPack 920 + Reward 826162~164 | 价位档 101/103/105、限购、ChainPack 参数 `5|一键全买|0|0|1|权益|权益价包` | 包号 2081101~105、Reward 827031~033（箱号换）、ChainPack 922、包名/图 |
| 鉴赏证 | Pack 2081006（$19.99，Privilege 120，TC 6001） | 价位 111 | 包号 2081106；**权益号待拍板 P1**；时长 21d→? |
| 兑换商店 | ShopGroup 163 = 1603（星/钻）+1602（权益 5 折） | 价格、限购、FixedCapacity 照抄 | 新行 1603011~017 / 1602011~014，箱号与币号换；**BF 旧行怎么关见 P3** |
| 续册（R2/R3） | Reward 826182~187（含 230014）、826188 | 开关 0、轮数 3 | 826182~187 克隆为 827041~046（230014→230023）；826188 复用 |
| 入口活动 | ActvOnline 106113（ActvType 63，Content 920，ShopID 163，ActivityBoundPacks 2081006，UIOverride=UIActvCardBookFestivalEntry，ServerMergeShield 1） | 全列照抄 | Id 10072301、GroupId 168→10024、ChainPack/Content 922、BoundPacks 2081106、ActvImg/Icon、名称描述；**ItemRecycle 新增 `230024,82062012`**（黑五挂在预购 106911 上，圣诞预购 10072148 在 !6135 未合，改挂本入口，自给自足） |
| 册解锁宿主 | 黑五 OpenReq=106911（预购 D0~D20） | — | 改为入口自身 10072301（同上理由；截止=入口活动结束） |
| DK / 图集 | `Display_CardCollectionV2.asset` / `Path_CardCollectionV2.asset`，图在 `client/Assets/Res/UI/Spirits/CardCollectionV2/` | 规格 | 全部新 key：`DK_img_card_v2_xmas_*` |
| 多语言 | Text `TXT_Item_*_23001x`、`TXT_CardGallary*_*`、`TXT_ActvOnline_*_106113` 等 | — | 按新 ID 新建，16 语 |

两层引用链（已核）：礼包/商店 → Item 230021/22/25/26.UseParameter → Reward 827001~004（Type6，ExtParams2=1081003；Type3 子组 827005~007）→ Book 1081003 → RecycleCoin 230024 → Shop 1603 新行。230023 → CustomCard 2330003 → ChoiceGroupId 1081003。

## 四、☠ 纯配置上不了的点（需程序，先列给主会话派）

客户端/服务端代码写死了黑五册的号，第二本节日册一上就踩：

| # | 位置（df 53b0cd35） | 问题 | 后果 | 建议改法 |
|---|---|---|---|---|
| C1 | `client/.../UI/Actv/UIActvCardBookFestivalEntry.cs:52 ResolveFestivalBookId` | 遍历所有 RecycleCoin>0 的册，返回**第一本已激活**的 | 黑五册解锁后永不失效（服务端 `CardBookUnlockService` 的 deadline 只是「注册时间截止」，不是过期），圣诞期间两本都激活 ⇒ 圣诞页签可能打开黑五册 | 优先取 OpenReq 宿主 = 当前活动的册（或取 deadline 最大的册） |
| C2 | `UICardBookDailyPack.cs:299` | `BookId = 1081002` 写死 | 每日礼包页跳手册进黑五册 | 用当前 bookId |
| C3 | 服务端 `ShopCardGalleryMeta.Msg.cs:19 BpPrivilegeID=120`、`Prestige.cs:59`；客户端 `UICardBookHandbook.cs:70`、`UICardBookFestival.cs:487`、`UICardBookRecycleMain.cs:184`、`FestivalAlbumNavigation.cs:142` | 鉴赏证权益写死 120 | 若圣诞证复用 120：①黑五末期买证的人（21 天）白拿圣诞手册奖；②买圣诞证的人可回头领**黑五**手册 BP 奖（服务端只校验权益+持卡） | 册表加列「BP 权益号」，服务端/客户端按册取（服务端改主程序集 ⇒ 部署+DLC） |
| C4 | `UICardBookFestival.cs:486` / `UICardBookHandbook.cs:68` / `UICardBookRecycleMain.cs:184` / `UIItemShopUnit.cs:138,222` | 商店组 163、页签 1603/1602 写死 | 只能把圣诞商品塞进 1603/1602 同页签 | 见 P3（配置可绕） |
| C5 | `UICardBookFestival.prefab` 等 | 整屏背景/标题牌/页签/底栏是黑五黑金图烘在 prefab 里，只有册 DisplayKey/2/3、章、卡图走配置 | 圣诞册外框仍是黑金感恩风 | 要么接受，要么加按册换图（代码） |

## 五、美术需求清单（风格锚 = 黑五现役卡面 `KB\产出-交互原型\X3_节日集卡册界面_20261026\美术_卡面v1\festival_card_c*.png`；GRFal/x3-media；☠不交 GPT）

| # | 件 | 张数 | 规格 | 题材建议 |
|---|---|---|---|---|
| 1 | 卡面 | 54 | 256×256 透明，单物件居中，长边≈224，四周≈16px 透明边，无文字无人物 | 见下 54 件清单 |
| 2 | 章封面 | 6 | 256×256 透明，2~3 件本章物件堆叠 | 每章一张 |
| 3 | 册图 | 3 | DisplayKey(册徽)/DisplayKey2(奖励区底板)/DisplayKey3(封面)，照黑五三张原尺寸 | 圣夜徽章 / 雪夜底板 / 册封面 |
| 4 | 宝箱 | 4 | 256×256 透明，同一箱型按品质递进（照黑五 v6：蓝橡木银箍/紫漆金边/黑漆描金/红） | 圣诞礼物箱：蓝=雪松木+银铃、紫=冬青紫漆、橙=金缎带、红=圣夜红丝绒+金星 |
| 5 | 鉴赏星 | 1 | 照 `festival_star_coin` | 雪花星 / 圣诞树顶星 |
| 6 | 组框（可选） | 2 | 照 `festival_frame_warm/blackgold` | 暖红绿 / 霜银；不做就复用黑五两框 |
| 7 | 整本大奖 | 待 P4 | 铭牌需 self/other/map 三图+NameplateDeco 登记（☠铭牌 330 曾因缺图被屏蔽）；家具需模型 | — |
| — | 自选宝箱图 | 0 | 黑五用通用 `DK_self_select_card_pack_icon_transparent`，沿用 | — |
| — | 藏品礼盒 230018~020 图标 | 0 | `DK_icon_festival_collect_giftbox_*`，阶段 2 开图确认无感恩元素 | — |

**54 件题材（与赛米拉「圣夜狂猎女王」/ 爱莉希雅「永冬女神」协调：低星章=温馨圣诞，高星章=圣夜/永冬奢华；星级位与黑五逐位一致；避开与黑五撞物件）**

| 章 | 主题 | 3★ | 4★ | 5★ | 6★ |
|---|---|---|---|---|---|
| 1 圣诞晚宴 | 9×3★ | 姜饼屋、树根蛋糕、热红酒杯、圣诞布丁、拐杖糖罐、糖霜饼干盘、蛋酒壶、史多伦面包、烤栗子袋 | — | — | — |
| 2 礼物工坊 | 8×3★+1×4★ | 摇摆木马、玩具火车、胡桃夹子士兵、手摇陀螺、布偶小熊、雪橇铃铛、精灵工具箱、礼物标签串 | 驯鹿雪橇模型 | — | — |
| 3 炉边平安夜 | 7×3★+2×4★ | 圣诞袜、冬青花环、槲寄生束、牛奶饼干盘、松果摆件、圣诞贺卡、驯鹿睡帽 | 雪花水晶球、金星树顶（手册特殊格） | — | — |
| 4 冰雪集市 | 6×3★+3×4★ | 冰晶挂球、银铃手串、毛线连指手套、复古冰鞋、雪人摆件、松枝花篮 | 水晶雪花吊坠、银质暖手炉、冰雪旋转木马 | — | — |
| 5 永冬珍藏（爱莉希雅） | 2×3★+4×4★+2×5★+1×6★ | 霜纹银勺、冰晶耳坠 | 霜银手镜、冰封玫瑰、雪狐毛领扣、极光沙漏 | 永冬冰晶权杖、霜月项链 | 永冬女神冠冕（特殊格） |
| 6 圣夜狂猎（赛米拉） | 3×4★+4×5★+2×6★ | — | 银角猎号、冬青箭袋、狼首胸针 | 圣夜猎弓、银鹿角盔、星辉雪橇铃、狂猎战旗 | 圣夜狂猎雪橇、午夜极光猎角（均特殊格） |

## 六、数值（照抄，不改）

宝箱概率/张数、兑换价（星 30/120/200/300，钻 80/400/2000，权益 5 折 40/200/1000/5000）、限购、每日礼包 $0.99/$2.99/$4.99 + 一键全买 $4.99（权益价 $2.99）、鉴赏证 $19.99、章奖/整本奖结构、回收价 1/5/20/50、首得奖励、续册（开关 0）全部照黑五 df 现网。唯一跟窗口长度有关的是鉴赏证时长（P2）。

## 七、待拍板

> **11-30 用户已拍板（覆盖下表 P1~P5）**：P1=新开权益号（选 **121**，三分支+在途 WT 查空；程序 !6427 加册表列 `BpPrivilege`/`BpPack`，合入后按十二节 5 步配）；P2=册和鉴赏证跑满 **12-08~01-04 共 4 周**（入口活动仍 iGame 控时）；P3=圣诞期黑五册不上 → 黑五旧商品限时到 12-06（见八、十二）；P4=整本大奖做圣诞版（铭牌 334+永冬王座，已落）；P5=按现清单直接批量出图（已出）。P6 C1/C2 由 !6425 做。**新增 P9 见十二节**。

| # | 事项 | 选项 | 建议 |
|---|---|---|---|
| P1 | 圣诞鉴赏证（$19.99 BP）权益号 | A 复用 120（零代码，但有四-C3 的两向串领）；B 新权益 121 + 改代码 C3（服务端部署+DLC）；C 圣诞册本期不卖鉴赏证/不开手册 BP、1602 不开 | B；赶不上就 C。**不建议 A** |
| P2 | 册/证时长 | 圣诞 4 周 12-08~01-04；排期另有「大富翁通行证/集卡册是否延到 01-07」未定 | 跟随全程（建议到 01-07，证 Duration 28d→若延则 31d） |
| P3 | 兑换商店黑五旧行 | 页签写死 1603/1602 ⇒ 圣诞行只能和黑五行同页签。A 圣诞上线时把 1603001~007/1602001~004 置 IsOn=0（需确认 df 配置生效晚于黑五结束 12-06）；B 两边都加 ShowType=3+TimeCycle 限时 | A；本单先只加圣诞行且 IsOn=0，不动黑五行 |
| P4 | 整本大奖 | 黑五=铭牌「黑金鉴藏家」+家具「黑金古王座」。圣诞需新铭牌+新家具（美术+铭牌三图+家具模型）或改别的大奖 | 用户定；本单 827017 先放占位并登记 |
| P5 | 54 件物件清单 / 章名 / 册名（暂定「圣夜鉴藏册」） | 见五 | 用户过一遍再批量出图 |
| P6 | 代码 C1/C2（必须）、C3（随 P1）、C5（可选）谁做 | — | 主会话派程序；C1 不修圣诞页签会开错册 |
| P7 | 排期 | v1.13 排期页把集卡册写在「大富翁 P1+通行证+集卡册」（第1包 12-02 封、12-10~16）与 P3；黑五册是全程 3 周挂预购。圣诞册跑全程 4 周还是跟 P1/P3？是否延到 01-07？ | 全程（与黑五一致，册收集需要时长） |
| P8 | 第1包 !6135 移除的 6 处旧箱产出（福箱集市/巡游集市各蓝紫、抢购 2/5 份阶段奖）「替代待定」 | 可直接用 230021/230022 回填 | 由第1包窗口/leader 定 |

## 八、决策记录（按模块：为什么 / 被否方案）

| 模块 | 决定 | 为什么 | 被否 |
|---|---|---|---|
| 册与道具 | 新册 1081003 + 全新 6 个道具（230021~026），卡/组全新 | 换皮清单铁律「卡/组不跨册共享」；黑五箱 ExtParams2 写死 1081002，复用就开进黑五册 | 复用 230012~017（礼包里放黑五箱=开黑五卡） |
| 资源礼盒 | 230018~020 复用 | 名称/内容无节日字样，开出的是养成资源，与册无关 | 再克隆一套（无收益、多一批 DK） |
| 无节日道具的奖励组 | 826173~177/179/180/188、826154/166/167 复用 | 内容全是 7001/11004/52003/230018~020，复用不串味 | 全量克隆（徒增 30+ 组） |
| 解锁宿主 / 回收 | OpenReq 和 ItemRecycle 都挂本册入口 10072301 | 黑五挂在预购 106911；圣诞预购 10072148 在 !6135 Draft 未合，挂过去 df 里就是断链 | 挂 10072148 |
| GroupId | 先空，待 !6135 合入后填 10024 | 10024 在 df 不存在 | 先填 10024（断链） |
| 册行顺序 | 1081003 放在 1081002 之前 | 客户端 ResolveFestivalBookId 按配置顺序取第一本已激活节日册；只是缓解，代码 C1 仍必修 | 追加到末尾 |
| DK | 全部先借黑五同位图 | 规矩是「美术→DK→配置」；美术未批量，借现役 DK 保证 DK 检查与导表通过、界面不空白 | 先写新 DK 名（DK 检查必挂） |
| 商店 | 圣诞行 1603011~017 / 1602011~014 先 IsOn=0 | 页签写死 1603/1602，黑五旧行怎么关待 P3；不动黑五现网行 | 直接改黑五行 IsOn |
| 鉴赏证 | 2081106 先 IsOn=0，Privilege 仍填 120 | 权益号写死 120 的串领风险（四-C3）待 P1 | 直接上 120 |
| 整本奖 | 827017 先复制黑五铭牌+王座占位，备注标「占位待P4」 | 导表要求组非空；入口未开不会发；占位显眼便于审查拦 | 塞钻石/美酒（自创元素） |
| 文本 | 新 ID 全套 16 语 AI 译；道具描述/一键全买描述沿用黑五通用译文 | 运行时读自动 key；黑五那几条描述不含节日词 | — |
| 美术 | 先 2 件样张对风格→11-30 用户令直接批量；**GRFal gemini**（用户规定不用 GPT 画图；样张那次用过 gpt，已弃用）；3×3 拼板一次出 9 件 | 同板同画风；拼板比单张省 9 倍调用 | 逐张生成 |
| 美术·抠图 | **全部品红幕 #FF00FF**；只抠与格子外缘连通的强品红 + 物件内封闭强品红；5★/6★ 光晕件把 AI 画的光晕连同品红一起去掉，再用程序按黑五规则补金/红外发光 | 圣诞配色红绿金白蓝都远离品红；绿幕会把冰蓝光晕混成青绿（样张实证）；AI 光晕在品红上必混成粉色，去不干净 | 绿幕 + 逐像素抠绿（把绿糖果压黑、冰光晕带青边）；grfal remove_background（软光晕吃边） |
| 美术·验真 | `美术/verify_out.py`：verify_transparency + 白/黑底差分 + 四角 alpha + 品红残留计数；73 件全过 | 「每张透明图做差分验真」 | — |
| 大奖·家具 | ~~复用黑五王座网格只改贴图~~ → **11-30 夜用户改定：新做 3D「永冬雪橇王座」**（GRFal 概念图 + tripo_p2 图生 3D，对齐现役王座规格，见十四节）；改色版保留为预制体建好前的过渡件 | 用户要新家具；雪橇+冰晶同时扣两条皮肤线 | 冰晶圣诞树（撞现役 31001038）、永冬钟楼（竖高件占格不一致） |
| 大奖·铭牌 | PlayerTitle 334「圣夜鉴藏家」：GRFal EDIT 黑五 330 同版型换圣诞配色；x3_nameplate_build 量参数（tail_rule=body，否则原生气泡右侧露绿边）；倍率/地图本体/图标适配沿用 330 | 同版型参数可沿用；量出项用工具 | 新版型（要重新调 6 张表） |
| P3 商店 | **会露，已限时**：1603 是活动型页签（ShopCfg.ShowType=2），哪个活动带 ShopID=163 开着页签就开、页内全部 IsOn 行都显示；圣诞入口 10072301 也带 ShopID 163 ⇒ 不处理则黑五钻石买黑五箱等旧行会在圣诞期露出。做法：黑五旧 11 行 `ShowType=3/ShowValue=723001`（2026-10-01~12-06 23:59:59 UTC），圣诞 11 行开 IsOn 并 `ShowType=3/723002`（12-08~01-04）。依据：服务端 `ShopMeta.CheckShowItem` case TimeCycle、`CheckShopOpen`/`UnlockShopGroup` 活动窗 | 不改黑五行字段之外任何东西；df 配置若早于 12-06 上线，黑五期间旧行照常显示 | 直接把黑五行 IsOn=0（df 若在黑五结束前生效会把黑五商店关掉） |
| P9 购证专享 | 用户选 B：圣诞单开页签 1604，权益 121 EffectParam=1604；!6427 让页签号只认权益表 | 黑五证 120 最晚有效到 12-27，同页签会白买圣诞 5 折 | A 接受；C 加购买条件（未核支持） |
| P3 黑五册 | 册本身不动配置；解锁永不失效 ⇒ 依赖 !6425 C1 防圣诞页签误开黑五册 | 用户 11-30 定 | — |

## 九、状态

- 11-30 阶段 1 摸底完成（本文）。阶段 2 落地记录见下节「阶段 2 回执」。

## 十、阶段 2 回执（11-30）

**配置（本地提交，未推、未开 MR）**
- WT：`D:/X3Worktrees/xmas-cardbook-df-20261130`（稀疏，toplevel 已核≠主仓），分支 `feature/xmas-cardbook-df-20261130`，基线 df `53b0cd35b12`。
- 提交 `c2161560234b6a5ac3fdfca6a5171c6efce1fc1e`：11 表 +219 行 / 删 0 行（只追加，不改任何黑五行）。
- 生成脚本（可重跑）：本目录 `build_xmas_cardbook.py <WT> [--apply]` + 文本 `xmas_cardbook_text.py`（列按英文表头名定位；改物件名只改 text 文件再跑）。
- 本地导表：cwd=`<WT>/gdconfig/Tools/table_exporter`，命令 `python -X utf8 -u D:/X3Export/xmas-cardbook-20261130/run_official_export.py`，**exit 0、ERROR 0**；警告 = 367 条 protoc unused import（存量）+ 1 条 HeroSkin-Club 会所素材检查跳过（未宣称通过）。日志 `D:/X3Export/xmas-cardbook-20261130/export.log`，产物 `official_export/`。导表输出全部定向 D 盘，WT 无副产物。
  - 首跑踩坑：鉴赏证包 IsOn=0 而 AO.ActivityBoundPacks 引用它 ⇒ 依赖检查报 `Pack 2081106 not existed`（IsOn=0 行被视为不存在）。改为 AO 先不绑证（P1 定后同时补绑定+开 IsOn）。
- DK：`check_dk_integrity.py --ref HEAD --base HEAD~1 --fail-incremental` exit 0，增量 BLOCKING 0 / WARN 0（存量 13 不计）；新行引用的 DK 全部已注册（全是借黑五图）。日志 `D:/X3Export/xmas-cardbook-20261130/dk_integrity.log`。
- 残留黑五号自查：新行里只剩有意复用的无节日组（826173~177/179/180/188）、230020、Privilege 120（P1）、整本奖占位 82050/151110（P4）。

**美术样张（未落库）** — 目录 `美术样张/`
- 2 件：姜饼屋（章1 3★）、永冬女神冠冕（章5 6★），各 a/b 两版，256×256 透明，透明闸门 4/4 通过。对照图 `样张对照_黑五vs圣诞.png`（左列黑五现役 c1_1 / c5_9）。
- 自查：描边粗细、半写实手绘质感、左上暖光、3/4 俯视、物件占框比例与黑五一致 ⇒ 风格可批量。
- 已知问题：冠冕的冰蓝外发光在绿幕上抠完带青绿边（发光和绿幕混色）。批量时 5★/6★ 带光晕件改用品红幕或黑底出图；普通件绿幕 + `cut_samples.py`（flood-fill 只抠外缘连通的绿，物件内的绿糖/绿树不会被抠穿；逐像素抠绿会把绿色糖果压黑，已弃）。
- GRFal 任务：x3-media task `20261130-175927-17e2` / `generate_image_72952684_1796032792`。

**没做 / 卡点**：代码 C1~C5 未改（需程序）；整本大奖、权益、商店开关、时长、GroupId 见七；54 件批量出图待 P5；未推、未开 MR、未提 iGame、未动共享 Unity 与主仓。

## 十一、代码 C1/C2 回执（11-30）
- MR [!6425](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6425)（`fix/cardbook-multibook-df-20261130` → dev_festival，commit `6300e4bde2a`，基于 df `023bb25723b`），未合并。纯客户端，生效=DLC。
- C1：`ResolveFestivalBookId(entryCfgId)` 先找 OpenReq actvstart=本入口的册，否则原规则但跳过绑在其他入口 AO 上的册；三个入口传 cfgID。C2：跳手册用当前册号；每日礼包多入口同开时取解析出本册的入口。
- 黑五单册：1081002 OpenReq=106911（非入口），走原规则分支且无跳过 ⇒ 结果与改前一致（静态推演）。
- 离线编译：改前/改后 45 条存量假错逐行相同，改动文件 0 错。证据 `D:/X3CardbookMultibook_20261130/`（gui-evidence 实机项待补）。
- 待实机：两入口同开时三入口各开对册；黑五单册回归；圣诞每日礼包链/跳手册。C3/C4/C5 未做。

### 十一-b、C3 鉴赏证按册取（11-30，用户拍板新权益号）——给配置 agent 的列定义
- MR [!6427](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6427)（`fix/cardbook-bpprivilege-df-20261130` → dev_festival，commit `768764c2d23`，基于 df `a0cc91d5515`），未合。生效=**服务端部署重启 + DLC**（生成的 CfgProtos 进服务端主程序集；代码须与含新列的 bytes 同批上）。
- **CardGallaryBook 表尾新增两列**（导出端 `cs`，类型 `int`，proto 字段 19/20，不挤已有字段号）：

| 列名 | 短名 | 语义 | 1081001 | 1081002 黑五 | 1081003 圣诞（配置 agent 填） |
|---|---|---|---|---|---|
| `BpPrivilege` | 鉴赏证权益号 | 持有此 Privilege 才能领本册卡片 BpFirstGotRewards、手册黑金页开通、续册「BP 未领」判定、商店默认停 1602；0=本册无鉴赏证 | 空(0) | 120 | **新权益号**（Privilege 表新行，建议 121，先查空） |
| `BpPack` | 鉴赏证礼包号 | 手册「立即解锁」购买/价格/埋点/发货回调认的 Pack ID，该礼包须发放上一列权益；0=本册不卖证 | 空(0) | 2081006 | **2081106** |

- 配置 agent 要做：① 本 MR 合入后 rebase `feature/xmas-cardbook-df-20261130`，1081003 行补这两列（表头已由本 MR 加，别重复加列）；② Privilege 表新行（照 120 复制：时长按 P2，21d→全程）；③ Pack 2081106.Privilege 改成新号并开 IsOn、AO 10072301.ActivityBoundPacks 补 2081106（阶段 2 回执里因 IsOn=0 撤掉的绑定）；④ ChainPack 922 的「权益|权益价包」参数里的权益号改新号（每日礼包一键全买的权益价走这里，不走代码）；⑤ 1602 圣诞新行的解锁权益（商店页签解锁条件）改新号——页签号本身仍是 C4 写死 1603/1602，本次不动。
- 皮肤礼包如果要送圣诞证：Pack.Privilege 填新号即可，`UIBlackGoldSkinPack` 已改为认任一册的 BpPrivilege。
- 验证：本 WT ExportTable exit0/ERROR0；服务端 Hotfix 0 错、CardBookPrestige.Tests 30/30；客户端离线编译 45 存量假错与基线逐行同、改动 0 错。证据 `D:/X3Export/cardbook-bpprivilege-20261130/`。
- 决策：放册表而非常量/ConstCfg——一册一证天然随册换皮；被否「从 AO.ActivityBoundPacks 反推礼包再取 Pack.Privilege」（黑五册 OpenReq 挂预购 106911，不是入口 AO，链不统一）。`UIBlackGoldSkinPack.cs:392` 旧常量因落在 !6423 hunk 上下文里故意保留，!6423 合后删。

## 十二、11-30 晚 第 2 批回执（用户拍板后）

**提交**：WT 同上，`2eab7d7150bad2f190c5cdd58ac881790472a91e`（184 文件，+11728/-100），在 `c2161560234` 之上；未推、未开 MR。
- 导表：同一 wrapper，exit 0、ERROR 0，警告=367 protoc unused（存量）+1 会所素材检查跳过；日志 `D:/X3Export/xmas-cardbook-20261130/export2.log`。
- DK：`check_dk_integrity --ref HEAD --base HEAD~1 --fail-incremental` exit 0，增量 0；`tableResInfo.txt` 白名单 +72（导表产物拷回）。
- 图集分页闸（pre-commit 第 14 道）：铭牌道具图标进 `AtlasItmeIcons_P10`（当时最空，18 张）；NP_334 三张进 `NameplateAtlas` packables（`x3_nameplate_register.py` 只写了渲染缓存段、没写 packables，已手补）。⚠️页装不装得下只能 Unity 真 Pack 才知道，dev 上 Jenkins x3-AtlasPagingAutoheal 会兜。
- 黑五旧行改动只有 11 行的 ShowType/ShowValue 两格（其余字段逐格未动）；TimeCycle 新增 723001/723002（Attribution=1，绝对时间）。

**美术**（`美术/`，单文件审阅页 **`美术/圣诞收藏册_美术总览_20261130.html`**，10.25MB，77 张图全 base64，隔离目录复制核过无外链）
- GRFal gemini 13 次调用（6 卡面拼板 + 章封面 + 宝箱/币 + 册徽 + 底板 EDIT + 封面 EDIT + 铭牌 self/map EDIT + 铭牌图标 EDIT），task 均在 `~/.claude/skills/x3-media/state/tasks/20261130-20*`；原图 `美术/_raw/`（每次 2 候选，选定见 `process.py` 的 PICK）。
- 后处理 `美术/process.py`（拆格/抠品红/补品质光晕/按黑五同类件内容框缩放）→ `美术/out/`；落库 `美术/land_assets.py`；验真 `美术/verify_out.py`（结果 `verify_out.json`，73/73 通过；品红残留计数高的 9 件已逐张看过属合法内容：紫漆箱/红丝绒内衬/彩色软糖/玩具零件/极光沙漏/宝石高光；白狐毛领被 verify_transparency 误判棋盘格，差分与四角均过）。
- 章框（DisplayKey1/2）仍用黑五暖色/黑金两框（可选项，未做）。入口页签小图标 `DK_img_Activity_festival_album_tab_icon` 沿用。
- 画风差异（自查）：gemini 比黑五 gpt 件略平、略卡通，描边/视角/占框一致；用户看审阅页后不满意的按「章-序号」单张重出（改 `make_tasks.py` 单板 prompt 或单件 EDIT）。

**时长（P2）**：配置里能定的只有 ① 鉴赏证权益时长（随 !6427 落 Privilege 121 时定 **28d**；黑五 120 是 21d）② 商店圣诞行显示窗 TC723002=12-08 00:00~01-04 23:59:59 UTC（已落）。册截止=入口活动结束、自选宝箱有效期=册截止，都跟 iGame 上的入口活动时间走，**iGame 提单时入口活动请配 12-08~01-04**。

**!6427 合入后 5 步（未做，表头未动）**：在 df 最新提交上新建分支，用 `x3_row_sync_branch.py` 搬本分支两次提交的行 → ① 1081003 填 `BpPrivilege=121`、`BpPack=2081106` ② Privilege 照 120 复制 121（PrivilegeType 2 / EffectParam 1602 / Duration **28d**）③ Pack 2081106 `Privilege=121`、`IsOn=1`；AO 10072301 `ActivityBoundPacks=2081106` ④ ChainPack 922 `CustomParameters=5|2081104|0|0|1|121|2081105` ⑤（已被 !6427 定案替代，见十三节）→ 导表 exit0 → 本地提交。

**🔴 P9（新，待拍板）黑五证持有人能买圣诞 5 折**：1602 页签是「持任一 EffectParam=1602 的权益即开」。黑五证 120 时长 21 天、卖到 12-06 ⇒ 最晚持有到 12-27；12-08 起 1602 里显示的是圣诞行（TC723002），这些人不买圣诞证也能买圣诞箱 5 折和红箱。选项：A 接受（量小：黑五末周买证的人）；B 圣诞专享另开页签 1604 给 Privilege 121 用（需程序把 C4 写死的 1602 改成按册取，可并入 !6427）；C 圣诞 1602 行加购买条件（RequirementPurchase 是否支持「持某权益」未核）。建议 B。

#### 11-b 补：P9 证专享页签按册（11-30 用户拍板另开 1604；!6427 追加提交 `ba8d52daf04`）
- **不加册表列**：证专享页签号 = `BpPrivilege` 对应的 Privilege 行（`PrivilegeType=2` 专属商店）的 `EffectParam[0]`，即这张证实际解锁的货架。黑五 120 → 1602（已核配置）。理由：页签号由权益表唯一决定，册表另写一列会出现「列写 1604、权益解锁 1602」的不一致；被否方案是新增 `BpShopType` 列。
- 代码：手册/集卡册/导航/回收页的商店默认页签、`UIItemShopUnit` 限购文案与 -50% 角标，都改成按册取。服务端 `ShopMeta.UnlockShopGroup` 只按 ShowType=Privilege 通用跳过，`PrivilegeMeta:240` 按 EffectParam 解锁，没有写死 1602，未改。
- **配置 agent 要配（替代原 11-b ⑤）**：
  - ① 新 Privilege 行：PrivilegeType=2、**EffectParam=1604**，时长按 P2；
  - ② ShopCfg 新增 **1604**，照 1602 复制：ShowType=3、RefreshType=1，名称为圣诞购证专享；
  - ③ ShopGroup 163.Content 改为 `1603|1602|1604`；
  - ④ 圣诞的 5 折行和红箱行挂 ShopType **1604**（原计划的 1602011~014 改成 1604 段），黑五 1602 行不动；
  - ⑤ 1603 普通页签仍共用（C4 不做）。
- 黑五行为：1081002 → 120 → 1602，等于原来写死的常量。验证：服务端 0 错、Tests 30/30；客户端离线编译 45 条存量假错逐行相同；本轮没改 tsv，沿用上轮导表 exit 0。

## 十三、11-30 夜 P9=B 回执：圣诞购证专享页签 1604

- 用户选 B；!6427 定案：**证专享页签不加册表列，直接取本册 `BpPrivilege` 那条权益的 `EffectParam[0]`**（页签号只认权益表）。
- 已做（提交 `dcb7601cfe7` + `4a1f22e2c3e`）：Privilege **121**（PrivilegeType 2 / EffectParam **1604** / Duration **28d**）；ShopCfg **1604**「圣诞购证专享」（克隆 1602：ShowType 3、RefreshType 1）；商店组 163 Content=`1603|1602|1604`；圣诞 5 折与红箱 4 行 1602011~014 → **1604001~004**（ShopType 1604，仍 TC723002 限时）；黑五 1602 行不动；Text 2 行 16 语。导表 exit0、ERROR 0。ID 三分支+在途 WT 查空。
- **!6427 合入后剩余（未做）**：在 df 最新提交上用 row_sync 重建本分支 → 1081003 填 `BpPrivilege=121`、`BpPack=2081106`；Pack 2081106 `Privilege=121`、`IsOn=1`；AO 10072301 `ActivityBoundPacks=2081106`；ChainPack 922 `CustomParameters=5|2081104|0|0|1|121|2081105` → 导表 exit0 → 本地提交。

## 十四、11-30 夜 大奖家具改新 3D「永冬雪橇王座」

**现役家具摸底（链路 + 规格，df 53b0cd35 实测）**

| 环节 | 现役（黑金古王座） | 圣诞（永冬雪橇王座） |
|---|---|---|
| 道具 | Item 151110，UseEffect 12 → UseParameter 31001110 | Item 151111 → 31001111 |
| 家具配置 | FurnitureDecorate 31001110：Type 3、Size **3,3**、DKPrefabs `DK_Furniture_GoldenThrone`、Icon `DK_icon_jiaju_golden_throne`、ShowTime 1517、PropType 220000 / PropNum 100 | 31001111 同参数，名称/描述/图标换 |
| 预制体 | `client/Assets/Res/Furniture/Prefabs/ActvFurniture/Furniture_GoldenThrone.prefab`：Root → `GoldenThrone_Model`（MeshFilter+MeshRenderer，**局部缩放 1.5**）+ 家具组件脚本（guid 35e95dc5…）；无 Animator | **待 Unity 建** `Furniture_FrostSleighThrone.prefab`（照抄结构，换网格/材质） |
| 模型 | `Furniture/Furniture_GoldenThrone/Fbx/GoldenThrone.fbx`：**3D**，网格 AncientThrone2026 **2178 三角面 / 1106 顶点**，包围盒 0.66×0.61×**1.00** m（导入后），另带 3 面阴影片（预制体没用）；无骨骼、无动画；FBX 是 P2 AncientThrone2026 搬来 | `Furniture/Furniture_FrostSleighThrone/Fbx/FrostSleighThrone.fbx`：**2997 三角面 / 4015 顶点**，0.83×0.63×**1.00** m，单网格，无骨骼动画，原点在底面中心，正面朝向与现役一致 |
| 材质 / shader | `Material/Mat_Furniture_GoldenThrone.mat`，shader **X3/Tavern/AddLight_Shadow_GPUinstance**，只用一张底色贴图 | `Material/Mat_Furniture_FrostSleighThrone.mat`（照抄，贴图换） |
| 贴图 | `Texture/P2_GoldenThrone_Diffuse_LOW.tga` **1024²** RGBA（alpha 全 0），sRGB | `Texture/Xmas_SleighThrone_Diffuse.tga` 1024²（Tripo 2048 底色图缩） |
| 图标 / DK | `UI/Spirits/Furniture/icon_jiaju_golden_throne.png` 256² 透明；Path_Furniture / Path_FurnitureIcon | `icon_jiaju_frost_sleigh_throne.png`（新模型 3/4 渲染），`DK_icon_jiaju_frost_sleigh_throne` 已注册 |

**选题：永冬雪橇王座**。理由：①和黑五「古王座」同为可落座大件，占格 3×3、体量一致，替换零玩法差异；②一件同时承载两条皮肤线——雪橇=赛米拉「圣夜狂猎」，冰晶雪花靠背=爱莉希雅「永冬」；③现役已有圣诞家具「雪人」「圣诞树」（31001037/38），避开撞题。被否：冰晶圣诞树（撞 31001038）、永冬钟楼（竖高件，占格/遮挡与王座位不一致）。

**做法（全程 GRFal，不用 GPT）**：gemini 出概念图（白底 3/4，风格锚=现役王座图标+卡面）→ `generate_3d tripo_p2 quad face_limit=1500`（输出 2997 面，未再减面：与现役同量级，减面会伤 Tripo 碎 UV）→ Blender（`美术/furniture3d/process_3d.py`）：去 Tripo 辅助体、glTF 四元数转欧拉后转向（-90°）、高度缩到 1.0、原点落底面中心、导出 Unity 轴向 FBX、贴图缩 1024 TGA → 现役 vs 新 5 角度对照渲染（`美术/furniture3d/build/对照_现役黑金古王座vs永冬雪橇王座.png`，已并入美术总览页）。落库 `美术/furniture3d/land_furniture3d.py`（FBX meta 照抄现役并清空 externalObjects；贴图/材质 meta 照抄）。GRFal：概念图 1 次 + 3D 1 次。

**需要 Unity 的步骤（等钓鱼做完统一用）**
1. 导入 `Furniture_FrostSleighThrone/Fbx/FrostSleighThrone.fbx`，检查导入缩放（现役 FBX globalScale 1、useFileScale 1）与朝向。
2. 照 `Furniture_GoldenThrone.prefab` 建 `Prefabs/ActvFurniture/Furniture_FrostSleighThrone.prefab`：Root + 模型子节点（缩放先用 1.5 对齐现役，再按 3×3 格实看调）+ 家具组件；材质挂 `Mat_Furniture_FrostSleighThrone`。
3. 注册 `DK_Furniture_FrostSleighThrone`，把 31001111.DKPrefabs 从临时的 `DK_Furniture_FrostThrone`（黑五王座改色版，11-30 第 2 批做的过渡件）改指新 DK，导表。
4. 家园实机看：占格、穿插、光影（AddLight_Shadow 下金属感/冰晶是否发灰）、点击交互；必要时调贴图亮度。
5. 过渡件 `Furniture_FrostThrone`（改色王座）是否保留由用户定（不删文件）。

**工作量**：已完成部分约半天（本次）；Unity 步骤约 0.5~1 人天（含实机调缩放/光影）。

## 十五、12-01 收口进 `dev_festival` 回执（MR !6482）

- **MR**：[!6482](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6482)（非 Draft，`opened / mergeable / conflicts=False`，待 leader 审后合并，未自合）
- **分支 / 提交**：`feature/xmas-cardbook-df-20261201` @ `e2797869ccf371a21cfb5c4be76cf867d77f1b30`（基于 `origin/dev_festival` `1f695ff69a357a4d502ca501a431af408c5c338f`，独立稀疏 WT `E:/X3Worktrees/xmas-cardbook-df-20261201`，201 文件 +12368/-16，0 `.bytes` 产物）
- **4 步收口已落**：`CardGallaryBook 1081003`（`BpPrivilege=121`/`BpPack=2081106`，位于 1081002 之前）；`Pack 2081106`（`Privilege=121`/`IsOn=1`）；`ActvOnline 10072301`（`GroupId=10024`/`ActivityBoundPacks=2081106`）；`ChainPack 922`（`CustomParameters=5|2081104|0|0|1|121|2081105`）。
- **图集分页修正**：`NP_334_{self,other,map}` 改登记进分页页 `NameplateAtlas_P2.spriteatlas`（四段全写，不动满页主图集 `NameplateAtlas`）；`icon_global_festivaltitle_xmas` 补齐 `AtlasItmeIcons_P10.spriteatlas` 全部四段；pre-push `atlas paging` 一次通过。
- **顺带回填第 1 包 6 处蓝紫箱**（三分支查空、与黑五 100% 对标）：福箱集市 `103812`（`ActvExchange 9812654/9812655` → `230021/230022`）、巡游集市 `103813`（`ActvExchange 9812668/9812669` → `230021/230022`）、三期限时抢购 `8233/8234/8235`（`Reward 98601396/98601397` 组 `98222310/98222311` → `230021/230022`×1，恢复 `2|5|10` 阶段奖）。
- **验证证据**：本地官方导表 `E:/X3Export/xmas-cardbook-df-20261201/export.log` exit 0 / ERROR 0（`tableResInfo.txt` +72/-0）；19 张 TSV 双向丢行审计 `lost_df=0 / lost_src=0`；`check_dk_integrity.py --fail-incremental` exit 0（增量 BLOCKING=0/WARN=0）；`displaykey_gate.py --pre-build --ref HEAD` exit 0（15423 条 objPath BLOCKING=0）；pre-commit 与 pre-push 全套门禁无跳过一次通过。
- **遗留后续**：`FurnitureDecorate 31001111.DKPrefabs` 暂保持过渡件 `DK_Furniture_FrostThrone`，新 3D 模型与贴图材质已入库，待共享 Unity 空闲后单排建 `Furniture_FrostSleighThrone.prefab` 与切 DK；另外 `!6482` 合入后需手动触发 `dev_festival` 导表（iGame 入口活动 `10072301` 排期 12-08~01-04 另提）。

