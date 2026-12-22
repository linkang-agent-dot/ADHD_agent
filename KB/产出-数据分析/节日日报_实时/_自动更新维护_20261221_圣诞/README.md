# X3 圣诞线上监控网页 · 12-21 维护说明

对象：`C:\ADHD_agent\KB\产出-数据分析\节日日报_实时\X3圣诞日报_latest.html`（计划任务 ClaudeX3XmasMonitor 每小时 :30 跑 `run_xmas_daily.ps1 -Realtime`）。
本次两件事：①白名单礼包归模块（原 23 包 + !7920 新增 50 包）；②新增一节「UI plate：点击空置率与动线」（UITape）。

## 改了哪些文件

| 文件 | 改动 | 备份 |
|---|---|---|
| `skills\x3-festival-monitor\_reskin_patch_圣诞_20261221.py` | **新增**。先原样跑 1214 补丁（从黑五脚本重新生成），再叠本次改动：XM_OVERRIDE 补包、VERDICT_PAIRS 补「圣诞之约↔黑五之约」、UITAPE_PLATES 板块清单、挂载 `inject_uitape`。**以后再生成跑这个文件。** | — |
| `skills\x3-festival-monitor\x3_xmas_daily.py` | 由上面的补丁重新生成（没有手改）。生成前已核对：1214 补丁的输出与改前文件逐字节一致，没有被手改过的内容丢失。 | `x3_xmas_daily.py.bak_20261221` |
| `skills\x3-festival-monitor\_uitape_plate.py` | **新增**通用模块（和 `_placement_line.py` 一样的挂法，失败只打日志、不拖垮日报）。 | — |
| `skills\x3-festival-monitor\_placement_line.py` | 通用模块（不是生成文件）：LINE 补全部圣诞模块，ORDER 加「工坊线 / 钓鱼线 / 打飞艇线」。 | `_placement_line.py.bak_20261221` |
| `_uitape_plate_cache_圣诞.json` | UITape 缓存（已完整的 UTC 日只查一次；当天每 3 小时最多重查一次；热更前后窗口满 25 小时后定稿）。删掉会全量重查（8 天约 12 分钟）。 | — |
| 本目录 `check_report.py` | 在 1214 版基础上加：投放线不得有「未归线模块」、UI plate 一节四个小节都在、页面无 JS 报错、截图 `uiplate.png`。 | — |

`_xmas_bug_digest.py` 由补丁一并重新生成，内容不变（备份 `_xmas_bug_digest.py.bak_20261221`）。DEMO_PUBLISH 仍为 False。x3 主仓只读，配置全部 `git show origin/dev_festival:...`（核对时 df = c9c843af6e6，!7920 已合）。

## 任务 1：礼包归模块

白名单 = ActvOnline 10072154 圣诞累充 `RechargePointPackWhitelist`，df c9c843af6e6 为 **288 包**，加双倍券专区 19 包共 307 包。复查：`python -X utf8 _festmon_health.py` → `unmapped: []`，`ok: true`；投放线「未归线模块」为空。

逐包反查（ActvOnline → ChainPack / AchievePack / BpFund / VisitPack / ItemObtain，没有按名字猜）：

| 包 | 归属活动（配置证据） | 模块名 | 投放线 |
|---|---|---|---|
| 251301~251304 | 圣夜截击（打飞艇）10072513，ActvType 513；ChainPack 22513「炮手特权」251301\|302\|303，一键全购 251304 | 圣夜截击·炮手特权 | 打飞艇线 |
| 251305~251308 | 圣夜截击；ItemObtain 965331「圣夜截击弹药补给」＝冰晶炮弹补给 I~IV | 圣夜截击·炮弹补给 | 打飞艇线 |
| 251312/314/316/318/320/322 | 圣夜截击每日福箱 10072518（ActvType 63）ChainPack 22515 的 6 个付费档（另 7 档免费） | 圣夜截击·活动福箱连锁 | 打飞艇线 |
| 820051、820052 | 截击通行证 108205（ActvType 82，ActvBpFund 820005 票）贵宾票 / 至尊票 | 截击通行证 | 打飞艇线 |
| 820053 | 同上，ActvBpFundServerReward 8209 全服喝彩礼包 | 截击通行证·圣夜喝彩 | 打飞艇线 |
| 211174 | 圣诞之约 105610（拜访，ActvVisitPack 5611 门头·极光圣夜馆 $99.99） | 圣诞之约 | 外显直售 |
| 2026501~2026505 | 典藏返场 106903（ActvType 69 返场转盘，UIPayGachaRerun）纪念币礼包 5 档；ItemObtain 100651 | 典藏返场·纪念币礼包 | 英雄线·第二抽奖 |
| 920101~920110 | 船长的酒窖（猜酒杯 109301）成就礼包，AchievePack 122 | 船长的酒窖·成就礼包 | 猜酒杯线 |
| 920116、920117 | 猜酒杯通行证高级轨 / 至尊轨 | 船长的酒窖·通行证 | 猜酒杯线 |
| 920151~920154 | 侍酒师执照特权，ChainPack 923 | 船长的酒窖·侍酒师特权 | 猜酒杯线 |
| 920162~920168 | 酒券每日补给（109301 行、ItemObtain 100990） | 船长的酒窖·酒券每日补给 | 猜酒杯线 |
| 920171~920173 | 断档补给车（只在补给车窗口卖） | 船长的酒窖·断档补给车 | 猜酒杯线 |
| 4903132~4903135 | 钓鱼大师节日版 10072106，ChainPack 961「精品鱼竿特卖」 | 钓鱼大师(圣诞)·鱼竿链 | 钓鱼线 |
| 4903136~4903145 | 钓鱼大师节日版 10072106 成就礼包（圣诞复制版） | 钓鱼大师(圣诞)·成就礼包 | 钓鱼线 |
| 4903077~4903081 | 鱼饵（ItemObtain 282215）；**同时挂在常驻版 10072113** | 钓鱼大师·鱼饵(节日/常驻共用) | 钓鱼线 |
| 4903120~4903122 | 存钱罐；**同时挂在常驻版 10072113** | 钓鱼大师·存钱罐(节日/常驻共用) | 钓鱼线 |
| 4903130、4903131 | 钓鱼战令高级 / 至尊；**同时挂在常驻版 10072113** | 钓鱼大师·战令(节日/常驻共用) | 钓鱼线 |

> ⚠️ **共用包收入可能混进常驻版**：鱼饵、存钱罐、钓鱼战令这 10 个包同时是常驻钓鱼 10072113（前期服龄单服版）的付费件。日报按 iap_id + 节日时间窗 + 92 服计收入，分不出玩家是在节日版还是常驻版里买的，所以这三个模块的收入可能包含常驻版的成交。模块名上已标「节日/常驻共用」。圣诞 92 服都是 D35+ 成熟服，常驻版（前期服龄）混入应较少，但没核实。

说明：
- !7920 的 50 包里有 22 包（如 920101~110、4903077~081 等）之前已被往期节日映射兜住，但用的是万圣/黑五的模块名，这次一并显式归到圣诞名下。
- 圣夜截击、截击通行证、酒窖、钓鱼节日版、纪念册等还没开的，模块先挂好，没开前 $0。
- 投放线新增三条：工坊线（礼物工坊/工坊战令）、钓鱼线、打飞艇线。星辉礼堡与典藏返场归「英雄线·第二抽奖」，幸运转盘/每日礼包/双倍券归「货架」，纪念册/纪念令归「集卡册」。投放线对比节日（`_placement_line.PREV`）仍是万圣/周年，没改（不在本次范围）。
- 「圣诞之约 ↔ 黑五之约」补进同比快评对位。钓鱼黑五是整块「钓鱼大师」，圣诞拆细后不做一一对位。

## 任务 2：UI plate（点击空置率与动线）

### 数据源和口径（照搬，不另做）

- 数据源：超哥（Yuanchao Yao）做的客户端 UITape。摘要见 `KB\产出-工具与可视化\项目工作台\pipeline\refs\UITape价值汇报_摘要.md`；代码 `x3-project origin/master client/Assets/Scripts/UITape/UITapeRecorder.cs`、`UITapeConfig.cs`。
- 口径：`KB\产出-数据分析\X3_圣诞W1_UITape试点_20261207\口径统一.md` 与 `KB\产出-数据分析\X3_黑五全期_UITape巡检_20261207\`（03_screens_os / 06_hotspots 的 SQL 写法原样搬进 `_uitape_plate.py`）。
- 表（Datain TRINO_HF）：
  - `v1090.ods_pb_user_event`，`event_name='ui_win'`（每次关窗一行：win、clk、rej、dead、rage、hitch、dwell、res_version…）和 `event_name='ui_tape'`（逐次事件时间线 text，行码 W/X/C/R/D/Q/H…，节点路径 + 0~1000 归一化坐标，左下原点），`test_flag=0`。
  - `v1090.ods_user_login`：近 4 天按账号判单一平台（Android / iOS；跨端、模拟器、未知另列，不进对比，计入合计）。
  - `v1090.ods_pb_user_click` `control_id='UIActvMain.ActivityTab'`（from_page_id＝活动 cfg）：只用来核「活动 → 窗口类」映射。
  - 动线分 R 级：`v1090.dl_user_rlevel_all_info` 快照 + `ods_user_order` 累充兜底（和日报 RCLASS 同一套）。
- 指标：死点率＝dead÷(clk+rej+dead)；拒点 rej 单列、不算死点；连点率＝rage>0 的上报行占比；卡顿率＝hitch>0 的上报行占比（单帧 ≥300ms）；空点访问率＝dead>0 的上报行占比（价值汇报里的全游戏基线 3.96% 用的是这个叫法，网页同时列我们按同期算出的全游戏值）。
- 时间：UTC 日切（北京 D 08:00~D+1 08:00），和日报其他部分一致。
- 范围：UITape 没有业务服字段 → **全服采样玩家**，不是日报的 92 服（口径文档明确禁止拿 sid 推服）。
- 指标是**窗口级**：一个窗口类就是一个 UI plate；复用模板（兑换/通行证/累充/拼图/每日礼包/积分榜/酒馆/挚礼/倒数日历/钓鱼）含非圣诞活动的使用，网页上标了「复用模板」。背景、遮罩、滚动区本来就可能没有按钮，热点要结合界面设计看，不能直接当 BUG（口径文档原话）。

### 板块清单（UITAPE_PLATES，在补丁里）

活动 → 窗口类是 12-20、12-21 线上实测的：同一玩家、同一会话内，点活动页签（UIActvMain.ActivityTab，cfg）后 2 秒内开出的窗口。例如福箱 10072142→UIActvCrafting，航海之路 10072152/10072401→UIActvVoyage，鉴藏册 10072301→UICardBookFestival，挖孔 10072162→UIDigKeys，礼物工坊 10072201→UIEvoLab，冲刺礼包 10072204→UIEvoLabSprintTab，工坊排行 10072206→UIWorldTrendRank，双倍券 103740/103741→UIActvGiftCouponTasks/Shop。
还没开的按客户端类名预挂、开了自动出数：圣夜纪念册 UIActvCollectCardEntry、圣夜截击 UIXmasCannon、圣夜猎雪 UIActvMonsterMonopoly、典藏返场 UIPayGachaRerun、船长的酒窖 UIWineCup、限时抢购 UIActvFlashSale。活动中心 UIActvMainPanel 作对照。

### 网页上这一节的四块

1. **各界面死点 / 拒点 / 连点 / 卡顿**：每个板块一行，Android / iOS 分列，全期累计；采样玩家数、拒点次数、空点访问率、黑五同界面死点（黑五巡检 screen_metrics.csv W1~W3 相加）、死点率日走势小图（虚线＝全游戏）。顶上一行是全游戏基线（所有窗口）。标红＝死点率 ≥ 全游戏同端 2 倍且 ≥3%。
2. **死点热点**：最近一个完整 UTC 日，按死点事件数排序的前 12 个界面；每个界面列吞点击的节点路径（死点前 5、非滚动拒点前 3、连点前 3）、事件数、玩家数、中位坐标、10×10 落点小图。
3. **点击动线**：一次进入＝窗口出现到关闭；每步「至少点到第 k 下的占比 / 比上一步流失多少 / 距上一步平均秒数」、平均停留，按 全部 / 超R / 大R / 中R / 小R / 非R 分行；Top 8 前 3 步路径；每个 R 档最常见的点击路径。子窗口记「开:窗口名」（如 开:UIChainPack）。全期已完整日累计。
4. **发布前后**：DLC 按 `res_version` 切（版本号从小到大，Android / iOS 各一串，只列点按 ≥1000 的版本，相邻版本升 ≥2pp 且 ×1.5 标红）；服务器热更自动读 `KB\_自动流水\服务器热更\*\release-trace.json`（env=gold），比前后各 24 小时（热更后满 2 小时开始出，满 25 小时定稿）。目前收录 12-21 14:59 那次（X3NEW-4244）。

### 截至 12-20 的读数（全期 12-14~12-20 已完整日，A / iOS）

- 全游戏基线：死点率 2.17% / 1.70%，空点访问率 2.60%（汇报基线 3.96% 是更早一段的值）。
- 航海之路（大富翁）死点 8.27% / 8.68%，黑五同界面 10.99% / 10.17%，降了但仍是全游戏 4 倍。最大的吞点节点是 `Root/Sp_Mask`（12-20 一天 799 人 4,614 次，中位坐标约 574,294，屏幕中下部），其次 `Root/BG`。
- 圣诞挚礼（UIActvCumRecharge，复用累充 E 方案界面）死点 20.05% / 22.49% 最高，但点按总量小；主要落在 `CumRechargeGallery/PreviewWindows/Mask`（皮肤预览窗遮罩）和 `Root/BG`。
- 圣诞福箱 4.73% / 3.90%（黑五 7.10% / 6.25%）；首日 12-14 8.4%，12-15 起降到 3~4%。
- 卡顿：鉴藏册 Android 22.9%（iOS 5.2%）、倒数日历 Android 30.6% / iOS 12.6%、大富翁 Android 21.0%，与黑五同界面量级相当，Android 偏重的问题延续。
- 钓鱼（UIActivityFishGame，目前是常驻版）死点近 0、连点 6.3% / 3.5%，和黑五一样属于正常连点操作。

### 缺口 / 注意

- UITape 指标没有活动 ID，复用模板只能到窗口级；需要活动级时按口径文档的 ±5 秒页签匹配做子样本（`07_active_cfg_match.sql`），本节没有每日跑（太重），需要时再单独跑。
- ui_tape 每天约 1 亿行事件，查询全在数仓里聚合；全量重查 8 天约 12 分钟，日常每小时只在当天数据满 3 小时时重查当天（约 30~90 秒）。
- 超哥的原始资料（钉钉）到了以后，如有口径出入以原始资料为准，改 `_uitape_plate.py` 即可（不用重生成日报脚本）。

## 验收

见本目录 `validation.json`、`report.png`、`uiplate.png`（`python -X utf8 check_report.py <latest.html>`）。

### 12-21 验收记录

- 16:59 第一次手动跑：Datain 网关 502（挂在原有的 query_by_r，两次重试都失败，网页未被替换）；17:04 数仓恢复后重跑成功。
- 17:10 收尾改版（DLC 表收进折叠块、采样玩家改看最新一天）后再跑：`pwsh run_xmas_daily.ps1 -Realtime` exit=0，耗时约 4 分钟（UITape 走缓存，只重查当天）。
- `check_report.py`：8 天数据，page_errors=[]，「其他节日礼包」无收入，无「未归线模块」，UI plate 四个小节都在（validation.json / report.png / uiplate.png）。
- `_festmon_health.py`：ok=true，unmapped=[]。
- 热更前后：12-21 14:59 那次目前只有后 2.1 小时，只有活动中心够 300 点按；之后每 3 小时补一次，满 25 小时定稿。
