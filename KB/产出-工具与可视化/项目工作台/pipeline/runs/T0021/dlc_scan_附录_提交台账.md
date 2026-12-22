# 附录：各活动 dev_festival 近两周提交台账（12-07 起，非合并提交）

列说明：in5161 = 是否是 gold DLC 0.10.5161 构建提交 00288f70 的祖先（cherry-pick 进 master 的会显示 N，但内容可能已在，见正文「内容比对」）。

## 圣夜截击(打飞艇NIKKE)（101 条；client 97 / server 19 / gdconfig 57）

活动路径与 5161 内容不同的文件：180 个

| 提交 | 时间 | 作者 | 侧 | in5161 | 说明 |
|---|---|---|---|---|---|
| `8198cd96c05` | 12-21 14:45 | linkang@nibirutech.com | client | N | X3NEW-圣夜截击：高档位打击与子弹表现加强（命中按档位放大并按子弹样式配色，2档起冲击波、3档起二次爆闪、4档环形火星，船体抖动/闪白随档位加重；3/4档子 |
| `f48c3d239b7` | 12-21 11:54 | linkang@nibirutech.com | client | N | X3NEW-圣夜截击：四档子弹做出区别（第2/4槽贴图挂错改正+新增黑金弹，尾迹/火星/喷焰按子弹样式配色，子弹按档位放大） |
| `3b1dca17a21` | 12-21 10:22 | linkang@nibirutech.com | gdconfig | N | X3NEW-圣诞累充白名单对齐与补漏（主线9条统一238包+圣夜截击2条补通行证3包至17包） |
| `84aa6753722` | 12-18 18:41 | linkang@nibirutech.com | client | N | X3NEW-圣夜截击：修连发时节日兑换页在后面逐发重刷导致掉帧 |
| `93ba0a87f4a` | 12-18 18:08 | linkang@nibirutech.com | client/server | N | X3NEW-圣夜截击：修连发开炮卡顿（活动红点逐发全量重算） |
| `9a18adc37fa` | 12-18 15:59 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击：主活动10072513归入截击面板组22514（照星辰命运轮主活动挂组当页签）；每日充值10072516照圣诞累充10072154/100 |
| `b278efc38d5` | 12-18 14:53 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击累充白名单补通行证贵宾票/至尊票 820051/820052 + 喝彩礼包 820053（照星辰命运轮累充收自家BP票、周年喝彩计入累充） |
| `46ad7fdf169` | 12-18 13:57 | linkang@nibirutech.com | client/gdconfig/server | N | X3NEW-圣夜截击 12-18 修一轮：炮手外观/特权等级、跨服日榜、配套活动背景、每日充值并入 |
| `bce08655720` | 12-17 21:06 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击：圣夜号船皮(ShipSkin 51)+圣夜航迹(Skin 3050)资源与配置，日榜奖励换新船/新航迹 |
| `ccb9f74eed6` | 12-17 17:08 | linkang@nibirutech.com | client | N | X3NEW-大富翁与圣夜截击视频按段打包，解除主包直引并支持跳过等待 |
| `4aa9737e02c` | 12-17 15:44 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击：13个付费礼包钻石数取整 + 免费通行证10级换1个齐射能源 |
| `a706c809c62` | 12-17 15:14 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击13个付费礼包钻石数改回整数（2495/4995/9995/24995/49995改2500/5000/10000/25000/50000） |
| `8d790b84f38` | 12-17 15:01 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击R15验收修复(U106-U109)：Combo恢复推币机原生动画与两段滚字、恢复自然转身0.32s与锁帧防闪回、炮手特权恢复原生标题/时间 |
| `c7ea8b01fa3` | 12-17 14:01 | linkang@nibirutech.com | client | N | X3NEW-圣夜截击消除开火切视频顿挫与排行榜返回栈修复：3路常驻热备解码器零冷启切换、加UILabel.Stack并去掉OpenCoronation自关窗、清 |
| `3f2fa506cbe` | 12-17 12:45 | linkang@nibirutech.com | client/gdconfig/server | N | X3NEW-圣夜截击R14实机验收修复(U95-U105)：删规则概率与门槛段、排行榜圆钮直跳圣夜加冕、外观未解锁加成、起蹲手感优化与炮口锁帧、自动炮击激活态光 |
| `8e05dc9db27` | 12-17 11:10 | linkang@nibirutech.com | client | N | fix(hotfix-compat): 热更代码不再访问 VideoClip 成员，修老包 0.10.5051 MissingMethodException |
| `2fac47d0348` | 12-16 20:18 | linkang@nibirutech.com | client | N | X3NEW-圣夜截击R13：重做无UI无文字纯净中央引导视频，下移Lv胶囊与经验环零遮挡 |
| `7fa49cd7005` | 12-16 19:58 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击获取途径 ItemObtain 改号避撞：965290→965330（df 已被圣诞航海之路占用）、965291→965331（dev 已被 |
| `6d64ae9fdd4` | 12-16 19:21 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击R12-Fix1：补活动预告背景、清参与奖残留文案、修复撤离横幅重叠与规则换行 |
| `5a5869c041f` | 12-16 18:48 | linkang@nibirutech.com | client/gdconfig/server | N | X3NEW-圣夜截击R12：写实贴图光效、齐射等级换位、白字飘字、规则概率公示、删参与奖与预览尾刀 |
| `b8a9d99e99b` | 12-16 17:12 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击升级实机引导视频、粗金经验环、击破特效与图标尾刀结算 |
| `30590a8dcf2` | 12-16 16:59 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击取消击沉/撤离参与奖（5130003/5130004 三行概率改-1，永不发放），只留尾刀奖 |
| `87c2e2b959a` | 12-16 16:48 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击击沉参与奖金色雪花20→100 |
| `7100c54c5df` | 12-16 16:43 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击尾刀宝箱加厚：保底万能传奇信物×1+随机(技能书×2 50%/1h加速×3 30%/信物×2 20%)，期望.5→7.4；击沉参与金色雪花3 |
| `c10c877b2b2` | 12-16 16:20 | linkang@nibirutech.com | client/gdconfig/server | N | X3NEW-圣夜截击齐射分射不同弱点、去黑底板与推币机原生连击还原 |
| `f2b697ddaef` | 12-16 15:59 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击飞艇每艘至少约1小时：存活15分→120分，血量参数改为 DAU×3000、钳300万~3亿、击沉×1.2/撤离×0.7（对标推币机跨服BO |
| `19fecd1f8fa` | 12-16 15:35 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击新增首进视频引导、免费刷新倒计时与高透明历史框 |
| `1d92635771f` | 12-16 15:30 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击飞艇血量下限300万→100万：按推币机9月实际用币量折算全服日伤害1.6~4.7亿，原下限下保守情景每天只沉11艘，改后58~75艘 |
| `50457345a44` | 12-16 15:17 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-传说104006/染色104010 ShowReq 改为随圣夜截击10072513开启显示；染色表色值按立绘取（原色绯红/香槟，冰蓝银霜宝蓝/冰蓝） |
| `3a9f1dae211` | 12-16 14:59 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击4阶只靠伤害不加开炮倍率：每发掉落有价值项权重回到原始×0.65（勋章1950/195、书88、1h加速64、信物20，硬木板6183） |
| `22b0ff3a3a6` | 12-16 14:45 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击炮手曲线+加冕扩档：DamagePerExp 100→2000、外装解锁 1/6/22/28（特权即到2阶、免费到不了）；每发掉落有价值项权 |
| `9c428fb323f` | 12-16 14:07 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击加冕第10档传说皮门槛回到1500万（用户12-16定） |
| `ace0871a043` | 12-16 13:56 | linkang@nibirutech.com | client/server | N | X3NEW-圣夜截击跨服尾刀奖励支持多道具列表发放与展示 |
| `d69589a9fba` | 12-16 13:23 | linkang@nibirutech.com | client/gdconfig/server | N | X3NEW-圣夜截击修复经验环层级、免费描边、外观灰钮及跨服尾刀单抽一致 |
| `4ec95bf571a` | 12-16 12:35 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击数值审核后调整：每发掉落万能传奇信物0.5%→0.3%（差额补硬木板）；加冕第10档传说皮门槛1500万→1900万（计入服务端残血/改造艇 |
| `c6c982c0d37` | 12-16 12:16 | linkang@nibirutech.com | client/gdconfig/server | N | X3NEW-圣夜截击完善双榜入口、每日福箱和炮手预览 |
| `bad06d09e07` | 12-16 11:45 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击砍法+通行证：尾刀改随机宝箱、加冕8/9档下调、飞艇按全服一艘(存活15分钟/DAU×300/300万~5000万)；新增截击通行证1082 |
| `21d421aaff6` | 12-16 11:21 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击日榜改三档（1-10永久驯鹿号+永久航迹/11-20永久航迹+7天驯鹿号/21-50勋章×100+7天航迹），加冕传说皮门槛760万→150 |
| `72e400936fa` | 12-16 11:06 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击翻译按本地化术语统一（圣夜=Holy Night、爱莉希雅=Alicia、炮手阳性、永冬女神官方译名），补规则/榜单名/获取途径/跑马灯11 |
| `29c8e80f12c` | 12-16 10:56 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击补齐13语种翻译（130条：主活动/加冕名与描述、道具、特权与补给礼包、界面提示与规则） |
| `2559242ef61` | 12-16 10:46 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击炮手特权专属图标（替换借用异族入口图）、加冕背景换截击专属、入口名改圣夜截击（原与福箱同名圣诞狂欢） |
| `74becc7ffce` | 12-16 10:25 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击周边专属美术：主入口/累充/雪花商店图标+共用背景、金色雪花货币图标并注册DK；累充改名截击累充避开异族圣夜累充；补导白名单 |
| `77fca1fe6bb` | 12-15 23:50 | linkang@nibirutech.com | client | N | X3NEW-圣夜截击修复圣诞开箱与双榜入口 |
| `cefc142ab4a` | 12-15 23:24 | linkang@nibirutech.com | client | N | X3NEW-圣夜截击排名直接展示当前榜单奖励档 |
| `7ac1136c835` | 12-15 23:18 | linkang@nibirutech.com | client | N | X3NEW-展示圣夜截击本服日榜的原生奖励页 |
| `463ba3a4e6f` | 12-15 23:10 | linkang@nibirutech.com | client/gdconfig/server | N | X3NEW-圣夜截击接入跨服飞艇幸运奖池与双榜 |
| `4292a050258` | 12-15 22:02 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-修齐总积分长文案和等待刷新间距 |
| `31f59dc9a7a` | 12-15 21:37 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击复用原生资源栏并对齐双列HUD |
| `8fcc1e611a4` | 12-15 21:28 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-圣夜截击按数值demo配第一版：掉落/补给/尾刀/榜单奖励、特权与货架能源、加冕10档、每日连锁22515、累充10072515、每日充值10072 |
| `dfd79fd421e` | 12-15 21:08 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-补齐历史奖励摘要并收口等待胶囊和榜单标题 |
| `89c052b645f` | 12-15 20:51 | linkang@nibirutech.com | client | N | X3NEW-约束德文真实字形宽度并换用不透底历史图框 |
| `c994c81a29b` | 12-15 20:41 | linkang@nibirutech.com | client | N | X3NEW-收紧加冕提示净空并清除旧包装 |
| `bdf347055c0` | 12-15 20:27 | linkang@nibirutech.com | client/gdconfig/server | N | X3NEW-修复圣夜截击第二轮盲测布局与排行 |
| `d4208e9fbf1` | 12-15 19:02 | linkang@nibirutech.com | client/gdconfig/server | N | X3NEW-修复圣夜截击盲测差异并接入分档自动炮击 |
| `07ec69a773f` | 12-15 18:09 | linkang@nibirutech.com | client | N | X3NEW-消除圣夜截击主副标题框体重叠 |
| `f73257072ea` | 12-15 18:06 | linkang@nibirutech.com | client | N | X3NEW-补交圣夜截击原生界面预制体和返场特权视频 |
| `a3cff8f30f6` | 12-15 18:02 | linkang@nibirutech.com | client/gdconfig/server | N | X3NEW-实现圣夜截击 R5 的炮击、界面及圣夜加冕活动 |
| `6d6e3c5d4a4` | 12-15 06:36 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-修正圣夜截击炮弹栏与炮手特权细节 |
| `c35792cc95a` | 12-15 05:50 | linkang@nibirutech.com | client/gdconfig | N | X3NEW-补全圣夜截击四档连击标识 |
| `4e66972d799` | 12-15 05:38 | linkang@nibirutech.com | client | N | X3NEW-按帧错开到账和视频切换 |
| … | | | | | 另 41 条见 per_actv.json |

## 船长的酒窖(猜酒杯)（28 条；client 24 / server 3 / gdconfig 16）

活动路径与 5161 内容不同的文件：0 个

| 提交 | 时间 | 作者 | 侧 | in5161 | 说明 |
|---|---|---|---|---|---|
| `117f74af405` | 12-18 13:50 | zhangli | client/gdconfig | N | X3NEW-钓鱼大师圣诞版 赛米拉圣诞水手皮肤101711资源配置+钓鱼动画按活动配置换形象 |
| `48111faf2b5` | 12-16 13:55 | zhangli | client | Y | X3NEW-活动红点后续：道具刷 Activity 时补发跟刷事件，补登记马戏扭蛋/弹弹乐商店，IPO 红点只认相关道具，删远航死代码 - 道具刷 Activi |
| `9bafb99eab9` | 12-16 13:55 | zhangli | client | N | X3NEW-活动红点后续：道具刷 Activity 时补发跟刷事件，补登记马戏扭蛋/弹弹乐商店，IPO 红点只认相关道具，删远航死代码 - 道具刷 Activi |
| `aa56a8fef0a` | 12-16 00:59 | zhangli | gdconfig | Y | X3NEW-修复0e3a4073227酒窖规则41101/41103只改了Text、配置表原文没同步 |
| `3f74d7a9826` | 12-16 00:59 | zhangli | client | Y | X3NEW-修复0e3a4073227排除标记弹出结束会撤掉倒酒动画的刷新冻结 |
| `cfcc39a7ac5` | 12-16 00:58 | zhangli | client | Y | X3NEW-修复0e3a4073227补给车开不出来时弹通用报错，与回包注释不符 |
| `c42ce8e2a03` | 12-16 00:57 | zhangli | client | Y | X3NEW-修复0e3a4073227当天免费补给没领也开断档补给车 |
| `afd01ff3ee7` | 12-15 20:46 | zhangli | client/gdconfig | Y | X3NEW-26圣诞 船长的酒窖：兑换商店的头像框由与圣诞礼物工坊重复的冰雪欢歌换成酒窖专属新框「圣夜醇酿」（道具 80366 / 头像框 10104，属性同冰 |
| `d40aa3a830c` | 12-15 20:15 | zhangli | client | Y | X3NEW-26圣诞 船长的酒窖：补给站竖版背景改为整屏等比铺满（与酒窖主界面同一铺法，切页签背景不跳）；侍酒师特权窗顶档不再拥挤（两行权益缩到 28 号、皮肤 |
| `69aa56d8ac2` | 12-15 19:50 | zhangli | client | Y | X3NEW-26圣诞 船长的酒窖：船长三段视频按露肚脐取景重出（人物缩到 0.918、整体上移，开心不限蹦跳），换底图并重量油灯投影光源 |
| `0e3a4073227` | 12-15 17:59 | zhangli | client/gdconfig/server | Y | X3NEW-26圣诞 船长的酒窖：酒券和免费来源都用完时开断档补给车（每天一次、60 分钟、三档任选一档），连续 3 轮全错由船长排除一种错酒，往杯里倒已排除的 |
| `ad71e8c5c77` | 12-15 13:04 | zhangli | client/gdconfig | Y | X3NEW-26圣诞 船长的酒窖：圣诞融合补齐入口图标/特权窗背景/半写实皮肤图，修文案并修规则窗避头尾 |
| `acca4cdd6d1` | 12-15 00:40 | zhangli | gdconfig | Y | X3NEW-修复b9beb2d86e9纪念卡110「窖藏盛宴」获取提示仍写猜酒杯活动获取 |
| `af4919ec985` | 12-15 00:37 | zhangli | client | Y | X3NEW-修复e2cfe5ba2ec酒窖每日补给免费档没接进活动页签红点 |
| `72a50ee3575` | 12-15 00:36 | zhangli | client/gdconfig | Y | X3NEW-修复e2cfe5ba2ec酒窖特权窗不封顶时只写「通关奖励×N」、读起来像全部通关奖励都加成 |
| `d130d6d8965` | 12-14 21:19 | zhangli | client/gdconfig | Y | X3NEW-26圣诞 船长的酒窖：圣诞船长·阿米娜(102005) 补女仆俱乐部资源 |
| `553bcb55ee0` | 12-14 19:50 | zhangli | client | Y | X3NEW-26圣诞 船长的酒窖：补给站背景不再被拉伸，竖版整屏背景按原比例居中铺开 |
| `d55ed6ab704` | 12-14 19:33 | zhangli | client/gdconfig | Y | X3NEW-26圣诞 船长的酒窖：每日补给列表去掉锚点礼包，只列 8 档每日朗姆酒券补给 |
| `e2cfe5ba2ec` | 12-14 18:00 | zhangli | client/gdconfig/server | Y | X3NEW-26圣诞 星辉礼堡加阶段提示/档位标签/分档门缝光；船长的酒窖执照特权改不封顶加放大镜、挂机跨档计息修正、主界面红点与挂机界面优化 |
| `b9beb2d86e9` | 12-14 10:56 | zhangli | client/gdconfig/server | Y | X3NEW-26圣诞 船长的酒窖：补给站换侍酒师执照特权、去掉蜕变功能、新纪念卡1090「为你举杯」 |
| `a2f2a056784` | 12-12 01:10 | zhangli | gdconfig | Y | X3NEW-修复b0030d12fc9补给站改兑换后酒票回收注释仍写按补给站同价 |
| `2b48d9c046d` | 12-12 01:09 | zhangli | client | Y | X3NEW-修复b0030d12fc9补给站改兑换子活动后两处红点注释仍写商店口径 |
| `be922fe9053` | 12-12 01:08 | zhangli | client | Y | X3NEW-修复b0030d12fc9酒窖礼包入口缩到0.6后松手回弹幅度未同比缩 |
| `b10a97d2959` | 12-11 18:04 | c6robot | client | Y | X3NEW-圣诞第二包补漏同步master：小红帽典藏阶梯106157+弗莱彻染色103005+普通大富翁P2整套(纪念卡1088/拼图/罗盘回收)+冰蓝银霜1 |
| `c00e74f1ac6` | 12-11 17:54 | linkang@nibirutech.com | client/gdconfig | Y | X3NEW-圣诞第二包补漏同步master：小红帽典藏阶梯106157+弗莱彻染色103005+普通大富翁P2整套(纪念卡1088/拼图/罗盘回收)+冰蓝银霜1 |
| `72076af31a9` | 12-11 17:48 | linkang@nibirutech.com | client/gdconfig | Y | X3NEW-圣诞第二包补漏同步dev：小红帽典藏阶梯106157+弗莱彻染色103005+普通大富翁P2整套(纪念卡1088/拼图/罗盘回收)+冰蓝银霜1040 |
| `13638fe01e7` | 12-11 15:47 | zhangli | gdconfig | Y | X3NEW-26圣诞 船长的酒窖通行证109302随主活动跟开并换圣诞图，活动组174外框换圣诞套 |
| `b0030d12fc9` | 12-11 14:27 | zhangli | client/gdconfig | Y | X3NEW-26圣诞 船长的酒窖换皮：阿米娜圣诞船长皮肤102005、整屏视频与UI圣诞版、主界面减负、补给站改兑换子活动109303 |

## 异族大富翁(圣夜猎雪)（45 条；client 41 / server 10 / gdconfig 5）

活动路径与 5161 内容不同的文件：5 个

| 提交 | 时间 | 作者 | 侧 | in5161 | 说明 |
|---|---|---|---|---|---|
| `542852e441e` | 12-17 20:02 | zhangli | client | N | X3NEW-异族大富翁视频超时日志去掉已删除的 useUrl，修 CS0103 编译错误 |
| `ccb9f74eed6` | 12-17 17:08 | linkang@nibirutech.com | client | N | X3NEW-大富翁与圣夜截击视频按段打包，解除主包直引并支持跳过等待 |
| `b442f14e256` | 12-17 08:24 | Yuanchao Yao | client | Y | X3NEW-修复圣夜猎雪视频迁 OnDemand 后 UIActvMonsterMonopoly 静态引用导致打包失败 |
| `b2613d1eb7a` | 12-17 08:24 | Yuanchao Yao | client | N | X3NEW-修复圣夜猎雪视频迁 OnDemand 后 UIActvMonsterMonopoly 静态引用导致打包失败 |
| `5a1599d4177` | 12-17 07:52 | Yuanchao Yao | client | Y | X3NEW-DLC 必下瘦身：回退 b7a57ec2 无功能 Unity 重导噪点（消除大地图船/主城 45MB 换哈希） |
| `d918fc3d43b` | 12-17 07:50 | Yuanchao Yao | client | N | X3NEW-DLC 必下瘦身：回退 b7a57ec2 无功能 Unity 重导噪点（消除大地图船/主城 45MB 换哈希） |
| `6aca2c24ca3` | 12-17 15:02 | linkang@nibirutech.com | client | Y | X3NEW-sync_raw_dirs 去重：master 已由 !7654 登记 MonsterMonopoly，去掉 cherry-pick 带来的重复行 |
| `4525ee3d879` | 12-17 14:47 | linkang@nibirutech.com | client | Y | X3NEW-DLC 必下瘦身：圣夜猎雪大富翁视频(37个约52MiB)与圣夜纪念册视频(6个约17MiB)标 DOWNLOAD 走 OnDemand |
| `479873fe672` | 12-17 14:50 | linkang@nibirutech.com | client | Y | X3NEW-DLC 必下瘦身：圣夜猎雪大富翁视频(37个约52MiB)标 DOWNLOAD 走 OnDemand（master） |
| `4de5c5c79f5` | 12-17 06:49 | Yuanchao Yao | client | Y | X3NEW-首包瘦身：大地图核心 Main 包升至 Tier 1 预取 + 圣夜猎雪视频迁至 OnDemand（省 52MB 必下） |
| `30064de1609` | 12-17 06:48 | Yuanchao Yao | client | N | X3NEW-首包瘦身：大地图核心 Main 包升至 Tier 1 预取 + 圣夜猎雪视频迁至 OnDemand（省 52MB 必下） |
| `c55256065f4` | 12-17 14:47 | linkang@nibirutech.com | client | N | X3NEW-DLC 必下瘦身：圣夜猎雪大富翁视频(37个约52MiB)与圣夜纪念册视频(6个约17MiB)标 DOWNLOAD 走 OnDemand |
| `9813ce4a707` | 12-17 12:59 | liuweiwei | server | Y | X3NEW-修复航海循环礼包单测缺 CollectCardMeta 空引用，猎雪告警日志去堆栈（dev） |
| `a4af41de683` | 12-17 11:22 | linkang@nibirutech.com | client | Y | fix(MonsterMonopoly): WaitClipAsync 不再访问 VideoClip.length，修老包 0.10.5051 MissingM |
| `8e05dc9db27` | 12-17 11:10 | linkang@nibirutech.com | client | N | fix(hotfix-compat): 热更代码不再访问 VideoClip 成员，修老包 0.10.5051 MissingMethodException |
| `bc8b0ab6961` | 12-16 23:29 | liuweiwei | client | Y | X3NEW-4053 修复旧安装包收到新 DLC 后闪退：异族大富翁骰子去掉 System.Numerics 向量类型 |
| `b7a57ec2ac9` | 12-14 21:47 | zhangli | client | Y | X3NEW-Unity 重新导入产生的序列化更新（无功能改动） |
| `c5b93c24a5a` | 12-14 11:19 | linkang@nibirutech.com | gdconfig | Y | X3NEW-圣诞异族大富翁P4：集市9812711小红帽→初雪精灵·佐伊5305102(ShowType3/2006按佐伊开放显示)；拼图全图大奖1520013 |
| `6d943e44a74` | 12-13 11:46 | linkang@nibirutech.com | client/gdconfig | Y | X3NEW-26圣诞df：合入!7181（AWM真机验收修复+图集分页）重建版：ItemIcons 11页重分(每页<=65，与df同649张无重无漏，取代df |
| `5c33ebcb59b` | 12-11 17:18 | linkang@nibirutech.com | client | Y | X3NEW-异族大富翁圣诞新皮：女仆俱乐部补齐 3 支（102803 reject/touch_body_low、103407 touch_body_low）， |
| `bea37b9915e` | 12-11 16:20 | c6robot | client | Y | X3NEW-异族大富翁圣诞新皮配置：102803 圣夜星辰·维奥莱特 / 103407 圣夜兔影·霍普金斯；特权3档与跨服榜TOP50改发新皮-robot-12 |
| `7e6e3c50b71` | 12-11 16:10 | linkang@nibirutech.com | client | Y | X3NEW-异族大富翁圣诞新皮：女仆俱乐部 102803/103407 各 9 支 SBS + 点击遮罩；细权杖/细剑加入 NoEdgeChokeDressCf |
| `f4d24d34c5d` | 12-11 15:40 | linkang@nibirutech.com | client | Y | X3NEW-异族大富翁圣诞新皮：霍普金斯英雄卡半身图重裁（叉腰手臂原先被裁掉，改为从全身图按0.733比例完整框入手臂与手） |
| `c79793f9bb1` | 12-11 15:29 | linkang@nibirutech.com | client | Y | X3NEW-异族大富翁圣诞新皮：霍普金斯改双脚平站（立绘/英雄卡/头像/进场SBS 同步替换） |
| `1439cbbf92f` | 12-11 15:13 | linkang@nibirutech.com | client | Y | X3NEW-异族大富翁圣诞新皮：霍普金斯进场SBS重出（v2迈步致双腿糊成一团，v3锁腿脚只动上半身） |
| `d9c936c7c6b` | 12-11 15:03 | linkang@nibirutech.com | gdconfig | Y | X3NEW-异族大富翁圣诞新皮配置：HeroSkin 102803 圣夜星辰·维奥莱特/103407 圣夜兔影·霍普金斯 + Item 5302803/5303 |
| `083883f9c7c` | 12-11 15:03 | linkang@nibirutech.com | client | Y | X3NEW-异族大富翁圣诞新皮：维奥莱特102803/霍普金斯103407 立绘·英雄卡·头像·进场SBS 落库+DK；特权3档展示道具5302802→5302 |
| `91fd7b7c8a5` | 12-11 11:30 | linkang@nibirutech.com | gdconfig | Y | X3NEW-26圣诞 异族大富翁：圣夜通行证至尊轨 Lv1 不送霍普金斯皮肤 53034，只解锁猎手（用户 12-11 定） |
| `15af2ad127f` | 12-11 10:18 | linkang@nibirutech.com | client/server | Y | X3-大富翁 攻击格伤害按当前出战猎手的棋盘倍率结算（弗莱彻100%/霍普金斯120%/维奥莱特150%，叠特权骰2档+10%/3档+20%），投骰请求带 hu |
| `d0c802066e3` | 12-11 09:56 | linkang@nibirutech.com | client/server | Y | X3-大富翁 特权3档（猎手维奥莱特）攻击加成 +20% 改 +50%（8→12/24→36，叠通行证 8→14/24→41） |
| `858bf528c87` | 12-11 09:50 | linkang@nibirutech.com | client/gdconfig/server | Y | X3NEW-补齐圣诞P4异族大富翁独立正式配置并解耦全量硬编码测试ID |
| `cfa756f76b1` | 12-11 09:49 | linkang@nibirutech.com | client/server | Y | X3-大富翁 猎手霍普金斯攻击加成 +10% 改 +20%（与特权骰相加，3档+通行证 8→11/24→34） |
| `6ea08129dba` | 12-10 21:55 | linkang@nibirutech.com | client/server | Y | X3NEW-26圣诞 异族大富翁：猎手霍普金斯（至尊通行证）攻击 +10%，与特权骰加成相加 |
| `0db9c35486f` | 12-10 21:49 | linkang@nibirutech.com | client/server | Y | X3NEW-26圣诞 异族大富翁：特权不再拉满格子，改为特权骰加伤（2档+10%/3档+20%），击杀奖励改125/125/150% |
| `6af27a13a40` | 12-10 17:43 | linkang@nibirutech.com | client | Y | X3NEW-4053: render all MonsterMonopoly privilege pack rewards as native ItemUnit |
| `b31734e207c` | 12-10 16:56 | linkang@nibirutech.com | client/server | Y | X3NEW-4053 R11: standalone 6-tab hub, escalating privilege dice, Epic skin 53028 |
| `f0220d430ab` | 12-10 01:01 | linkang@nibirutech.com | client | Y | X3NEW-异族大富翁R10全屏特权礼包、雪晶骰外观修复、棋盘预览页签与原生UI精修 |
| `a7cba6a07b0` | 12-09 10:21 | linkang@nibirutech.com | client | Y | X3NEW-异族大富翁R9原生重构：复用原生BP/积分排行/成就礼包、修全量界面与对抗审查清零 |
| `3057c40a2d8` | 12-09 01:57 | linkang@nibirutech.com | client/server | Y | X3NEW-异族大富翁R8终版闭环：删除起点伤害、独立代币1282、猎手动画与伤害预览、三轨通行证、49.99全格满级与双页排行榜 |
| `c1df76abeec` | 12-08 23:31 | linkang@nibirutech.com | client | Y | X3NEW-异族大富翁 v51 R7 精修首领 HUD 与反击技能预告 [skip ci] |
| `041c90b0ed9` | 12-08 20:59 | linkang@nibirutech.com | client/server | Y | X3NEW-异族大富翁 v51 R6 移除点数伤、显示真实掉率和明确反击 [skip ci] |
| `93c49b37b4e` | 12-08 18:44 | linkang@nibirutech.com | client | Y | X3NEW-异族大富翁 v51 R5 翡翠回复格、猎手切换与奖励说明精修 [skip ci] |
| `61e7d803357` | 12-08 16:04 | linkang@nibirutech.com | client | Y | X3NEW-异族大富翁 v51 R4 首领 HUD、骰子与猎手棋盘精修 [skip ci] |
| `375113e5452` | 12-08 13:34 | linkang@nibirutech.com | client | Y | X3NEW-异族大富翁 v51 R3 棋盘与特权礼包精修 [skip ci] |
| `124dc96daa2` | 12-08 02:15 | linkang@nibirutech.com | client | Y | X3NEW-异族大富翁 v51 场景棋盘与 R2 真机精修 [skip ci] |

## 典藏返场转盘(贬值转盘)（31 条；client 29 / server 5 / gdconfig 8）

活动路径与 5161 内容不同的文件：21 个

| 提交 | 时间 | 作者 | 侧 | in5161 | 说明 |
|---|---|---|---|---|---|
| `8594614464b` | 12-21 15:00 | zhangli | client | N | X3NEW-回退c0017457862典藏返场大奖去重：抽中大奖/新外显/新纪念卡恢复先列进「收到物品」再弹专属获得窗（12-21定） |
| `c0017457862` | 12-21 11:18 | zhangli | client | N | X3NEW-典藏返场抽中大奖不再重复弹通用奖励窗：会自己弹获得窗的皮肤/头像框/船皮/英雄皮肤/新纪念卡从通用窗和飘字里剔除 |
| `8e72a5cb049` | 12-19 00:39 | zhangli | server | N | X3NEW-修复15d51f293b2典藏返场在线重建后客户端仍显示清零进度：回填快照后补推活动数据 |
| `59d4e438267` | 12-18 12:39 | zhangli | client/server | N | X3NEW-优化15d51f293b2典藏返场可选优化7项：选奖被拒保留已选、满级纪念卡按已拥有处理、回包丢失按钮复位、倒计时到点禁抽、发奖失败留日志、补发打点 |
| `15d51f293b2` | 12-18 10:44 | zhangli | client/server | N | X3NEW-修复典藏返场验收自查5项：改结束时间回收纪念币清零轮次、跳过动画仍弹窗、已拥有排前、缺概率公示、全部完成仍弹买币礼包 |
| `8b1073e9fde` | 12-18 01:19 | zhangli | client | N | X3NEW-修复9c74363023f验收发现立绘子Canvas无实测收益撤回 |
| `9c74363023f` | 12-18 00:41 | zhangli | client | N | X3NEW-优化e589901f53c典藏返场大奖立绘单独一层Canvas免整窗每帧重新合批 |
| `7501aa47252` | 12-18 00:38 | zhangli | client | N | X3NEW-修复803d3061e67典藏返场转盘隐藏动画被重新打开打断时守卫与暂存不收尾 |
| `e589901f53c` | 12-17 17:46 | zhangli | client | N | X3NEW-典藏返场转盘：终极大奖为英雄皮肤时展示立绘，Spine 按骨骼包围盒对位成半身，只有视频的皮肤播立绘视频 - Grand 下加立绘窗 Portrai |
| `803d3061e67` | 12-17 14:18 | zhangli | client | N | X3NEW-典藏返场转盘：抽中纪念卡/英雄皮肤的获得窗等转完再弹；自选列表按住卡片可拖动 - 出队守卫扣留名单加 UIGetHeroShow / UIMemor |
| `936b9d8f8df` | 12-17 12:07 | zhangli | client/gdconfig | N | X3NEW-典藏返场奖池按活跃玩家持有扩品：加英雄皮肤/主城/纪念卡/头像框 |
| `af1c52f613c` | 12-17 10:57 | zhangli | client | N | X3NEW-典藏返场转盘：转动演出重做（压暗 / 拖影 / 旋涡光环 / 火花 / 过格亮光 / 中奖光柱爆点），大奖皮肤窗延到转完再弹；自选页换圣诞底板与页签 |
| `d6775c8a43b` | 12-16 14:37 | zhangli | client/gdconfig | N | X3NEW-典藏返场转盘：活动归到圣诞狂欢组（ActvGroup 10024），页签排在星辉礼堡后面 - ActvOnline 106903：GroupId 空 |
| `86fafe18939` | 12-16 12:08 | zhangli | client | Y | X3NEW-典藏返场转盘：UIPayGachaRerun 控件按 X3 规范换成原生标准件，不再拿白图染色自绘 - 逐抽消耗轨：木桩进度件 img_Activi |
| `94ccd9ca5ba` | 12-16 09:56 | zhangli | client | Y | X3NEW-典藏返场转盘：UIPayGachaRerun 档位色改为界面自带，不再引用星辉礼堡的 PayGachaTierStyle - 原因：PayGacha |
| `b6e9216bd7f` | 12-16 01:00 | zhangli | gdconfig | Y | X3NEW-修复254be8b7482典藏返场规则文档位名与转盘自选页签不一致 |
| `ec0746cea08` | 12-16 00:57 | zhangli | client | Y | X3NEW-修复37a6afe8fb9档位抽奖获得窗代抛不分活动，两活动同在线时可能不弹 |
| `7a2413330f4` | 12-16 00:56 | zhangli | client | Y | X3NEW-修复254be8b7482典藏返场自选判已拥有与服务端口径不一致 |
| `37a6afe8fb9` | 12-15 22:55 | zhangli | client/gdconfig | Y | X3NEW-典藏返场转盘：圣诞主题界面 UIPayGachaRerun（转盘页 + 自选页），ActvPayGacha 6903 走 UIOverride 打开 |
| `254be8b7482` | 12-15 20:53 | zhangli | client/gdconfig/server | Y | X3NEW-典藏返场转盘：照 P2 贬值转盘在 ActvType 69 档位模式上加「每轮自选 + 买币抽 + 逐抽涨价」，新活动 6903 配置与数值 - 规 |
| `6033ab345f7` | 12-15 13:34 | zhangli | client | Y | X3NEW-26圣诞 星辉礼堡：点门后金色流星引路把镜头带到门上，推近放慢、落门闪光与门缝竖光；修推近起步卡顿（先起播视频、出首帧再推近） |
| `c8adde01f23` | 12-15 13:34 | zhangli | client | Y | X3NEW-26圣诞 星辉礼堡：点门后金色流星引路把镜头带到门上，推近放慢、落门闪光与门缝竖光；修推近起步卡顿（先起播视频、出首帧再推近） |
| `ec516e42294` | 12-15 00:38 | zhangli | client | Y | X3NEW-修复2bbe9858899星辉礼堡两处注释与实现不符 |
| `c8f9f98997a` | 12-15 00:38 | zhangli | client | Y | X3NEW-修复2bbe9858899星辉礼堡开门演出会被活动中心自动刷新掐断 |
| `fd00415e12b` | 12-14 23:12 | zhangli | client | Y | X3NEW-26圣诞 星辉礼堡：开门推近改先平移后减速推近，点门即时按压闪光，宿主栏与页面文字按钮淡出淡入 |
| `1b1eb91b2d7` | 12-14 20:37 | zhangli | client | Y | X3NEW-26圣诞 星辉礼堡：文字描边改 BetterOutline；开门演出推近接视频不再跳变、演出时收起活动中心顶栏/底栏/页签 |
| `e2cfe5ba2ec` | 12-14 18:00 | zhangli | client/gdconfig/server | Y | X3NEW-26圣诞 星辉礼堡加阶段提示/档位标签/分档门缝光；船长的酒窖执照特权改不封顶加放大镜、挂机跨档计息修正、主界面红点与挂机界面优化 |
| `2bbe9858899` | 12-14 13:45 | zhangli | client | Y | X3NEW-26圣诞 星辉礼堡：开门改成大屏演出，镜头推近要开的那扇门再播透明开门视频，点屏可跳过 |
| `53d8ff6276f` | 12-11 16:10 | zhangli | client/gdconfig | Y | X3NEW-26圣诞 星辉礼堡：归入圣诞狂欢组、玩法说明去掉探索券、通用价格钮与折扣章、点门先确认、新开门演出、买完先开门再合并获得窗、奖池补到约6x |
| `5b0e66488ad` | 12-08 21:05 | zhangli | client/gdconfig | Y | X3NEW-星辉礼堡：不再露出探索券，没券时按钮直接是礼包价格，买完自动开门并写明额外赠送 |
| `47582ffd1d2` | 12-08 09:35 | zhangli | client | Y | X3NEW-星辉礼堡终极大奖整块可点击，打开船皮预览 |

## 限时抢购（0 条；client 0 / server 0 / gdconfig 0）

| 提交 | 时间 | 作者 | 侧 | in5161 | 说明 |
|---|---|---|---|---|---|

## 跨年折扣(折扣券第2轮)（24 条；client 20 / server 2 / gdconfig 9）

| 提交 | 时间 | 作者 | 侧 | in5161 | 说明 |
|---|---|---|---|---|---|
| `aa9c6a23e85` | 12-11 17:45 | c6robot | client | Y | X3NEW-ci: GitLab CI 裸机 Runner 试点与 30s Preflight / build-manifest 基座（同步 dev !7099 |
| `cad1d3bd4f3` | 12-09 20:31 | linkang@nibirutech.com | gdconfig | Y | X3NEW-圣诞折扣券：战车抽奖星辉礼堡2026404~409/411先不挂券，清空Pack.Allowance（用户12-09） |
| `5d8f42da881` | 12-09 20:15 | linkang@nibirutech.com | gdconfig | Y | X3NEW-圣诞折扣券可用礼包：星辉礼堡探索礼包+圣诞礼物工坊冲刺/精灵特权挂Pack.Allowance(105~109)，照黑五挂主活动锚点连锁 |
| `a88cbd29305` | 12-10 11:40 | c6robot | client | Y | X3NEW-1920 兼容审查：把脚本查得到的事实交给 AI（7 类误报一次改完）+ 旧结论过期标记 / X3NEW-建模技能改为通用出模型产线 x3-mode |
| `51b70b3038c` | 12-10 11:23 | gongliang | client/gdconfig/server | Y | X3NEW-VIP月度礼包审查修复：性价比标签串行/写死中文/背包隐藏折扣券 |
| `5099a1c74e3` | 12-09 20:37 | c6robot | client | Y | X3NEW-圣诞折扣券：战车抽奖先不挂券（撤回!6975中星辉礼堡7格）-robot-120313 |
| `60b91c5a3f8` | 12-09 20:31 | linkang@nibirutech.com | gdconfig | Y | X3NEW-圣诞折扣券：战车抽奖星辉礼堡2026404~409/411先不挂券，清空Pack.Allowance（用户12-09） |
| `a52293f2879` | 12-09 20:26 | c6robot | client | Y | X3NEW-圣诞折扣券可用礼包：星辉礼堡+礼物工坊锚点连锁挂Allowance-robot-120310 |
| `87fa5fe68bc` | 12-09 20:15 | linkang@nibirutech.com | gdconfig | Y | X3NEW-圣诞折扣券可用礼包：星辉礼堡探索礼包+圣诞礼物工坊冲刺/精灵特权挂Pack.Allowance(105~109)，照黑五挂主活动锚点连锁 |
| `281b96a464d` | 12-09 18:33 | c6robot | client | Y | X3NEW-圣诞两券同步 dev（df !6957 + !6960 逐行搬：圣诞折扣 103747 / 跨年折扣 103748 / 双倍券改圣诞包装+地牢药水族 |
| `c0f45a56b5b` | 12-09 17:53 | linkang@nibirutech.com | client/gdconfig | Y | X3NEW-圣诞两券同步 dev（df !6957 + !6960 逐行搬：圣诞折扣 103747 / 跨年折扣 103748 / 双倍券改圣诞包装+地牢药水族 |
| `d31acf05c57` | 12-09 17:48 | c6robot | client | Y | X3NEW-VIP月度专享礼包与酒馆特供三色折扣券功能开发（占位数值） / X3NEW-修复GiftMeta.VipMonthly中EndowItemData. |
| `40db3127e36` | 12-09 17:34 | c6robot | client | Y | X3NEW-圣诞双倍券改包装（股权币族）+ 跨年折扣券 AO 103748-robot-120301 |
| `61763c1c95a` | 12-09 17:27 | c6robot | client | Y | X3NEW-圣诞折扣券第1轮「圣诞折扣」AO 103747（第2包，12-18~20）-robot-120298 |
| `309808c18c2` | 12-09 17:24 | linkang@nibirutech.com | client/gdconfig | Y | X3NEW-圣诞双倍券改包装（103740/103741 背景+文案改圣诞、入口圣诞边框、地牢药水3包→股权币族×2 并入常用页）+ 跨年折扣券第2轮 AO 1 |
| `a1d4d563061` | 12-09 17:10 | linkang@nibirutech.com | client/gdconfig | Y | X3NEW-圣诞折扣券第1轮「圣诞折扣」AO 103747（克隆感恩折扣103746：同券1278/1279、同回收、返券1,10；入口组3747用圣诞边框；新 |
| `df17dec5f12` | 12-09 14:14 | gongliang | client | Y | X3NEW-酒馆特供总控条定稿：版本2两端渐隐超轻透底板+拉开刷新时间间距+放大镜置使用折扣券后 |
| `8a9b2390154` | 12-09 13:45 | gongliang | client | Y | X3NEW-折扣券明细弹窗统一改称折扣券 |
| `3396daa4135` | 12-09 13:44 | gongliang | client | Y | X3NEW-总控条居中与拉开刷新时间间距+去券名与放大镜方底+全界面统一改称折扣券 |
| `03cedd5b26d` | 12-09 12:31 | c6robot | client | Y | X3NEW-圣诞礼物工坊：工坊精灵特权（照钓鱼鱼竿链）与惊喜礼袋点一个领全部 / Merge remote-tracking branch 'origin/de |
| `b51628b8716` | 12-09 10:55 | gongliang | client | Y | X3NEW-修复酒馆持券态折扣券勾选框与剩余购买次数重叠+贝拉持券气泡裁字 |
| `6b34029f4c5` | 12-08 19:58 | gongliang | client | Y | X3NEW-提亮VIP三色折扣券明度并将进阶自选箱升级为高品紫金宝箱 |
| `373efe555c2` | 12-08 19:53 | gongliang | client | Y | X3NEW-按UI_new原生画风重制VIP三色-20%折扣券与两档自选宝箱图标 |
| `de098d2c381` | 12-07 21:49 | gongliang | client/gdconfig/server | Y | X3NEW-VIP月度专享礼包与酒馆特供三色折扣券功能开发（占位数值） |

## 圣夜纪念册S1（40 条；client 38 / server 5 / gdconfig 13）

活动路径与 5161 内容不同的文件：0 个

| 提交 | 时间 | 作者 | 侧 | in5161 | 说明 |
|---|---|---|---|---|---|
| `a851b8f2004` | 12-19 07:10 | Yuanchao Yao | client | Y | X3NEW-点空白死点修复：圣夜纪念册分享/未拥有预览页与海螺背景窄条轻点空白退回上一层 |
| `75cfebca518` | 12-19 07:10 | Yuanchao Yao | client | N | X3NEW-点空白死点修复：圣夜纪念册分享/未拥有预览页与海螺背景窄条轻点空白退回上一层 |
| `14a14ec95f7` | 12-17 17:50 | linkang@nibirutech.com | client | Y | X3NEW-圣夜纪念册卡图压缩补全：其余 70 张（卡包/横幅/卡面等）也照 MemorialCardUpgrade 统一手机端 ASTC 6x6（深度图 sc |
| `e2f9b327d16` | 12-17 17:50 | linkang@nibirutech.com | client | N | X3NEW-圣夜纪念册卡图压缩补全：其余 70 张（卡包/横幅/卡面等）也照 MemorialCardUpgrade 统一手机端 ASTC 6x6（深度图 sc |
| `98623780bae` | 12-17 09:27 | Yuanchao Yao | client | N | X3NEW-DLC 必下瘦身：圣夜纪念册图片 Res/UI/CollectCard 迁 OnDemand 并补异步按需加载（省 142.8MB） |
| `1279d894323` | 12-17 17:37 | linkang@nibirutech.com | client | N | X3NEW-圣夜纪念册卡图压缩：20 张原始格式改手机端 ASTC（15 张 6x6、5 张原写死 RGBA32 的改 4x4）+ 46 张界面图关 mipma |
| `67a05dbb6fc` | 12-17 17:37 | linkang@nibirutech.com | client | Y | X3NEW-圣夜纪念册卡图压缩：20 张原始格式改手机端 ASTC（15 张 6x6、5 张原写死 RGBA32 的改 4x4）+ 46 张界面图关 mipma |
| `40b10088d87` | 12-17 09:27 | Yuanchao Yao | client | Y | X3NEW-DLC 必下瘦身：圣夜纪念册图片 Res/UI/CollectCard 迁 OnDemand 并补异步按需加载（省 142.8MB） |
| `4525ee3d879` | 12-17 14:47 | linkang@nibirutech.com | client | Y | X3NEW-DLC 必下瘦身：圣夜猎雪大富翁视频(37个约52MiB)与圣夜纪念册视频(6个约17MiB)标 DOWNLOAD 走 OnDemand |
| `ce7eb1eb7ac` | 12-17 11:29 | linkang@nibirutech.com | client | Y | X3NEW-圣夜纪念册 !7632 审查修复：视频登记 CDN 同步、取图失败不缓存、解包视频损坏重试一次、广告脚本旧路径 |
| `4786209a1d8` | 12-17 10:49 | linkang@nibirutech.com | client | Y | X3NEW-圣夜纪念册提审回归修复：资源迁出 Resources/StreamingAssets 走 AB 热更 + 开包结果页补返回 |
| `c55256065f4` | 12-17 14:47 | linkang@nibirutech.com | client | N | X3NEW-DLC 必下瘦身：圣夜猎雪大富翁视频(37个约52MiB)与圣夜纪念册视频(6个约17MiB)标 DOWNLOAD 走 OnDemand |
| `9813ce4a707` | 12-17 12:59 | liuweiwei | server | Y | X3NEW-修复航海循环礼包单测缺 CollectCardMeta 空引用，猎雪告警日志去堆栈（dev） |
| `84ba9a7355d` | 12-17 11:29 | linkang@nibirutech.com | client | N | X3NEW-圣夜纪念册 !7632 审查修复：视频登记 CDN 同步、取图失败不缓存、解包视频损坏重试一次、广告脚本旧路径 |
| `ccc87ff7c6c` | 12-17 10:49 | linkang@nibirutech.com | client | N | X3NEW-圣夜纪念册提审回归修复：资源迁出 Resources/StreamingAssets 走 AB 热更 + 开包结果页补返回 |
| `98d95879cca` | 12-16 20:52 | zoe | gdconfig | Y | X3NEW-维罗妮卡(1060)暂不露出：先拿掉疗愈记忆卡1066（纪念册会列出未获得的卡），投放时与英雄显示时间一起加回 |
| `4bbc9bdc33e` | 12-14 20:20 | linkang@nibirutech.com | client | Y | X3NEW-圣夜纪念册S1圣夜换装优化：接入柳柳极光灵鹿一体视频+官方皮肤预览+额外加赠4列对齐 |
| `e11d718b19b` | 12-14 15:20 | linkang@nibirutech.com | client/gdconfig | Y | X3NEW-圣夜纪念册S1界面写死中文改走多语言 |
| `aa543c4f111` | 12-14 11:07 | linkang@nibirutech.com | client | Y | X3NEW-26圣诞圣夜纪念册S1全量验收问题修复（入口/跨服榜/全面屏去缝/触发弹窗/皮肤预览） |
| `6d943e44a74` | 12-13 11:46 | linkang@nibirutech.com | client/gdconfig | Y | X3NEW-26圣诞df：合入!7181（AWM真机验收修复+图集分页）重建版：ItemIcons 11页重分(每页<=65，与df同649张无重无漏，取代df |
| `b10a97d2959` | 12-11 18:04 | c6robot | client | Y | X3NEW-圣诞第二包补漏同步master：小红帽典藏阶梯106157+弗莱彻染色103005+普通大富翁P2整套(纪念卡1088/拼图/罗盘回收)+冰蓝银霜1 |
| `c00e74f1ac6` | 12-11 17:54 | linkang@nibirutech.com | client/gdconfig | Y | X3NEW-圣诞第二包补漏同步master：小红帽典藏阶梯106157+弗莱彻染色103005+普通大富翁P2整套(纪念卡1088/拼图/罗盘回收)+冰蓝银霜1 |
| `72076af31a9` | 12-11 17:48 | linkang@nibirutech.com | client/gdconfig | Y | X3NEW-圣诞第二包补漏同步dev：小红帽典藏阶梯106157+弗莱彻染色103005+普通大富翁P2整套(纪念卡1088/拼图/罗盘回收)+冰蓝银霜1040 |
| `e21476c98f5` | 12-11 17:29 | c6robot | client | Y | X3NEW-圣夜纪念册S1实机真付费发货、StorageMeta库存打通、UTC0每日限购与纪念令BP 10072432全链路接线-robot-120749 |
| `e19972392dc` | 12-11 17:19 | c6robot | client | Y | X3NEW-26圣诞S1柳柳皮肤101404换形象+改名：冰宫星铃→极光灵鹿（7个美术文件+16语i18n）-robot-120743 |
| `7e1b22e38f6` | 12-11 16:54 | linkang@nibirutech.com | client/gdconfig/server | Y | X3NEW-26圣诞S1限定卡2003必得线1150→1500分（用户定：必的要求改一下到1500分就行） |
| `7716ba17edf` | 12-11 16:50 | linkang@nibirutech.com | client/gdconfig | Y | X3NEW-26圣诞S1皮肤礼5826680至尊盒5→7（用户定：可以7盒没问题；核心ROI 1.7x/含钻2.7x） |
| `aeadfe7457a` | 12-11 16:22 | linkang@nibirutech.com | client/gdconfig | Y | X3NEW-26圣诞S1柳柳耳语层改专属信物：新建道具1298柳柳·耳语信物，基准行14耳语列1230→1298，皮肤礼5826680送1298×1（用户定：不 |
| `c25bbf0baa8` | 12-11 15:38 | linkang@nibirutech.com | client/gdconfig | Y | X3NEW-26圣诞S1柳柳皮肤礼5826680改$99.99并加送耳语层解锁道具（用户定：只做层2，不做亲昵） |
| `8f51355ad23` | 12-11 15:29 | linkang@nibirutech.com | client/gdconfig/server | Y | X3NEW-圣夜纪念册S1实机真付费发货、StorageMeta库存打通、UTC0每日限购与纪念令BP10072432全链路接线 |
| `751583a6b76` | 12-11 15:14 | linkang@nibirutech.com | client | Y | X3NEW-26圣诞S1柳柳101404入场SBS回退v1（用户定：v2动作幅度太大）；礼包页同步回v1 |
| `cdbb0d7b121` | 12-11 15:11 | linkang@nibirutech.com | client | Y | X3NEW-26圣诞S1柳柳101404入场SBS v2：加大动作幅度（回眸贴鹿+长发披帛大幅扬起），金纱保留半透明；礼包页同步 |
| `004a33cf76a` | 12-11 14:28 | linkang@nibirutech.com | client | Y | X3NEW-26圣诞S1柳柳皮肤101404换形象为极光灵鹿：立绘/英雄卡/头像/入场SBS + S1礼包页同源展示资源（同名替换，DK不变） |
| `a6662b2f71f` | 12-11 14:10 | linkang@nibirutech.com | client/gdconfig | Y | X3NEW-26圣诞S1柳柳皮肤101404改名：冰宫星铃→极光灵鹿（HeroSkin/Item/Reward/Pack备注+16语i18n；礼包页皮肤名改取卡 |
| `42ddbfc3b1a` | 12-11 11:43 | c6robot | client/gdconfig | Y | X3NEW-修复圣夜纪念册ErrCode单行summary导致df导表scan_tid失败-robot-120699 |
| `b783cc2c9b2` | 12-11 11:36 | linkang@nibirutech.com | client | Y | X3NEW-修复圣夜纪念册ErrCode单行summary导致df导表scan_tid失败（8个ErrCodeCollectCard*改为三行summary格式 |
| `8a07f459eee` | 12-11 11:20 | linkang@nibirutech.com | client | Y | X3NEW-26圣诞圣夜纪念册S1正式配置：补齐柳柳101404三件套/30fps SBS与5枚道具图标及图集分页 |
| `ff14ecf3a07` | 12-11 11:18 | linkang@nibirutech.com | client/gdconfig/server | Y | X3NEW-26圣诞圣夜纪念册S1正式配置：AO10072431/柳柳101404/12礼包/BP9230/回收103817/16语i18n |
| `49af8075d75` | 12-10 17:41 | linkang@nibirutech.com | client | Y | X3NEW-圣夜纪念册S1 R18更新：1033柳柳SBS皮肤、P04圣诞拱门与P06卡包宝箱横幅 |
| `ffb4fe44118` | 12-10 13:13 | linkang@nibirutech.com | client/server | Y | X3NEW-26圣诞圣夜纪念册 S1 功能、UI 与动态卡面入包 (R17-Fix1) |

## 圣夜永冬鉴藏册（21 条；client 18 / server 10 / gdconfig 1）

活动路径与 5161 内容不同的文件：0 个

| 提交 | 时间 | 作者 | 侧 | in5161 | 说明 |
|---|---|---|---|---|---|
| `106c8b2159e` | 12-18 11:28 | linkang@nibirutech.com | client | N | X3NEW-修复集卡册缺卡详情橙色加号死点：可许愿复用许愿确认入口，不可许愿或预览模式隐藏加号 |
| `fed6757be9b` | 12-18 11:27 | linkang@nibirutech.com | client | Y | X3NEW-修复集卡册缺卡详情橙色加号死点：可许愿复用许愿确认入口，不可许愿或预览模式隐藏加号 |
| `e793e4fdca0` | 12-16 13:33 | Yuanchao Yao | client | Y | X3NEW-高卡顿UI性能优化（3/3 活动与视频双端）：IPO/破冰/联盟对决/补签/节日集卡（纯DLC热更） |
| `06fbd9a0523` | 12-16 13:32 | Yuanchao Yao | client | Y | X3NEW-高卡顿UI性能优化（3/3 活动与视频双端）：IPO/破冰/联盟对决/补签/节日集卡（纯DLC热更） |
| `347a151f6c2` | 12-15 17:51 | liuweiwei | client | Y | X3NEW-修复老母包调用缺失或被裁剪接口抛 MissingMethodException |
| `1a334416c2e` | 12-14 12:00 | Yuanchao Yao | client | Y | X3NEW-修复收藏页6折全购锁态按钮点击跳普通手册而非鉴赏证弹窗 |
| `98d532d55f6` | 12-14 12:00 | Yuanchao Yao | client | Y | X3NEW-修复收藏页6折全购锁态按钮点击跳普通手册而非鉴赏证弹窗 |
| `f0dfecdbf79` | 12-14 10:49 | Yuanchao Yao | server | Y | X3NEW-补齐鉴藏册解锁全链路同步与纯热更幂等自愈 |
| `ccb2a1f78f6` | 12-14 10:49 | Yuanchao Yao | server | Y | X3NEW-补齐鉴藏册解锁全链路同步与纯热更幂等自愈 |
| `9aa8729185f` | 12-14 14:19 | c6robot | client | Y | X3NEW-圣诞鉴藏册开册后部分玩家看不到：重连时重算卡册解锁表-zhangli-120874 |
| `cc34dbfa8cd` | 12-14 14:06 | linkang@nibirutech.com | server | Y | X3NEW-圣诞鉴藏册开册后部分玩家看不到：离线仍在内存的玩家重连时重算卡册解锁表 |
| `d08bc055300` | 12-14 13:35 | zoe | client | Y | X3NEW-圣夜手册普通页红藏品奖励预览按道具品质取底色，橙盒不再显示彩虹底（MCT-6aefe7f5966a） |
| `dcb1587544a` | 12-14 11:09 | linkang@nibirutech.com | client | Y | X3NEW-修复节日卡册普通页首得奖励背板按藏品星级着色：改取奖励道具自身品质背板 |
| `458e6352783` | 12-10 14:44 | Yuanchao Yao | client/server | Y | chore(cleanup): 删除注释掉的死代码（第 2 批-3：UI 活动·邮件·零散单行 / Hotfix 零散） |
| `f3f0b938e74` | 12-10 14:43 | Yuanchao Yao | client/server | Y | chore(cleanup): 删除注释掉的死代码（第 2 批-3：UI 活动·邮件·零散单行 / Hotfix 零散） |
| `341bc300b31` | 12-10 14:36 | Yuanchao Yao | client/server | Y | chore(cleanup): 删除注释掉的死代码（第 2 批-2：UI 各模块零散 / Hotfix 校验与日志） |
| `8c03a16d728` | 12-10 14:35 | Yuanchao Yao | client/server | Y | chore(cleanup): 删除注释掉的死代码（第 2 批-2：UI 各模块零散 / Hotfix 校验与日志） |
| `2dba9822d77` | 12-10 14:22 | Yuanchao Yao | client/server | Y | chore(cleanup): 删除注释掉的死代码（第 2 批-1：UI 活动·地图·邮件·卡册 / Hotfix 船只·联盟·士兵） |
| `ea0c1376868` | 12-10 14:21 | Yuanchao Yao | client/server | Y | chore(cleanup): 删除注释掉的死代码（第 2 批-1：UI 活动·地图·邮件·卡册 / Hotfix 船只·联盟·士兵） |
| `03cedd5b26d` | 12-09 12:31 | c6robot | client | Y | X3NEW-圣诞礼物工坊：工坊精灵特权（照钓鱼鱼竿链）与惊喜礼袋点一个领全部 / Merge remote-tracking branch 'origin/de |
| `4f3063b1f3e` | 12-08 11:16 | linkang@nibirutech.com | client/gdconfig/server | Y | X3NEW-同步圣诞第一周QA报告两轮修复到master（!6749 + !6803） |

