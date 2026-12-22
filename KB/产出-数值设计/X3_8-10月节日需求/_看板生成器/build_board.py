# -*- coding: utf-8 -*-
import json, io, sys

OUT = sys.argv[1]

CTX = ("【背景】X3 万圣节：D0=10-16(周五)，10-14(周三)封包，W1 内容 10-15 前必须完成；"
       "W1=10-16~22 / W2=10-23~29 / W3=10-30~11-05（正日 10-31）。"
       "总计划=C:\\ADHD_agent\\KB\\产出-数值设计\\X3_8-10月节日需求\\万圣封包冲刺计划_20261008.md；"
       "模块清单=同目录 万圣节排期+建单文字版_20260908.md（日期以冲刺计划为准，旧文 D0=10-13 已作废）。"
       "⚠️ 10-08 实测 linkang 的 x3-project GitLab 权限丢失(404)：开工先 `git -C C:\\x3-project fetch` 验一下，仍失败就只做本地提交、不 push，并在收尾时说明。\n")

# owner: me / zl(张力) / art / pm(制作人) / ops
# kind: block(阻塞) / pack(进包) / cfg(配置) / art / decide(拍板) / anniv(周年尾巴) / qa
T = [
 # 10-08
 dict(id="T01", day="10-08", owner="me", kind="block", title="恢复 x3-project GitLab 权限",
      done="git fetch / push 恢复正常；能开 MR",
      why="不恢复=所有进包内容都提不上去，本机远端停在 9 月底看不到国庆期间他人提交",
      prompt=None, manual="找 GitLab 管理员把 linkang 加回 x3/x3-project（API 实测 404、成员列表无此项目）。恢复后跑一次 git -C C:\\x3-project fetch origin。"),
 dict(id="T02", day="10-08", owner="pm", kind="decide", title="拍板 3 项先决（①已定：沿用活动配置归我；周卡砍；预购先上）",
      done="三项都有结论并回写冲刺计划",
      why="①沿用 22 活动配置归属（张力/林康）②确认阿迪娜改号：传奇 102203/Skin03、至尊 102204/Skin04（Skin02 被在售巨斧狂战士占用）③预购连锁：A 照搬 P2 按时间解锁（要写码、必须进包）/ B 多付费档逐档解锁（纯配置）。（夜玫瑰传说档 09-16 已定 01，不用再拍）",
      prompt=None, manual="当面/钉钉拍：配置归属、阿迪娜新编号确认、预购连锁 A/B。拍完把结论贴到新窗口让 Claude 回写冲刺计划。"),
 dict(id="T03", day="10-08", owner="me", kind="art", title="发万圣美需（4 单 / 7 期）",
      done="美需发给 PM，DDL 按新 D0 写明",
      why="09-30 原 DDL 已过；开箱 2 期 / 大富翁 3 期+纪念卡 / 弹珠 1 期 / 主城节日皮 1 期",
      dep="T02②",
      prompt="整理并输出 X3 万圣节美需（4 单 / 7 期：开箱 2 期 W1/W3、大富翁 3 期 W1-W3 各带纪念卡、弹珠 1 期 W3、主城节日皮肤 1 期 W1），按新时间轴写各期上线日与美术 DDL（W1 件须 10-12 前交付进包）。真源：KB\\产出-数值设计\\X3_8-10月节日需求\\万圣节_后续需求分派单_20260911.md §三、KB\\产出-本地化与美术\\X3_9-12月美需缺口盘点_20260904.md。按 CLAUDE.md 给 PM 的信息有效度：只写做什么/尺寸/用在哪/DDL。输出可直接发的文字版。"),
 dict(id="T04", day="10-08", owner="me", kind="anniv", title="催 10-09 第二轮 W3 开服审批",
      done="15051~15061（不含 15056）全部过审",
      why="明天 12 服（2640~2750）开服，审批还没催过",
      prompt=None, manual="钉钉催审批人放行 iGame 单 15051~15061（15056 已撤）。禁自审。"),
 dict(id="T05", day="10-08", owner="me", kind="art", title="超哥的英雄卡包装 / 相框优化 → 对万圣皮肤件的影响",
      done="弄清新英雄卡框/相框规格；判定万圣皮肤卡面与本地暂存 41 张英雄卡要不要按新框重出",
      why="超哥（疑为提交人 Yuanchao Yao）09-28 改了英雄卡立绘框比例（立绘框加高、海妖卡模板同步、派兵弹窗格子改卡片比例）+ 皮肤角标缩放；旧头部基线 44/157/113 可能失效",
      prompt="盘点同事「超哥」的 X3 英雄卡包装/相框优化，并判断对万圣皮肤件的影响。线索（x3-project 本地 git，提交人疑为 Yuanchao Yao）：e7643bf766e/8e9fda2aadf/22e38c8f9cb「英雄卡立绘变形 v2：立绘框保持比例 + 海妖卡模板同步 + 派兵弹窗格子改为卡片比例」、e3f68af06b9「立绘框加高到与立绘同比例」、X3NEW-hero-skin-badge-scale（09-24）、hero-awaken-badge-size（09-21）。先 fetch 拿最新（国庆期间可能还有新提交，也查一下相框 / frame 相关）。输出：①新英雄卡框/相框尺寸与裁切规则 ②memory R:x3_herocard_head_baseline（44/157/113）是否失效、该怎么改 ③万圣阿迪娜/夜玫瑰的英雄卡、头像框是否要按新规格重出 ④本地暂存 41 张英雄卡是否受影响。只读盘点，不改文件。"),
 dict(id="T06", day="10-08", owner="me", kind="cfg", title="🔁 10-10 变更：福箱改投夜玫瑰，窗口 10-16~10-24（福箱窗口在做）",
      done="原 10-13~10-26 全部改为 W3 10-30~11-05；AO/Schedule/TC 无漏；累充第1套改送弹珠道具",
      why="10-08 用户改：阿迪娜挪 W3、W1 改夜玫瑰弹珠",
      prompt="X3 万圣阿迪娜福箱整体挪到 W3：原 10-13~10-26 → 10-30~11-05（用户 10-08 改：W1 改夜玫瑰弹珠，阿迪娜放正日周）。同分支里的累充第1套（AO100614，原送开箱钥匙）改到 W1-W2 10-16~10-29 并改送弹珠道具，或拆出另提，先给我方案。入口：KB\\产出-数值设计\\X3_万圣福箱_阿迪娜池\\_目录说明.md + _换皮清单.md；worktree C:\\x3p-wt-hwbox，分支 feature/halloween-luckybox-adina-20260924（已 push 3 提交）。要求：列出该分支所有带时间的行（ActvOnline/ActvGroupSchedule/TimeCycle/Exchange/累充/每日豪礼/BP 等），逐行改并说明；改 tsv 用 x3-config-export skill 的安全写法；改完本地 ExportTable.py exit0；先 git branch --show-current 确认分支。"),
 # 10-09
 dict(id="T26", day="10-09", owner="me", kind="pack", title="🔁 10-10 变更：弹珠改投阿迪娜，窗口 11-01~11-07（弹珠窗口在做）",
      done="弹珠活动配置（克隆周年 101030 庆典弹弹乐）+ 夜玫瑰作大奖；包装件（banner/入口/HUD/道具图标/纪念卡）由包装 agent 交付并 10-12 前进包",
      why="10-08 用户改：W1 主力从阿迪娜福箱换成夜玫瑰弹珠。周年弹珠周只有 $14.2k（连锁+星光BP），远低于福箱首轮 $79k ⇒ W1 收入会明显变薄，包装和奖池深度是唯一能补的地方",
      prompt="X3 万圣 W1（10-16~22）主力 = 弹珠投放夜玫瑰（传说 104202/Skin02、至尊 104203/Skin03）。①克隆周年弹珠 101030（庆典弹弹乐）+ 弹珠直购连锁 + 星光 BP（108202 星光集结）为万圣 W1 版 ②夜玫瑰挂大奖位，奖池深度/档位对照 KB\\产出-数据分析\\X3_周年庆_整体回归_20261008（弹珠 $5.8k、星光 $8.4k，比福箱首轮弱很多，需要拉深）③包装另有 agent 负责：列清楚需要的包装件清单与尺寸交给它，配置里先挂占位 DK。先给我克隆行清单和数值方案过目再落 tsv。"),
 dict(id="T28", day="10-09", owner="me", kind="pack", title="🆕 W2 挖孔：万圣包装 + 通关通行证（LV50 大奖=夜玫瑰私密皮肤，约 $400），排行榜不上",
      done="①挖孔包装换万圣（背景/坑图/宝物图文等，新资源 10-12 前进包）②新增通关通行证：布局照参考图（三轨×LV 行），顶部展示位放大、播夜玫瑰私密睡衣 SBS、写「LV50 大奖」，付费轨合计约 $400，LV50 大奖=夜玫瑰私密皮肤 ③本期不开排行榜（RankCfg 2085 不挂、界面入口隐藏）④窗口 10-23~29",
      why="用户 10-08：挖孔再上一周，包装换万圣；BP 加通关通行证投夜玫瑰私密皮肤；排行榜这个版本不上",
      prompt="X3 万圣 W2（10-23~29）挖孔复用：①包装从「海底探秘」换成万圣（先读 memory P:x3_digkeys_porting 的骨/皮划分：棋盘与图鉴纯配置驱动，宝物 ID 与 Shape 不变则关卡表零改，要换的是背景/坑图（同名覆盖）+ 宝物图文；列出万圣版要出的美术件清单，交包装 agent 或 x3-media）②新增「通关通行证」：按通关关卡数升级（区别于现有积分通行证 102270），LV50 大奖=夜玫瑰私密皮肤；**付费轨合计约 $400**；**布局照参考图 C:/ADHD_agent/KB/产出-数值设计/X3_8-10月节日需求/参考图/通关通行证布局参考_冒险宝藏.png**（免费/进阶/豪华三轨 × LV 行），**顶部展示位比参考图更大，播夜玫瑰私密睡衣 SBS 视频，文案只写「LV50 大奖」**；SBS 用游戏规格版 C:/ADHD_agent/KB/产出-本地化与美术/X3/万圣私密皮肤展示SBS_20261009/夜玫瑰私密/（另一 agent 10-09 在重出：左半预乘黑、30fps、1216×1080；旧的白底版进游戏会白边，别用）（传说 104202 系，私密形态见 KB 产出-交互原型/X3_英雄系统/周年限定品质方案/私密时刻_决策记录_20260910.md）；先查 X3 BattlePass 积分来源能否直接配成「通关」（memory R:x3_battlepass_type_migration），不能再评估写码 ③本期不开挖孔排行榜（2085），界面榜入口要隐藏或无榜兜底 ④窗口 10-23~29。先给我方案和克隆行清单过目再落表。路径一律用正斜杠。"),
 dict(id="T29", day="10-09", owner="me", kind="cfg", title="🆕 节日总累充：$20 行军表情 / $600 阿迪娜私密皮肤（布局参考恋与深空）",
      done="节日总累充两档：$20（Count=200）→ 行军表情、$600（Count=6000）→ 阿迪娜私密皮肤本体；10-16~11-05 全程；白名单与两套周累充一致；界面照恋与深空「挚心礼集」：大幅角色展示 + 右侧档位阶梯 + 进度值 + 终极大奖 + 前往充值",
      why="用户 10-08：让超R在节日里有一个付费标准额度。周年付费梯度：超R 节日花费 p25 $310 / p50 $773 / p75 $1,794（31 天）；折算 21 天 p50≈$525",
      prompt="先完整读执行文档 C:/ADHD_agent/KB/产出-数值设计/X3_8-10月节日需求/万圣节日总累充_执行文档_20261009.md（唯一入口，按文末开场 prompt 执行）。X3 万圣新增一条「节日总累充」（10-16~11-05 全程，计万圣节日礼包白名单），目的：让超R有一个付费标准——节日里花到 $X 至少拿一个限定皮肤。依据：KB 产出-数据分析/X3_周年庆_整体回归_20261008/gradient.json（compute_gradient.py 产出，周年 31 天 96 服；超R p25 $310 / p50 $773 / p75 $1,794，≥$500 的超R 62%；21 天按 0.68 折算 p50≈$525）。**用户 10-09 已定：只做两档——累计 $20 → 行军表情，$600 → 阿迪娜私密皮肤本体，不做其他档位（周累充已经很多）**。界面参考恋与深空「挚心礼集」：C:/ADHD_agent/KB/产出-数值设计/X3_8-10月节日需求/参考图/节日总累充布局参考_恋与深空挚心礼集.png（大幅角色展示占满主区、右侧档位阶梯、累计进度值、底部「终极大奖」+「前往充值」）；展示区可播阿迪娜私密 SBS（万圣私密皮肤展示SBS_20261009/阿迪娜私密/，游戏规格版）。行军表情若没有现成件，列出来交 x3-media 出。先读 memory R:x3_roi_valuation（累充 Count=Points=USD×10）、R:x3_recharge_isolation、P:x3_cosmetic_price_ladder，确认和两套周累充（W1-W2 / W3）不打架、白名单一致；先给我配置行清单过目再落 tsv。路径用正斜杠。"),
 dict(id="T07", day="10-09", owner="me", kind="pack", title="福箱池1 收尾：定名 / DK / 16 语 / CG 按钮 prefab / 累充白名单",
      done="全部挂真资源（无周年占位），i18n 16 语入表，BtnPlayCG 节点可点",
      why="W1 核心付费模块，DK 和 prefab 必须进包",
      dep="T06",
      prompt="收尾 X3 万圣福箱池1（阿迪娜）：①定名后跑 i18n 16 语（x3-translation-automatic）②阿迪娜皮肤 102203/102204 及代币 1234/1235 等 DK 注册（x3-dk-register + x3-repo-displaykey 收口）③BtnPlayCG prefab 节点（P:x3_supreme_skin_share）④累充白名单补本案礼包 ⑤包装美术现挂周年占位，列清单标出等美术的件。入口 KB\\产出-数值设计\\X3_万圣福箱_阿迪娜池\\_目录说明.md，worktree C:\\x3p-wt-hwbox。☠Reward 行 id 别用 max+1。"),
 dict(id="T08", day="10-09", owner="me", kind="pack", title="联盟总动员（公会远航赛）代码合流 + 配置",
      done="代码合入 dev_festival 无冲突，构建 0 error；W3 实例配置就绪；多实例并存验过",
      why="用户说 UI 已做完、代码可进包；但 10-08 实查：远端无代码分支，本地 x3p-wt-regatta 仅 1 个 prefab+素材、0 提交、无 C#/服务端代码 ⇒ 先确认代码在谁手里；W3=10-30 开",
      prompt="X3 联盟总动员（玩家名「公会远航赛」）进 10-14 万圣包：UI 已全部做完。先完整读开发执行文档 C:/ADHD_agent/KB/产出-数值设计/X3_联盟总动员/15_万圣进包_开发执行文档_20261008.md（启动单，规则以 08 策划案为准；逻辑我们自己写，C1~C12+客户端全做）。⚠️10-08 实查：远端没有联盟总动员代码分支；本地 worktree C:/x3p-wt-regatta（feature/guild-regatta-ugui-20260924）0 提交、51 脏文件、只有 UIActvGuildRegatta.prefab+素材，无 C#/服务端代码，先把它提交推到自己分支防丢。任务：①找到代码所在分支（问用户/张力），和最新 dev_festival 做合流检查（冲突/编译）②核对 00_交接文档 的三条红线（付费不乘积分/防搭便车锁/groupId 收敛一个函数）在代码里是否落实 ③验「同 ActvType 多实例并存」④W3（10-30~11-05）实例配置。入口 C:\\ADHD_agent\\KB\\产出-数值设计\\X3_联盟总动员\\00_交接文档.md，memory P:x3_alliance_mobilization。先只读出报告，改动前先给我清单。"),
 dict(id="T09", day="10-09", owner="me", kind="anniv", title="周年勋章多发扣回推进",
      done="热更表 MR 合入 → 放行邮件 4863101；1620 服漏的 20 人补上；余额不足口径定",
      why="10,321 人多发带过整个假期；10-16 第二轮 W4 开前必须定回收口径",
      prompt="推进 X3 周年勋章回收多发的扣回：现状=扣回名单 10,321 人/1,927,969 枚，热更表 MR 待合 → 再放行邮件 4863101；1620 服漏 20 人。入口 KB\\产出-数据分析\\X3_周年庆_勋章回收多发_20260928\\README_目录说明.md。输出：当前卡在哪一步、下一步具体动作、余额不足扣不了的处理口径选项。☠热更按 md5 清单挑表，被替换的表会静默跳过。"),
 dict(id="T10", day="10-09", owner="zl", kind="pack", title="张力三单进度对齐：套装系统 / 装饰升级 / 团购",
      done="三单确认 10-12 前能合进 dev_festival，或明确砍/延",
      why="套装系统是 W1 核心且不可砍（12 月复用）",
      prompt=None, manual="找张力对齐：主城皮肤套装系统(7d,W1)、装饰物升级(3d)、团购礼包(3d) 的完成度和合入日期。注意 origin/dev_city_suit 分支。"),
 dict(id="T11", day="10-09", owner="me", kind="cfg", title="万圣全量活动时间窗口表（D0=10-16）",
      done="22 个沿用 + 新模块逐个给出开/关日期，作为配置唯一时间真源",
      why="旧排期按 D0=10-13 推，所有沿用活动日期都要重算；酒馆 D0–D9 硬约束",
      prompt="按 D0=10-16 重排 X3 万圣节全部活动时间窗口，产出一张表（活动/期次/开始/结束/所属周/备注）。输入=KB\\产出-数值设计\\X3_8-10月节日需求\\万圣节排期+建单文字版_20260908.md 第二节配套活动甘特（4 周压 3 周的分布）+ 新模块（套装/福箱池1/夜玫瑰/阿迪娜/联盟总动员/预购连锁/团购/异族大富翁配置层）。约束：酒馆跨服 D0–D9；回收只配最后一期；跨月 11-01 后收入记 11 月。写回冲刺计划同目录，文件名 万圣活动时间窗口表_D0-1016.md。"),
 # 10-10
 dict(id="T12", day="10-10", owner="me", kind="pack", title="预购连锁礼包",
      done="A：服务端 CheckCanBuyGift CHAIN 分支加时间门+客户端锁态/倒计时合入；B：ChainPack 配置落地并本地验",
      why="全程 D0 起在线，收鲸口",
      dep="T02③",
      prompt="先完整读执行文档 C:\\ADHD_agent\\KB\\产出-数值设计\\X3_预购连锁礼包\\万圣预购连锁_执行文档_20261008.md（唯一入口，按其中开场 prompt 执行）。做 X3 万圣预购连锁礼包，方案=<<A 照搬 P2 按时间解锁（写码）/ B 多付费档逐档解锁（纯配置）>>。依据 KB\\产出-数值设计\\X3_预购连锁礼包\\P2预购连锁礼包_代码扒取_20260923.md（P2 实为 1 付费 $99.99 + 4 免费档按活动开始小时 0/168/336/504 解锁；X3 ChainPack 无分档时间门，A 方案需改服务端 CheckCanBuyGift CHAIN 分支+客户端锁态；B 方案就是普通 ChainPack；P2 服务端领取不校验解锁时间，别照抄）。窗口 D0=10-16 起全程。"),
 dict(id="T13", day="10-10", owner="me", kind="cfg", title="异族大富翁配置层（挂大富翁一期）",
      done="随机礼包 $99.99 + 体验卡 $19.99 + 里程碑 $99.99×3 档配好并本地验",
      why="10 月新增形式，3d，玩法层 BOSS 线不做",
      prompt="X3 万圣大富翁挂一期「异族大富翁配置层」：随机礼包 $99.99 + 体验卡 $19.99 + 进度里程碑 $99.99×3 档（P2 是击杀 BOSS 150/200/300，X3 换掷骰/圈数里程碑）。参考 memory R:p2_alien_monopoly、R:x3_voyage_engine_capability、R:x3_roi_valuation。先出数值和配置行清单给我过目，再落 tsv。"),
 dict(id="T14", day="10-10", owner="me", kind="cfg", title="W1 沿用活动开配",
      done="W1 所有沿用活动（内外圈/大富翁1期/BP1/兑换1/酒馆/累充1/每日1/签到1/扭蛋/抢购/特殊BP/货架）配完",
      why="W1 须 10-15 前全部完成",
      dep="T02①、T11",
      prompt="按 万圣活动时间窗口表_D0-1016.md 配 X3 万圣 W1 全部沿用活动（克隆周年同款换皮）：内外圈抽奖、大富翁第1期、节日BP第1期、集市兑换第1期、酒馆积分赛（D0–D9）、累充第1套、每日礼包第1期、签到第1期、扭蛋机、抢购礼包、特殊BP、货架层。走 x3-reskin-port / x3-config-export；先 git branch --show-current；☠c33/c44 残留、节日一律 shield=1、MailID 必填、有绑定行的子活动不单独提单。"),
 # 10-11
 dict(id="T15", day="10-11", owner="me", kind="qa", title="W1 配置收口 + 本地服灌配置自测",
      done="本地服开出 W1 全部活动，界面/奖励/购买走通",
      why="周日加班窗口，给 10-12 合流留余量",
      prompt="用 x3-local-server skill 把万圣 W1 配置分支灌进本地服并验证：起服 → 四份 ProtoGen 全喂 → reload 日志 → GM 调时间到 10-16 → 逐个开 W1 活动，确认界面、奖励、购买可走通。输出问题清单。"),
 dict(id="T16", day="10-11", owner="me", kind="art", title="夜玫瑰皮肤资源 + DK 进包准备（段1 福箱大奖，必须进包）",
      done="夜玫瑰定稿件、派生三件、头像框/头衔框落库并 DK 注册",
      why="W2 内容但资源必须随 10-14 包",
      dep="无（传说档 09-16 已定 01）",
      prompt="X3 万圣夜玫瑰（1042）皮肤资源进包准备：传说档=01（09-16 已定，FINAL 在 _FINAL_可落库\夜玫瑰_传说\），至尊=吸血鬼路线；夜玫瑰编号 传说 104202/Skin02、至尊 104203/Skin03。按 memory P:x3_halloween_skins 与 KB\\方法论\\X3_至尊皮肤全套生产SOP.md 列件清单，标出已有/缺失，缺的派 x3-media；落库走 x3-dk-register。同时判断哈妮返场互动（10 件一件未出）是否放弃本期。"),
 # 10-12
 dict(id="T17", day="10-12", owner="me", kind="pack", title="至尊皮 CG：4 处重做 + 存活改动提交",
      done="UIHelper.Mecha / social.proto / UIHelper.Chat / SocialEx 四处重做，CGPlayer 等存活文件提交",
      why="主仓改动曾被 checkout 冲掉，未提交=随时再丢",
      prompt="按 memory P:x3_supreme_skin_share 的「需重做的四处」重做 X3 至尊皮肤 CG（UIHelper.Mecha.cs 加 ScaleMode 参数默认 ScaleAndCrop / social.proto 分享三处+重生成 / UIHelper.Chat.cs 加 ShareHeroSkinToChat / SocialEx.cs 两个 switch），并把存活的 HeroSkinCGPlayer.cs 等提交到独立分支。备份在 scratchpad/cg_backup_1034/。完成后编译 0 error。"),
 dict(id="T18", day="10-12", owner="me", kind="pack", title="所有进包内容合 dev_festival + 导表",
      done="进包清单逐项已合；jolt 导表 SUCCESS（console FLOW=new）",
      why="10-13 要跑总检，10-14 封包",
      prompt="汇总 X3 万圣进包清单（福箱池1 / 联盟总动员 / 套装系统 / 装饰升级 / 团购 / 预购连锁 / 至尊CG / 夜玫瑰资源 / 超哥皮肤美术）逐项核对是否已合 dev_festival（跟 origin 比，不跟本地比），未合的列出卡点；配置走 MR（x3-config-mr），合后跑 jolt_verify.py 并确认 FLOW=new。"),
 dict(id="T19", day="10-12", owner="me", kind="cfg", title="万圣 i18n 统一跑",
      done="万圣全部新文案 16 语进 Text 表并导表",
      why="翻译漏了上线就是裸 key",
      prompt="用 x3-translation-automatic 扫描并翻译 X3 万圣节全部新增文案（福箱/联盟总动员-公会远航赛/预购连锁/异族大富翁/套装/W1 沿用换皮），玩家侧联盟一律叫「公会」。"),
 # 10-13
 dict(id="T20", day="10-13", owner="me", kind="qa", title="封包前总检（四道闸）",
      done="机检/对表/真机/提单四道闸全过，或问题清单已分派",
      why="封包前最后一道",
      prompt="对 X3 万圣节跑 x3-festival-precheck 四道闸（机检/对表/真机/提单），按玩法类型跑 bug_library（大富翁/福箱/BP/累充/礼包）。输出 BLOCKER/WARN 清单与修复负责人。"),
 dict(id="T21", day="10-13", owner="me", kind="qa", title="修总检问题 + W1 真机走查",
      done="BLOCKER 清零",
      why="",
      prompt="修复万圣封包总检的 BLOCKER 项：<<贴清单>>。每项改完给出验证证据（导表结果/本地服截图/日志）。"),
 # 10-14
 dict(id="T22", day="10-14", owner="me", kind="pack", title="🔒 封包",
      done="包含清单确认，dev_festival 封包提交号记录",
      why="", prompt=None, manual="确认封包包含清单；记录封包 commit 号；之后只允许配置热更。"),
 # 10-15
 dict(id="T23", day="10-15", owner="me", kind="cfg", title="W1 终检 + 提部署单",
      done="W1 全部活动部署单提交待审（禁自审）",
      why="D0=10-16",
      prompt="X3 万圣 W1 上线准备：按 万圣活动时间窗口表_D0-1016.md 用 igame-x3-activity-deploy 提交 W1 部署单（灰度/全服），提交前跑 activity-check；有绑定行的子活动不单独提单。输出单号清单。"),
 dict(id="T24", day="10-15", owner="me", kind="cfg", title="W2/W3 配置热更计划",
      done="W2/W3 剩余配置项、负责人、热更日期定好",
      why="纯配置可包后热更，但要排日子",
      prompt="列出 X3 万圣 W2（10-23）/W3（10-30）还没完成的纯配置项（大富翁2/3期、BP2、兑换2、累充2、每日2、签到2、周卡、许愿池、拜访、开箱、弹珠、联盟总动员实例等），给出每项热更日期（W2 须 10-21 前、W3 须 10-28 前导表）。"),
 # 10-16
 dict(id="T25", day="10-16", owner="me", kind="anniv", title="D0 上线盯盘 + 第二轮 W4 开服",
      done="万圣 W1 全服开启；第二轮 W4（15062~15070）开启；勋章回收口径已定",
      why="同一天两件事", prompt=None,
      manual="上午确认万圣 W1 灰度/全服开启；第二轮 W4 单 15062~15070 开服；挖孔榜 2085 门槛一起改。"),
]

DAYS = [("10-08","周四","今天"),("10-09","周五",""),("10-10","周六","补班"),("10-11","周日","可加班"),
        ("10-12","周一",""),("10-13","周二","总检"),("10-14","周三","封包"),("10-15","周四","W1 完成"),("10-16","周五","D0")]

for t in T:
    if t.get("prompt"):
        t["prompt"] = CTX + "【任务 " + t["id"] + "】" + t["title"] + "\n" + t["prompt"] + "\n【完成判据】" + t["done"]

# 万圣活动时间窗口（D0=10-16 周五；W1 10-16~22 / W2 10-23~29 / W3 10-30~11-05）
# 骨架 = 周年庆第一轮 iGame 实际开单（10-08 /ark/activity/list 实查），4 周压 3 周。
# 字段：cat 分类 / name / src 周年克隆源 cfg / s,e 起止(MM-DD) / owner / note
import importlib.util as _iu, os as _os
_sp=_iu.spec_from_file_location("acts_1010", _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "acts_1010.py")); _m=_iu.module_from_spec(_sp); _sp.loader.exec_module(_m)
ACTS, SEGS = _m.ACTS, _m.SEGS
_CO=["主力外显","新模块","贯穿","单周","不随节日","砍掉"]; ACTS=sorted(ACTS,key=lambda r:_CO.index(r["cat"]) if r["cat"] in _CO else 99)

# 第三页签：三周评估（md 真源，渲染成 HTML 嵌进看板）
import os, markdown
_md = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "万圣三周排期与评估_20261008.md")
EVAL_HTML = markdown.markdown(io.open(_md, encoding="utf-8").read(), extensions=["tables"]) if os.path.exists(_md) else "<p>评估文档缺失</p>"
_md2 = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "万圣边角活动_复用配置与美术清单_20261009.md")
EDGE_HTML = markdown.markdown(io.open(_md2, encoding="utf-8").read(), extensions=["tables"]) if os.path.exists(_md2) else "<p>文档缺失</p>"
_md3 = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "万圣美术待出清单_20261010.md")
ART_HTML = markdown.markdown(io.open(_md3, encoding="utf-8").read(), extensions=["tables"]) if os.path.exists(_md3) else "<p>文档缺失</p>"

html = io.open(sys.argv[2], encoding="utf-8").read()
html = html.replace("/*__DATA__*/", "const TASKS=" + json.dumps(T, ensure_ascii=False) + ";const DAYS=" + json.dumps(DAYS, ensure_ascii=False) + ";const ACTS=" + json.dumps(ACTS, ensure_ascii=False) + ";const SEGS=" + json.dumps(SEGS, ensure_ascii=False) + ";").replace("<!--__EVAL__-->", EVAL_HTML).replace("<!--__EDGE__-->", EDGE_HTML).replace("<!--__ART__-->", ART_HTML)
io.open(OUT, "w", encoding="utf-8", newline="\n").write(html)
print("ok", len(T))
