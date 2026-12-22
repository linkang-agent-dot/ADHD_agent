---
name: project-x3-flashsale-reskin
description: X3 马戏节第17活动·限时抢购 X2→X3 搬运案——唯一入口=换皮档案2026-07-22_限时抢购
metadata: 
  node_type: memory
  type: project
  originSessionId: 9f82ecf0-9f3b-4222-9ef6-3851bb882c23
  modified: 2026-08-05T11:46:03.286Z
---

# X3 限时抢购（马戏节第 17 活动）X2→X3 搬运（2026-07-22 开案）

- **🔴 2026-07-30 配置仓也清了（用户令：删配置 + QA/DEV 同步）**——三分支各一批纯删除提交，**导表全绿**（dev #2330 / qa #2332 / dev_festival #2333 全 SUCCESS）：
  - 分支与提交：`dev` ed5e8921（父 a0fad296）/ `qa` a1236f9b / `dev_festival` f5eeaa13。**master 本来就没有限时抢购配置**（c43303f7 从未进 master，def/tsv 零命中）→ 用户原以为要在 master 提 MR，实际无 diff 可提，MR 不存在。
  - 删的内容（共 105 行，零新增）：AO 101029 / Item 1214,1215 / Pack 211101-211108 / Reward 30 行 12 组(8202101-04 + 211101-08，seq 15930189-15930218) / RuleTips 40003 / i18n 31 key（16 个带数字 ID 的 + 15 个纯前缀的 `TXT_ActvFlashSale_*`·`Text_ErrCodeActivityFlashSale*`，**后者第一轮漏了，靠 `grep -i flashsale` 兜回**）/ 三张专属表 tsv 整文件。
  - **保留**：三个 `*_def.py` schema + `actvonline_def.py` 的 `ACTV_TYPE_FLASH_SALE=84`（占号防复用）+ PostProcessData SKIP_TIMECYCLE。**重做恢复表头 = `git checkout c43303f7 -- tsv/ActvFlashSale__*.tsv`**。
  - ⚠️**"留空表"这条路不通**：导表硬禁只有表头没数据行的 tsv（`PythonWriter.py` X3NEW-20），所以三表只能整文件删或留≥1行占位——见 [[reference_x3_tsv_export_migration]]。
  - x3-project 侧那 18 个生成物（proto/bytes/cs）**导表不会删除既有生成文件，仍在 dev/qa**，与 07-29「拍板不动」一致；已 `git grep` 复核无手写代码引用，删表不引起编译问题。
  - 坑：`csv.writer` 回写 Text__Text.tsv 会把土耳其语 cell 里的**裸引号重新转义**污染无关行 → 改用「csv.reader 定位物理行区间 + 原始字节删行」，diff 才是纯删除。dev_festival 上 Reward 冲突（driver 不敢自动合）＋多一条重复 key `TXT_ActvFlashSale_ComingSoon`，都按「取该分支内容再重跑删除」解，未批量选边。

- **🔴 2026-07-28 用户拍板推倒重做：x3-project 侧代码+prefab 已全量清除，配置仓原样保留。**
  - 清除提交 `973997a92ce`（已推 dev_festival），120 文件 / 19.7 万行**纯删除零新增**；等价 revert 四个提交 c329167a+abcc2e4f+b39aa389+e3122596。
  - **配置仓 gdconfig 一行没动**（新表3张/Item1214,1215/AO101029/Pack211101-08/Reward/i18n 全在）。
  - **✅ 07-29 复核定格**：玩法代码 / prefab / 共享注册（ActivityConst·activity.proto·msgid.def·两份生成 activity.cs·ActivityMeta.cs）**全部零残留**；但导表生成物 18 个文件已被 Jenkins 导表 robot 提交 `edad74aa187` 带回 dev_festival（`Res/Config/Proto/ActvFlashSale{,Pack,Reward}.proto` + `ProtoGen/*.bytes` + `CfgProtos/ActvFlashSale*.cs`，各带 .meta）。**用户拍板不动**——纯数据类无人引用，不影响编译/运行，重做沿用表结构还省事。**看到这 18 个文件不要以为没清干净，也不要再去清。**
  - 旧实现存档：代码 `feature/flash-sale` / 配置 `feature/flashsale-tables`，worktree `C:\x3-wt-flashsale` + `C:\x3\gdconfig-wt-flashsale` 均保留。
  - 只清了 dev_festival；三个代码 commit + 配置 c43303f7 **仍在 origin/dev 上**，等发版 dev_festival→dev 时这个删除才带过去。
  - ⚠️ 主仓 `C:\x3-project` 工作区当时有别人在途的未提交改动（含 ActivityMeta.cs 的 6 处限时抢购挂钩、Display_Activity/Path_Activity 的 DK 注册），**全程未碰**；那部分要自己剥。
  - 踩坑：`328ef08170f`（合并 dev 后 proto 重生成）把 msgid.def/两份生成 activity.cs 重排过，导致 `git apply -R` 打不上补丁 → 对生成代码只能按结构（大括号配平）摘块，不能靠补丁回退。手法见 [[workflow_x3_config_merge_truth]]。

- **定性**：用户 2026-07-22 拍板走 **A 方向 = X2→X3 新搬运**（X3 无原生限时抢购，程序要在 X3 实现协议+配置结构，跟扭蛋机 [[project_x2_circus_strong_consume_reskin]] 同套路）。7.29 版本，负责人林康。
- **唯一入口**（进度/决策/坑全在这）：`C:\ADHD_agent\KB\换皮档案\X3\2026-07-22_限时抢购(X2搬运).md`
- **一句话画像**：骨重皮薄。皮=7 张专属图（背景/banner/盒子/宝箱图标，"节日靠 banner 凸显换 banner 即可"）；骨=完整玩法（预告/抢购三场 utc2/10/18 + 全服限量+单人限次 + 分享→助力→抽奖破冰 + 8 礼包/期）。
- **📌 X2 侧 prefab↔代码 映射（2026-07-30 GUID 反查，全清单+节点路径在换皮档案「X2 侧 prefab ↔ 代码 绑定映射」段）**：四件套一对一＝`FlashSale.prefab`←`x2/Runtime/UI/Activity/UIActivityFlashSale.cs`(+Auto_) / `FlashSaleItem`←`UIActivityMayFestivalLimitTimeBuyPkgItem.cs` / `FlashSalePop`←`UIActivityMayFestivalLimitTimeBuyModulePop.cs` / `FlashSaleRewardGet`←`UIFlashSaleRewardBox.cs`(继承UIValentineBox)。**三条硬结论**：①四 prefab 互不嵌套、各自 assetPath 独立加载 ②prefab 上**零专属脚本**，绑定全靠代码 `GetChild("节点路径")`，节点改名即断 ③真逻辑在 module `UIActivityMayFestivalLimitTimeBuyModule.cs`(530行,P2五月节「限时购」命名,活动ID 21201441)，**别按 FlashSale 搜逻辑代码**；module 自己不出 prefab、直接挂主面板。⚠️`...RewardShow.cs` 指的 `Activity/Module/Ui21201400RewardGet` **x2client 全仓查无**（但第395行真被调用）→ 重做走 FlashSaleRewardGet 那条。工具＝`skills\unity-prefab-tools\prefab_code_binding_map.py`（本次新建，GUID 双向反查+节点路径清单，换皮开工先跑）。
- **prefab 已自取**：X2 客户端仓在本机 `D:\UGit\x2client`，四件套（FlashSale/Item/Pop/RewardGet）打包成验收 bundle → `D:\newX2\Copy\FlashSale\`（**不用用户手动导出**）。依赖打包器 = `skills\unity-prefab-tools\prefab_dependency_bundler.py`（可复用）。无 assetPath 动态加载盲区。
- **🔑 X3 侧只加载 `FlashSale.prefab` 一个（2026-07-30 grep 存档分支实证）**：`FlashSaleItem`/`Pop`/`RewardGet` 在 X3 代码里**零引用**——货架用主面板内静态节点 `Content/Grid/Item1..9`（`FlashSaleShelfItem` 包装，不 Instantiate 子 prefab）、详情用面板内子节点 `Pop`。⇒ **手动拼装只需动 FlashSale.prefab 一个**，另外三个是备用参考件（上一版落 4 个是整包迁移副产物，非必需）。Auto_ 节点契约清单（含 `BtnShare` 名字必须叫这个、Top 组五个路径）已列进换皮档案「Auto_ 节点契约」段。
- **👐 用户选手动走一遍（2026-07-30）**：路线 C（导出清单 + C-1 重导 diff + C-2 手动落地五步）已进换皮档案。
- **✅ C-1 已完成（2026-07-31）·翻车根因改判**：4 包走**断链路线**（Unpack，X3 侧要重写不保 x2 guid；`[Prefabs 0]` 是正确结果）导出至 `D:\newX2\{FlashSale,FlashSaleItem,FlashSalePop,FlashSaleRewardGet}\`，全线 `UNRESOLVED 0`。合并 160 guid，**X3 已有 108（零拷贝）/ 必须拷 52**；X3 侧无 FlashSale 残留。逐件 diff 上次 AI 落地（36 件）⇒ **AI 漏 19 个＝9 Textures + 7 Materials + 1 Shader + 2 anim，全在特效三层链上**，另多搬 3 个公共件 prefab。**⚠️ 改判：A 类外显翻车不是"AI 全自动"的锅，是用错工具**（路B 正则扫不见 .mat/.shader 内部引用）——同一个 AI 拿路A 包搬也不漏。文案 34 条唯一 key（繁中+英齐），`LC_EVENT_strong_consume_info_desc_2` X2 侧本就空。产物归档 `KB\换皮档案\X3\2026-07-22_限时抢购_导出包分析\`（52 件清单/19 件漏项/34 条文案/4 份 manifest）。⚠️ FlashSaleItem 导了两遍有 44 个 `_1` 孪生，落地只取不带 `_1` 的；`D:\newX2\Copy\FlashSale\` 是旧路B包+误导出的混合体别用。
- **🔧 重做操作单已成稿（2026-07-30，客户端 prefab 侧）**＝换皮档案「🔧 重做操作单」段，动手前照它走。三条硬结论：①**上一版落地成果可整包 git 取回**＝`git checkout 973997a92ce~1 -- <7 prefab + Res/UI/Sprite/UIActvFlashSale + 5 anim>`（37 资产/74 文件；权威清单＝`git show --name-status 973997a92ce | awk '$1=="D"'` 的 Res/UI 段；`Public/ProgressBarTemp.prefab` 是 X3 原生件别取），比从 bundle 重落省半天以上，因为**上次翻车点是 A 卡片外显+B 直购 IAP，不是 prefab 迁移**②**本案不适用录屏那套 Unpack Completely**（prefab 零专属脚本、绑定全靠代码节点路径，节点一改就断；打包器已保留嵌套 prefab 结构）③DK 7 条从未进远端（`973997a92ce` 没动 DK 表、dev_festival 的 DisplayKey 零 flashsale 命中）＝必重注册，且 DK 表多人共用**按 hunk 提**。
- **数值基准**：老案子 GSheet `1ceogA-kuwkT9E6r-6S4Bp1OCy77g5vq7aLgO076ICDY`（钻石版 ROI3.13 / 唱片版 5.80，8 档礼包 + 分享奖 + 抽奖池 6 项）。
- **⚠️ 已知雷**（X2-43094 历史，见 [[feedback_x2_flashsale_placeholder_data]]）：①抽奖奖池是 flash_sale_raffle 里的间接引用，必 fork ②累计道具（抽奖券）要连发它的 IAP 包一起换，否则抽不了奖 ③push≠生效，要构建+部署+重开活动才重读奖池。
- **✅ 决策点全部拍板（2026-07-24）**——**P2 ActvType=84+proto tag=67**（纠错：扭蛋机实为 83；proto 聚合 message 是 `ActivityItem`；84/67 dev+dev_festival 双分支都空）；**P3 机制道具 Item 1214=高级抽奖券/1215=皮肤随机宝箱**（纠错：马戏节实占 1207-1213）；**P11 分支=dev_festival**；**P1=单服/schema 组限量**（不动 CenterServer）；**P4=唱片 CD 并入钻石**；**P5=马戏节主题皮肤当抽奖顶奖**（款待选型，先占位）；**P6=单服内任意玩家助力**（保留拉新/不限工会/不跨服→自建破冰状态机单服简化版，免跨服 RPC，另需新做分享触点，不复用 Union Help）；**P7 数值=钻石线 ROI2+直购线 ROI7**。取证+落地 schema 全在代码方案 §七/§八。
- **✅ 数值定稿（2026-07-24 下午，走换皮相对守恒法 + task-checker 过 10/10）**：直购线 4 档=**照抄对标 X2 档(购1←#2/购2←#3/购3←#5/购4←#7)投放结构，数量×k(=7÷ROI_x2)**，ROI=7 由构造守住、**无需道具绝对钻值**；钻石线 ROI2；抽奖池保 X2 权重换道具+加速下调(7,200→800钻)；P8 限购按「场」(核 X2 giftLimitNum，纠真源"三场一期"错)。⚠️**教训**：v1 我手搓凑盘子(自己挑道具+造"待拍 V/W"伪阻塞)被用户纠正——换皮数值必须走守恒缩放,见 [[feedback_x3_progression_price_from_x2_handbook]]。X2 养成线手册单价仅旁证。
- **✅ 代码+配置全部落 dev_festival（2026-07-24 晚,周末用户验收）**：代码三 commit(1a骨架 c329167a/2客户端 abcc2e4f/1b服务端全逻辑 b39aa389,远端HEAD=b39aa389c36)+配置 c43303f7,**jolt 导表 SUCCESS(build #2126)**,GameServer.Hotfix 主Claude亲验 0 error。号段:CID8202/AO101029/Pack211101-08/货架820201-08(Group82021)/奖池820301-05(Group82022)。落地硬知识=[[reference_x3_new_actvtype_playbook]]。worktree:代码 `C:\x3-wt-flashsale`+配置 `C:\x3\gdconfig-wt-flashsale`(两主仓全程未碰)。
- **⚠️ 周末验收关卡与遗留**：①客户端 Unity Editor 编译**未验**(第一关)②prefab 拼装待手操(搬运包 D:\newX2\Copy\FlashSale,Auto_已按真节点预绑;分享按钮节点名待定/Countdown文本语义待核/Top组照扭蛋机移植)③直购线 IAP 占位(Price=0返错)④奖池2道具占位(7001/70003,待映射+P5皮肤选型)⑤i18n 14语+Pack名TXT待跑⑥ActvRule 独立RuleTips待建⑦TC=0 验收时 iGame 手开(AO=101029)。验收指引全文=换皮档案 §五·五。
- **关联**：马戏节整节日 `KB\产出-数值设计\X3_马戏节\_马戏节_换皮清单与复用说明.md`（骨架=深海节16活动）。三案在货币架构/hub 挂载交圈别混。
- **接管化范式**：本案走 [[workflow_handover_assetization]] 三件套，收口挂进换皮档案。

---

## ✅ 2026-08-04 重做完成（本文以下内容为最新态，上方"已全撤"段是历史）

**唯一入口** = `C:\ADHD_agent\KB\换皮档案\X3\2026-07-22_限时抢购(X2搬运).md` 的「🚀 接管摘要」段
（冷启动直接从那读，含能跑什么/已砍范围/7 条根因/欠债清单）。

**通用方法论已归口**（跨案子会复现，别只在本案里找）：
- `KB\方法论\活动程序开发\X3活动礼包接标准IAP_必踩清单.md` — 活动礼包接真金内购的 7 条必踩
  （PackType 选型 / Pack.Price 价格点 / BuyCount 限购与每场重置 / CanSendMsgToClient 闸门 /
   "写了没接线"审计 / 配置源被删产物残留 / `#if UNITY_EDITOR` 自测入口）
- `KB\方法论\活动程序开发\X3_X2按钮换成X3标准件_操作说明书.md` — 按钮换件全流程
- `KB\方法论\活动程序开发\X3客户端GUI知识.md` — 新增 4 段（`TXT_` 前缀缺 key 静默空串 /
  ItemMid+ItemUnitView / X3 标准按钮件库 / DebugUtils 自测闭环）
- `KB\方法论\活动程序开发\tools\prefab_tree.py` — 解析 prefab 真实层级（写 Auto_ 绑定前先跑，别猜路径）
- `KB\方法论\活动程序开发\tools\restore_flashsale_cfg.py` — **被删配置行的手术式恢复范式**
  （schema 闸门 + 按字段名映射 + id 撞号闸门 + 按 id 有序插入 + 原子写）

**代码状态**：gdconfig `feature/flashsale-i18n` = `e9ac938e` + `dae956c0`；
x3-project `feature/flash-sale-redo` = `0accfcb8dee`。**都已 commit、均未 push**。
⚠️ gdconfig 该分支落后 origin/dev_festival **187** 个提交，我碰的 6 张表各被别人改过 11-69 次
⇒ 合并是真 3-way，**必须走 `scripts/x3_skill_merge.md`**；好消息是相对 dev_festival 是 +114/-0 纯新增。
已确认 `merge.tsv3way.driver` 非空（空会静默丢行）。

**已实证不用再验**：钻石档扣费发奖 / IAP 下单(errCode=0→BuyGiftAck) / 单服库存 300→299 /
每场限购(再买 1010005) / 换场移除重建 gift 后可再买 / 抽奖连抽 3 次(券 45→44→45→44 含返券)。

## 2026-08-05 晚·数值轮（明细全在换皮档案「🚀 接管摘要 2026-08-05」段，已就地改写）
- **🔴 纠正**：08-05 那张「档2/3/4 只剩金币 ROI 0.08 / 211105 空包 / 严重漏配」诊断表**是错的**（漏读每包的加速行）。真相＝钻石线四档**精确 ROI 2.00**、211105 不空。根因与复发防线已写进 [[reference_x3_reward_table_rules]] 顶部警告。**别再照那张旧表动配置。**
- **✅ 缺的单价查齐 + 两个道具名纠正**：X3 没有「英雄经验/海妖经验」这两个道具——真身＝`1008 冒险阅历`(0.03钻·desc"提升英雄等级") / `1142 驯养经验`(0.03钻·**道具表里没有**，从 ShopType1011「1000个=30钻」反推)；船只材料＝`55100 高级木板 300` / `55101 神秘金属 600`（与船只手册 189,000 精确交叉验证）。
- **✅ 钻石线定稿可直接落**（ROI 3.0，一包一种道具**连金币都不搭**）：加速11004×2 / 冒险阅历×250,000 / 驯养经验×500,000 / 高级木板×100。
- **⚠️ 口径硬知识**：包里的**钻石 ROI 贡献恒等于 1.0**（1USD=500钻）、VIP点数(2钻/点)同理 ⇒ 往付费包塞钻石/VIP 只会把整包 ROI 往 1 拉，撑不起 ROI 8.0；靠钻石填到 8.0 = 用 1/8 价卖钻石，打穿钻石充值商店。
- **✅ 08-05 晚全部落配置 + 四层验证通过**（八档明细/限量推导/验证矩阵全在换皮档案「八档最终态」段）：
  - 付费四档＝$4.99 寻宝券1207×2 / $19.99 航海罗盘1057×45 / $49.99 万能传奇信物52003×25 / $99.99 寻宝券1207×25，**各加钻石(面值返满)+VIP点数(钻值=售价×2，照寻宝豪礼81302-06官方范式)**；钻石四档＝加速×2 / 冒险阅历×25万 / 驯养经验×50万 / 高级木板×100（严格单一道具无金币）。
  - **★定量方法论纠正（用户当场批"死抠弱智ROI"）**：数量要**横比现役卖同道具的礼包（个每美元）**，ROI 是事后算出来的结果。工具＝`~\.claude\skills\x3-numerical-design\scripts\item_price_from_packs.py`，已归口 [[reference_x3_roi_valuation]] §四·五·五。
  - **场次终态＝每日 3 场 × 每场 2h**（UTC 02:00/10:00/18:00，时段不变、每场 1h→2h）。决策两步：用户先要"一次抢购2h"→我改成每日1场并报出连带影响（限购按场算⇒每人每档每天3次掉到1次、收入上限砍1/3）→用户判"那少了，维持时段弄3场每次2H"。**净效果=纯放宽**（单日曝光3h→6h，每天上限仍3次）。服务端实算两场均 2.0h、第2场指向当天10:00 ✓。**连带抓出真bug**＝改场次后文案不会跟着变（导表也不校验），已改 cn/en/zh 并归口 must-check「二、i18n」。
  - **全服限量按 87 服实测重定**（原 2000/1000/800/500... 永远触发不了）：单服 DAU 中位104、日付费人数中位7.55、日节日买家中位2.75 ⇒ 低价档卡紧(≈P90)、**高价档放宽当保险丝**（卡顶档=重演X3"买光就没了"天花板）。
  - 验证四层＝本地导表 EXIT=0 / tsv 反查重算 ROI 8档一致 / `decode_protogen_reward.py` 解客户端 bytes 逐道具全对 / DebugUtils 桥 Play 实读价格+文案。
- **✅ T4 服务端层也验完（走 `!gm ReloadGameServer` 热更，不重启）**：`9 tables reloaded` 无异常；窗口实算 `02:00→04:00`=**2.0h**、10:00 那场消失（下一窗口跳次日 02:00 差 16h）、`globalRemain` 下发值全等于新限量。姿势与三个坑（manifest 必须同步 + 两侧 i18n 键分隔符不同 + PowerShell 的日志 mtime 是缓存的）全在换皮档案 T4 段。
  - ✅ 纠正本案早先判断：`GMSetServerTimeOffset` **持久化、扛得住重启**（[[reference_x3_local_server_truth]] 明确写了），"怕重启丢时间偏移"是我判错。
  - ✅ 砍抽奖后奖池表只剩表头 → 导出 **0 字节 bytes**，本地导表 EXIT=0 且服务端 reload 无异常 ⇒ 与"导表硬禁纯表头 tsv(X3NEW-20)"的旧结论矛盾，别再为"留空表"绕路。
- **🐛 挖出真 bug（待定是否提单）**：`ActivityMeta.FlashSale.cs:95` `windowKey = dayIndex * windowCount + i`，**windowCount＝配置里的每日场次数** ⇒ 改场次数会让编号体系整体平移，**线上历史场次库存/限购记录全部错位**（有人白拿额度有人买不到）。本次上线不受影响（场次定死后 key 唯一）；修法＝改用**场次绝对开始时间戳**当 key。
- **⏳ 仅剩**：①UTC 02:00 开场时段是我拍的待确认 ②prefab 倒计时居中 + 删 3 个探针 ③提交（走官方 merge skill）。
- 提交前铁律：`git -C C:\x3-project\client checkout -- Assets/Res/Config/ProtoGen/` **整目录还原**（手动 cp 的 .bytes 已从 5 个长到 10 个，别逐个数；服务端那份是软链指向它，还原一次两边都好）。


## ✅ 版本比对审计（2026-08-27，用户疑"当前版≠功能分支最终版"，agent 全量归因后判：核心零丢失）
- **真最终版锚点=本地 `feature/flash-sale-redo` @ `a2101dea304`**（08-10 合入 dev_festival via acb731b17a6）。⚠️**远端 origin/feature/flash-sale-redo 停在 08-04 未推最终 merge；`C:\x3-wt-flashsale` 是 7 月旧版 feature/flash-sale——拿这俩对比会看到假差异**（用户疑心的可能来源）。
- 73 文件在当前主线一个不少；差异仅四类全可归因：①🟡 zhangli 08-17 无关 commit `828e3429da7` 清了 FlashSale/FlashSalePop 两 prefab 的烘焙占位文本（languageKey 全在，key 缺失时原显英文兜底现显空白；恢复=从 a2101dea304 捞原版 prefab，或实机验 lc_ui_get_now_cap 等 key 可解析则不用动）②🟢 砍抽奖编译修复×2（37582a28d24/47e40ab00e0 带恢复注释）+ 空表导表壳化 ③🟢 proto flashSaleData tag 72→73（08-24 合并让号，**旧 tag 客户端包与新服务端不兼容，须同版本部署**）④🟢 21 张贴图 meta 压缩格式 override + 周年纯新增 18 行配置。
- 「手动 cp 5 个 .bytes 须还原」铁律未误伤（bytes 全由导表重新生成）。

- ⚠️**08-27 追加：上述"零丢失"只覆盖 repo 层（feature最终commit vs 主线）。用户实机反馈"UI 全部重做过、现在显示的还是旧 UI"——重做版可能根本不在被比对的 commit 里（未提交工作区/未合并分支/悬空提交/两代prefab加载错）。排查 agent 在途，四假设=未提交改动/双代prefab运行时加载旧/本地checkout落后/贴图层差异。结论出来前别引用"零丢失"下判断。

## 🔴 破案定稿（08-27 二轮排查，覆盖上两段结论）
**用户 08-05 的 UI 重做终版从未进过任何 commit**：08-04 重写第一版提交（=主线现役"旧UI"）→ 08-05 全天精修全在工作区（购买钮换标准件 UIBtnPurchase×454 处引用/删死节点/prefab 26.9万行→6.7万行 + 6 个代码文件，含**服务端"钻石档也建 gift"修复**）→ 08-05 20:32 为切 dev 测 bingo 执行 stash → **再没 pop**→ 08-10 合入主线的只有 08-04 版。
- **唯一副本 = 主仓 stash@{20}，已固化为分支 `rescue/flashsale-0805-ui`（0ca612dec5d，08-27 保命备份）**。
- 🔴主线服务端 `ActivityMeta.FlashSale.cs:274` 现为回退态：`PriceType:1` 才建 gift=**钻石档不建 gift**；stash 版已修两档都建。周年 W1 无抢购不受影响，抢购再上前必须先合恢复。
- 恢复路径（未执行）：干净 dev_festival 工作区 `git stash apply`（禁 pop）→ 冲突处置=prefab 取 stash 侧、两处空表壳编译修复两边都要、CfgProtos/bytes/i18n 生成物一律取现行（proto tag 已 72→73）→ commit 新分支走官方 merge。
- 教训（通用）：**"repo 层零丢失"审计必须问一句"用户的终版在不在任何 commit 里"**——stash/未提交工作区是比 merge 覆盖更常见的丢失位；切分支前 stash 的东西要当天 pop 回，跨日必建 rescue 分支。

- ✅**08-27 恢复完成**：重做终版已 3-way 恢复推上 dev_festival（`5c25b35b128`，分支 feature/flashsale-restore-0805ui，源=rescue/flashsale-0805-ui）：prefab/材质取重做版、8 代码文件合入（保留砍抽奖编译修复+两档建gift修复共存已逐段核对）、生成物取现行。待实机验证（Editor 开抢购界面验 UIBtnPurchase）。
- 🔴**新识别风险（上线前必修，linkang-64 会话点破+本会话实锤）**：`ActivityMeta.FlashSale.cs:287` giftId=`IdGenerater.GenerateId()` 随机号 + `:298` 换场重建 gift ⇒ 踩 [[reference-x3-iap-delivery-giftid-race]] 铁律——玩家贴场次边界下真钱单→gift 已被重建→发货落死 giftId→静默丢单（有邮件没权益）。**修法已收敛（linkang-64 会话 08-27 拆解，"张力"不存在）**：仓里有现成原语 `GiftMeta.ResetGiftPurchaseNum`（GiftMeta.Activity.cs:100，先例=许愿池 ActivityWishingPoolCondition.cs:43 / 每日特惠 GiftMeta.Daily.cs:167）——抢购现在是拿"换身份(新随机id重建)"当"重置状态"的手段，正解=**giftId 确定性（activityId*100+货架槽位）+ 换场 ResetGiftPurchaseNum**，限购语义等价、纯活动侧不动发货端；若要保留每场记录则 id 编码场次 f(activityId,场次)。发货端兜底反查（WorldCupGuess/BPScore 范式）仍要做（救存量随机号）。⚠️**一个产品决策要用户拍**：跨场迟到的真钱订单认哪场——①认旧场发货不计新场限购（保守推荐）②拒绝退款③计入新场（会吃错新场额度/库存）；别让代码默认选。⚠️别照搬手册案的 EnsureActivityGiftPurchased（一次性解锁语义≠限量限购语义）。参考=KB\产出-数值设计\X3_英雄养成手册\_X3NEW-3198_丢单修复_决策记录与接管入口.md（§5 实机验证手册含造测试态三坑）。W1 无抢购不阻塞 D0；**抢购任一周上线前必修**。

- ✅**08-27 深夜收口（Editor 实机验证+服务端热载+新档位）**：
  ①「即将开卖」破案=钻石档 giftId=0（新客户端 canBuy 要求 giftId>0，旧服务端 DLL 只给直购档建 gift）——**不是场次预告**；判据=即将开卖档的"剩余"数正好对上钻石档限量 20/15/12/10。
  ②服务端恢复版已重编热载（编法=dotnet build server/GameServer.Hotfix -p:BuildProjectReferences=false，绕运行中进程锁 DLL；产物落 server/Resource/Hotfix/Debug/ 不是 bin 死路径；reload[14] success 21:03）。验法=客户端重登开抢购界面看钻石档亮没亮。
  ③恢复版 9 客户端文件已 checkout 进 C:/x3-project 主工作区（挂别人 feature/x3-voyage-ux-20260827 分支上，未提交未切分支，与该分支零交集；还原=git checkout -- 这9个文件）；Editor 已吃下重导，实机界面=重做版（用户截图证实）。
  ④**新增 $99.99 航海罗盘档（用户08-27拍板 罗盘x200）**：FlashSalePack 820509(W1)/820609(W3)·PackPrice115·全服限10·sort9；Pack 211143/211144+Reward 41000568/69+i18n 16语「航海罗盘礼包」；已双分支落地 dev_festival 7c842709 / dev aa69c3ae；⚠️ROI 2.89（罗盘按820506反推722钻/个），低于同货架直购档 3.43-8.0，用户08-27拍板：罗盘200不变、ROI 2.89 接受。
  ⑤本地服 3080 时间被 GM 跳到 2026-09-13，场次表现按服务器时间看。Jenkins 仍瘫（磁盘满），两笔配置的构建待运维清盘后补触发。

## 🔴 「空货架 + 距开抢没有倒计时数字」的根因：**活动在玩家在线期间才开启 ⇒ 只建空壳，没人填**（2026-09-03 实证，线上有同款风险）

**现象**：抢购界面 9 格全空，顶部只显示「距开抢」三个字、**后面没有倒计时数字**。

**铁证（客户端自带诊断，直接去 Editor.log grep）**：
```
[FlashSale] 下发 packs 为空（activityId=…），货架将全部隐藏
[CDCHK] curWindowIndex=-1 inWindow=false winStart=0 winEnd=0 target=0 | Label text=[距开抢] | Time text=[]
```
两个症状同源：`packs=0` → 9 格全 `Hide()`；`windowStartTime=0` → `targetTime<=0` → 倒计时文本被置空，只剩 Label。
（正常时 `winStart` 是下一场的绝对毫秒，如 `1788372000000`=UTC 10:00。）

**根因**：`ActivityMeta.FlashSale.cs` 的填充函数 `RefreshAllFlashSaleWindows` **只挂在 OnPostInit / OnLogin / OnReconnected 三条登录路径**；
而 `OnAddActivity` **只建空壳**（`packs` 空 / `curWindowIndex=-1`）。
⇒ **活动是在玩家已经在线之后才开启的**（本地 GM 开 / 线上 iGame 部署单到点开），三个钩子都不会再跑 ⇒ 永远停在空壳。

**🔴 线上风险**：抢购由 iGame 部署单到点开启，**那一刻在线的玩家会看到空货架 + 无倒计时，直到他退登重进**。
2026-08-03 那次修复只补了「登录时机」，漏了「活动开启时机」。

**测试期绕过**：退登重进即可（走 OnLogin 填充）。

**修法**（✅已落码，见下节）：在活动开启派发路径上对该活动补一次 `RefreshFlashSaleWindow` + `notify=true`，复用登录那条同一函数（幂等，不会重复建 gift）。
☠ **必须走 `Schedule` 延后一帧、不能直调**——该回调期 `Player.CanSendMsgToClient()==false`，直调会让建 IAP gift 的
`NewGiftInfoNtf` 被 GiftMeta 闸门吞掉 ⇒ 点 IAP 钮弹「礼包不存在」。照 `ScheduleFlashSaleLoginRefresh` 写。

**顺带核过的（都不是问题）**：`ActvFlashSale` 8205 场次 = `7200|36000|64800` 秒 = **UTC 02:00/10:00/18:00 各 2h**；
`ActvFlashSalePack` 组 82051 有 **9 个档位**（211126-133 + 211143 含 $99.99 罗盘档 820509）。
界面顶部那个 `7D 23:58:55` 是**活动总时长**，不是下一场倒计时，别看混。

### ✅ 已落码并实测通过（2026-09-03，分支 `feature/flashsale-open-fill-qa-20260903`，⏳待提 MR）

改 `server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.cs` 的 `AddNewActivityIds` 尾部
（`OnActivityStart` 循环之后、`ProcessUnclaimedRewards` 之前），纯新增 15 行：
```csharp
if (type2ActivityIds.ContainsKey(ActivityConst.TRIGGER_TYPE_FLASH_SALE) && Player.CanSendMsgToClient())
{
    ScheduleFlashSaleLoginRefresh(true);
}
```
三个设计点：①走 `Schedule` 延后一帧（不直调，否则 `NewGiftInfoNtf` 被吞→点 IAP 弹「礼包不存在」）；
②`CanSendMsgToClient()` 做闸，登录期为 false ⇒ 不会把 `OnPostInit` 排的 `notify=false` 覆盖掉；
③`notify=true`，因为这条路客户端不会重拉全量活动数据。`RefreshAllFlashSaleWindows` 本身幂等。

**★ 回归验证配方（复现"玩家已在线 → 活动才开启"这条路，别用重登来验，重登会走 OnLogin 把 bug 盖住）**：
玩家保持在线 → `!gm @<uid> GMRemoveServerActivityByCfgId 101037` → `!gm @<uid> GMAddServerActivityByCfgId 101037 11520`
→ 看两处：
- 服务端日志出现 `FlashSale window boundary push: uid=…, activityId=…` + 若干 `NewGiftInfoNtf` + `UpdateActivityDatasNtf`；
- 客户端 `%LOCALAPPDATA%\Unity\Editor\Editor.log` 里 `[CDCHK]` 的 **`winStart` 不再是 0**
  （实测 `winStart=1788429600000`=UTC10:00 / `winEnd=1788436800000`=UTC12:00），且**不再打印 `[FlashSale] 下发 packs 为空`**。

🔎 **通用取证手法**：客户端侧现象（空列表/空文案/状态不对）先去 `Editor.log` grep 代码里埋的诊断 tag，
比在服务端猜快得多——本案 `[CDCHK]`/`[FlashSale]` 两个 tag 直接把 `packs=0` 和 `winStart=0` 摆出来了。

---

## 📍 上线状态与在途待办（2026-09-09 实查，接手先看这段）

### 线上：配置齐了，但**没上** —— 缺的是提单，不是配置
- `qa` 上 `101037`(W1周末) / `101038`(W3周末)，`ActvType=84`，**`IsOn=1`**，`TimeController=0`，
  `ContentID`=8205/8206 → `PackGroup` 82051/82061，`ActvFlashSalePack` 26 行（马戏9+W1 9+W3 8）
- ☠ **`ActvGroupSchedule` 里没有绑定行 ⇒ 线上不会自动开，必须 iGame 提单**
  （判据见 [[reference_x3_actvgroupschedule_binding]]：有绑定行=不提单）
- **数仓互证**：09-04 起抢购的四个 Pack `211130/211131/211132/211133` **全服 0 笔 0 买家**
  ⇒ W1 抢购线上确实未部署，与排期口径一致。
  （判「某档到底有没有上线」= 查全服成交量，方法见 [[reference_x3_config_library]] 末节）
- **入口** = `ActvOnline[38] GroupId=148`（周年庆面板）、`Priority=997`。找不到入口容易误判成「功能没做」。
- ⚠️ `ActvFlashSaleReward` **整表 0 数据行**（qa 上就是空的，不是导表丢了）⇒ 抽奖/助力奖模块没内容。
  **待确认是设计如此（纯货架）还是漏配。**

### 本地服已可验收（2026-09-09 20:00 状态）
- 配置：`origin/qa`(`4574b0532b4`) 导表 → 28 张表 + 16 语 i18n 同步到三份 ProtoGen；
  跳过 `ConstCfg`（结构变）+ `MechaDriver*` 5 张（新表）。备份 `_protogen_backup_20260909_192025`
- 抢购已开：`!gm @29002 GMAddServerActivityByCfgId 101037 10080`
  → `activityId=7683494445204897792`，窗口 09-09 11:22 ~ 09-16 11:22（服务器时间）
- **没动客户端 git 分支**：本地有 229 个在途改动，且抢购 12 个 `.cs` + prefab/anim/mat 与 qa blob 全同
  ⇒ 只同步配置即可。做法与安全边界见 [[reference_x3_local_server_truth]] 末节
- 🔧 工具：`KB\方法论\tools\x3_local_sync_config.py`（幂等、自动备份、三条安全边界内建）

### ✅ D50 新货架两支都已落地（2026-09-09 21:00 复核）
- `dev_festival`：`acf31ee5`（df 头 `5e69e385`），jolt #3400 SUCCESS
- `qa`：**已在 `origin/qa` 上**，实测 W1 九档 = `820501`(钻500) / `820505`($4.99) /
  `820506`+`820510`+`820511`(三个$19.99) / `820507`($49.99) / `820508`+`820512`+`820509`(三个$99.99)，
  Sort 1-9、新 ID `820510/511/512` 都在
- ☠ **但 MR !666 的 state 是 `closed`、`merged_at=None`** —— 并发会话关掉了 !666，
  改动走另一条路（`tmp/rb674` 或 `gdcfg-qa-merged` 那条）进了 qa。
  **这是「MR 被关 ≠ 内容没进去」的又一例**（同族见 [[workflow_x3_protected_branch_mr]]）
  ⇒ 🔑**判「改动到底进没进」永远查目标分支的实际内容，别看 MR state**：
  `git show origin/qa:tsv/ActvFlashSale__ActvFlashSalePack.tsv | awk -F'	' '$1~/^8205/'`

### 🔴 未修 BUG：钻石档购买不记账（2026-09-10 本地测限购时暴露）

钻石档（`PriceType=0`）买了不扣全服限量、不加个人已购、不记 BI —— 一个 `return` 漏三样。
根因 = 2026-08-05「钻石档也建 gift + 客户端改走 Gift 路径」改造，
下游三处 `PriceType: 1` 过滤只放开一处；`origin/qa` 上仍在。
修复 = `ActivityMeta.FlashSale.cs` 的 `311` / `473` 两处去掉 PriceType 限制。
**完整根因/影响面/修复 diff/诊断判据 → [[reference_x3_flashsale_config]] 的「未修 BUG」节。**
⏳ 状态：方案已给用户，**等授权**（服务端热更代码、影响付费限购，要程序过目）。

### ⏳ 在途待办
1. `ActvFlashSaleReward` 空表要不要配 —— 待产品确认（整表 0 行，抽奖/助力奖模块没内容）。
2. 线上仍未部署（缺 iGame 提单，非配置问题）。

### ✅ 界面文案 25 条已补回 dev_festival（2026-09-10）

整个限时抢购界面的字（活动名/抢购中！/抽奖/惊喜宝箱/分享三件套/拥有数量…）
在 `dev_festival` 上曾**全部缺失**，跑到界面就显示 key 原文。
qa 侧由 !702 修好，df 侧补在 **MR !712**（`Text__Text.tsv` +43 -0 纯追加，其中限时抢购 25 条）。
搬行工具 = `x3_row_sync_branch.py`（**禁 cherry-pick**：合并驱动会把新增行全吃掉且报成功，
详见 [[feedback_x3_branch_strategy]] 末节）。
