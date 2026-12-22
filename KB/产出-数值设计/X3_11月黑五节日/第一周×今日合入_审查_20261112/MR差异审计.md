# 第一周活动 × 11-12 合入 dev_festival 的 MR：差异审计

- 审计时间：2026-11-12 约 19:45–20:20（只读，没有改仓库、没有 push、没有用 Unity）
- 基线：`origin/dev_festival` @ **f5fbe3c97a9**（开工 fetch 时就是这个 tip）
- 审计过程中 df 又进了 3 个提交，一并审了：`bcd7c9cb1d9`(!5492 补回8501) → `c7a875ec3b1`(!5489 星璃) → **`8196b3c5706`(!5498 bf_icon_3 修复，写报告时的最新 tip)**
- 每个 MR 都按 `git diff <merge>^1 <merge>` 看真正落到 df 的变化（10 个 merge 的 parent1 都是前一个 df tip，first-parent 链连续，没有跳过的提交）

## 一、结论

**今天合进 df 的改动没有误删、也没有改坏第一周活动用到的行。** 碰到第一周数据的只有两类，都是 MR 本来要改的：
1. **!5466** 改了第一周的每日充值和罗盘累充这几行：100653、100654、103911、103912，以及 ActvKvkTask 119/121/122/123。改完和 `origin/master` 逐字段一致，等于把线上已有的配置同步回 df。
2. **!5471** 换了大富翁 P1/P2 的背景图；**!5478** 在福箱 101047 加了「互动预览」按钮。这两个只动客户端资源和代码，DK 和 GUID 都没变。

今天唯一一次误删是 **8501 挖孔商店那 3 行**，由 !5327 删掉。它属于 108502 深渊探宝，是第二段的活动，不在第一周范围内。**已由 !5492 补回，内容和删之前一字不差**。另外，第一周有一个**之前就存在的 DK 死链**：100657 的图标 `DK_img_Activity_bf_icon_3`，不是今天的改动造成的，**!5498 已修好并合进 df**。

## 二、每个 MR 碰没碰第一周的数据

第一周数据的范围：先取 26 个第一周活动在 ActvOnline 里的行，加上各自内容表里对应的行，再沿表头第 3 行写明的引用关系往下追 4 层（Reward 按组号追），另外加上 ActvGroupSchedule、ActvEmbeddedTask、ActvGroup 168/173 里相关的行。基线版和 tip 版各追一遍，合起来共 **2557 行配置**，涉及 **971 个 TXT key** 和 **199 个 DK**。只用表头英文字段名定位列。

| MR | merge sha | 改了哪些表 | 碰没碰第一周 | 结论 |
|---|---|---|---|---|
| !5441 俱乐部边框回退 | e10b38bce06 | 2 个 .cs + 2 张俱乐部边框 png（艾琳娜104703/星璃104404） | 没碰配置；改的是福箱奖励皮肤在俱乐部里的显示 | 没碰（只改客户端显示，没有配置行或 DK 改动） |
| !5450 艾琳娜QTE文本 | cac993fa794 | Text 新增 3 个 key | 没碰 | 没碰：0 个 key 丢失，0 个改值 |
| !5451 限时抢购阶段奖进度条 | 892730d087a | UIActvFlashSale.StageReward.cs + prefab | 没碰（限时抢购不在第一周名单里） | 没碰 |
| !5465 皮肤阶梯礼包视频 | b8f66e3a455 | 2 个 mp4（同名替换，礼包 907/908） | 没碰（ChainPack 907/908 不在第一周范围里） | 没碰 |
| !5350 阿米娜钓鱼皮肤+纪念卡101 | 1454e79a95b | Dialogue+16 / HeroClubInteract+1 / HeroSkin+1 / Item+2 / MemorialCard+1 / Level+6 / Text 新增 36 个 key；6 组 Display/Path 只有新增 | 没碰 | 没碰：只有新增，没有删或改；新 ID 跟 dev/qa/master/df11 都不撞号。Text 行级 diff 显示「删20改95」，是同中文多 key 合成一行时的拆合造成的，按 key 比对 0 丢 0 改 |
| !5327 + !5194 钓鱼优化（同一个 merge） | f6c7136e730 | 25 张 tsv + 服务端/客户端 | **第一周没碰**；**删了第一周以外的 8501 货架**（问题 P1） | Reward 删 59 行、改 17 行，Rank、FishingGame、BattlePassScore 9203、HeroClubInteract 20 的改动都逐行反查了是谁在引用，全部属于钓鱼（10072106~109、内容 34304、榜 2086~2096、礼包 4903063~070）或阿米娜基础行，第一周没有任何活动引用这些行。Text 0 丢，改了 10 个 key，都是钓鱼的 key |
| !5471 大富翁背景重画 | dc286f520c8 | 4 张 png（elina/crystal/elysia/celeste，同名替换） | **碰了，是有意替换**：`DK_img_Activity_voyage_blackfriday_bg_elina/_crystal` 是 102815/102816/101841/101842 的 ActvImg | 没问题：.meta 没动，GUID 没变；用 LFS 对象核过尺寸，新旧都是 540×960 |
| !5466 每日累充同步 + 罗盘老虎机白名单 | a757240a199 | ActvOnline 改 6 行 / ActvKvkTask 改 1 行加 3 行（表头加 TaskNameFormat 列）/ Item+1 / Reward+83 / Text 改 2 个、加 6 个；Display/Path 加 1 个 | **碰了，是有意改动**（见下面 3.2） | 没问题：改完和 origin/master 逐字段一致；100653~100656 的白名单只加不删（226→234），加完和主累充 100652 的集合完全相同；新增 Reward 行和组号都不撞号 |
| !5478 QTE 播放器 + 福箱「互动预览」 | 0ec9b18a501 | 20 个 .cs（含 UIActvCrafting.InteractPreview.cs / UIActvCraftingFrostPreview.cs）+ 资源 + Text 新增 9 个 key | **碰了福箱 101047 的界面代码**（ActvCrafting 1521 的至尊皮 104703 会显示这个入口） | 没问题：按钮用的 key `TXT_HeroClubQte_Preview_Btn` 等 5 个、图 `img_club_interact_intimate.png`、104703 的时间轴 json 和 mp4 在 tip 上都在；没配时间轴的皮肤整块不显示。**编译和实机没核**（不能用 Unity） |
| !5479 QTE 播完释放 | f5fbe3c97a9 | 2 个 .cs | 没碰 | 没碰 |
| （原在途）!5492 补回 8501 | bcd7c9cb1d9 | ActvExchange 新增 3 行 | 第一周以外 | **已修**：850101~850103 和删之前（f6c7136e730^1）、origin/dev、origin/master 逐格一致 |
| （原在途）!5489 星璃104404 QTE | c7a875ec3b1 | 资源 + Text 新增 7 个 key | 没碰（福箱 1521 的至尊皮是 104703，不是 104404） | 没碰：0 个 key 丢失 |
| （审计中新合入）!5498 bf_icon_3 死链 | 8196b3c5706 | ActvOnline 100657.ActvIcon、ItemObtain 101920.ObtainIcon：`bf_icon_3`→`bf_icon_1` | **碰了第一周 100657，是修复** | 没问题：只改了这 2 格；`DK_img_Activity_bf_icon_1` 在 tip 上能正常解析 |

## 三、问题清单

### P1 8501 挖孔商店 3 行被钓鱼 MR 删掉（第一周以外）：已修

- **活动**：黑五海妖挖孔「深渊探宝」，AO 108502（ActvType 85，ContentID 8501，第 2 段 11-20~26）。另外 108501（挖孔首轮测试）也引用 8501。**不在第一周 26 个活动里。**
- **表和行**：ActvExchange 850101、850102、850103（ContentID 8501，打捞铲×1、打捞铲×10、5 分钟加速）。客户端 `UIDigKeysShop` 按 ContentID 读这个货架（`UIDigKeysIdle.cs:67` 有注释说明），删掉后无人机补给站就是空的。
- **证据**：`git diff f6c7136e730^1 f6c7136e730 -- gdconfig/tsv/ActvExchange__ActvExchange.tsv`。钓鱼重建自己的 8502 货架（删 850104~850123，加 850124~850140）时，把 8501 的 3 行也删了。删之前 dev、master 上都有这 3 行，说明是 df 独有的误删，**没有带到 master**；!5490（df 同步 dev，还没合）的源分支上这 3 行也还在。
- **严重度**：原本是**高**（第 2 段开场商店是空的）。**现在已修**。
- **修复核对**：!5492 → `bcd7c9cb1d9`。`git diff bcd7c9cb1d9^1 bcd7c9cb1d9` 显示只加了这 3 行，各列和删之前逐格一致。**按 f5fbe3c97a9 审时这个问题还在，按最新 tip 已不存在。**
- **建议**：不用再改。以后删 ActvExchange 行要按 ContentID 圈定、再查 ActvOnline 里谁指向它，不要按号段删（跟 memory 里 `F:x3_exchange_rows_delete_by_contentid` 是同一条教训）。

### P2 !5466 直接改了第一周的每日充值和罗盘累充行：有意改动，和线上一致

- **活动和 AO**：103911（罗盘每日，跟大富翁 P1/P2 走）、103912（黑五每日，跟 100652 走）、100653（罗盘累充 P1）、100654（罗盘累充 P2）
- **改了什么**（`git diff a757240a199^1 a757240a199 -- gdconfig/tsv/ActvOnline__ActvOnline.tsv gdconfig/tsv/ActvKVKTask__ActvKvkTask.tsv`）：
  - ActvOnline 100653、100654（还有第一周以外的 100655、100656）：`RechargePointPackWhitelist` 只加了 3791101~3791106、3791201、3791202，226→234 包，跟 100652 的集合完全一致，没删任何包，也没有重复。
  - ActvOnline 103911：`ContentID` 3904→3912，从周年 103904、万圣 103908 共用的 3904 里拆出来。3904 本身没动，所以那两个活动不受影响。加了 234 包白名单，改了说明。
  - ActvOnline 103912：加了 234 包白名单，说明删掉了「500 积分换 1500 兑换币」那句。
  - ActvKvkTask：119 加了 `TaskNameFormat=每日{0}`；新增 121（3908，902 型，500 积分，奖励 67130）、122（3912，901 型，奖励 15720004，跟 112 一样）、123（3912，902 型，200 积分，奖励 67131）。
- **对线上的核对**：这几行在 `origin/master` 上已经存在，内容一样（103911=3912、白名单 234、KvkTask 119~123 带 TaskNameFormat、103912 新说明都一致），所以 df 只是追平线上，**不会出现进行中换 ContentID 导致重复领奖或丢进度的问题**。
- **严重度**：**低**（没有缺陷，只记录）
- **两个附带的小点**：
  1. 103912 的说明不再提 500 积分档，但任务 121 还在。MR 讨论里写的是用户要求「直接改任务名」，靠「每日…」这个任务名告诉玩家。MR 自己也写了「实机新名称、长文本及语言切换未核」，**这点没核，需要实机看一眼**。
  2. `origin/dev` 的 ActvKvkTask 还没有 TaskNameFormat 列，103912 也还是旧说明。按 ID 比会显示 121~123 不同，但不是撞号，只差这一列。等 !5490（df 同步 dev）合进去就会补齐。

### P3 第一周 100657 图标 DK 死链：之前就有，已修

- **活动和 AO**：节日总累充私密皮 100657（还有 ItemObtain 101920）
- **问题**：`ActvIcon=DK_img_Activity_bf_icon_3`。在 3c85f25acd8（今天第一个 MR 合入前）和 f5fbe3c97a9 上，Path_* 里都**查不到这个 key**，所以**不是今天的 MR 造成的**（来自昨天的 !5414）。!5466 在 tableResInfo 白名单里加了它，但没有注册图片，MR 描述里也写明「存量问题，不擅自补」。
- **证据**：本次对第一周 199 个 DK 做了完整检查：Path 里有没有这个 key → objPath 文件在不在 → .meta 的 guid 和 Display 里登记的是否一致。基线 3c85f25acd8 和 c7a875ec3b1 都**只有这 1 个查不到**，其余 198 个都正常。
- **严重度**：原本是**中**（活动列表里图标显示不出来）。**现在已修**：!5498 → `8196b3c5706`，两格都改成了 `DK_img_Activity_bf_icon_1`，这个 key 能正常解析。master 方向的 !5501 还没合（`opened`）。
- **建议**：df 不用再改。master 的 !5501 要跟上。tableResInfo 里留下的 `DK_img_Activity_bf_icon_3` 不影响使用，下次整表重生成时会被清掉。

### P4 !5350 新增的 27 个 Text key 只有中文：第一周以外，记录一下

- 涉及 `TXT_HeroSkin_Name_102004`、`TXT_Item_Name/Desc/ObtainTips_180112/5302004`、`TXT_MemorialCard_*_101`、`TXT_Dialogue_DialogueTxt_1010101~1010208`：其他 15 种语言是空的。
- MR 写了「27 行 Text 待跑翻译」。这些属于钓鱼（第 2 周 11-23~29）。**不影响第一周**，严重度：对钓鱼是**中**，要在钓鱼上线前翻译完。

## 四、按题目逐项核对

| 要查的点 | 怎么查的 | 结果 |
|---|---|---|
| 第一周数据范围里的行被删或改（Reward/Pack/ChainPack/Item/ActvExchange/ActvTask/ActvKvkTask/GroupSchedule/EmbeddedTask/ActvGroup 等） | 10+3 个 merge 逐表逐行比对，再和第一周范围求交 | 只有 !5466（P2）和 !5498（P3 修复）碰到，都是有意改动 |
| 共享表被「顺手」改（Reward/Text/Pack/ActvOnline/ActvExchange/ActvGroupSchedule） | 所有被删或被改的行都反查了谁在引用 | 除 8501 货架（P1，已修）外，都只影响 MR 自己的模块 |
| 按 ContentID 删 ActvExchange 时误删别人的货架 | 只有 f6c7136e730 删了 ActvExchange | 只有 8501 这一处（P1）；8502 是钓鱼自己的货架；第一周的 1357/1358/1359 共 43 行没动 |
| 合并时有没有悄悄丢行 | 用 `merge^1→merge` 的差异看实际落地；Text 按 key 展开比对（防止同中文合行把 key 冲掉） | 所有 merge 的 Text 都是 0 个 key 丢失；删掉的行都能对应到 MR 写明的意图，或者是 P1 |
| 新增 ID 撞号 | 新增行按主键和 origin/dev、qa、master、dev_festival_11 比对；新 Reward 组号单独比对；新 Text key 比对 cn 值 | 没有真撞号（ActvKvkTask 121~123 和 dev 只差 TaskNameFormat 一列，见 P2） |
| GroupSchedule 和挂载关系 | 第一周范围里有 11 行 GroupSchedule + 5 行 EmbeddedTask | 都没动；今天只新增了 GroupSchedule 12263（钓鱼）和 ActvGroup 178（钓鱼） |
| DK | 4 个改了 Display/Path 的 merge 按 key 比对；第一周 199 个 DK 做三层解析 | 没有删除，也没有改 guid 或路径，只有新增；第一周唯一的死链是 bf_icon_3（P3，之前就有，已修） |
| i18n | 第一周 971 个 TXT key 在基线和 tip 上各查一遍 | 没有今天新出现的缺失；有 14 个之前就缺的，是白名单礼包的 `TXT_Pack_Desc/Tag`（如 130192~4、208531~3、800055~9），不是今天造成的，**这次没深挖是不是本来就不需要翻译的列** |

## 五、没核的项和原因

- 客户端代码（!5441/!5451/!5478/!5479/!5466 的 .cs）**有没有编译通过、实机表现对不对，都没核**：这次只读，禁止用 Unity。
- !5466 的任务名「每日{0}」在实机上的长文本和切语言效果没核（同 P2 第 1 点）。
- !5471 新背景和棋盘格子是不是贴合没看图，只核了 GUID 和尺寸。
- 第一周范围是沿表头第 3 行写明的引用关系追的。没写引用关系的列（例如 Reward.ItemID 指向的 Item、Item.UseParameter 宝箱内容）没有往下追。但今天所有 MR 对 Item 表只有新增、没有删改，所以不影响这次的结论。

## 六、复现命令

```bash
git -C C:/x3-project log --first-parent --format="%h %p %s" 3c85f25acd8..8196b3c5706
git -C C:/x3-project diff f6c7136e730^1 f6c7136e730 -- gdconfig/tsv/ActvExchange__ActvExchange.tsv      # P1
git -C C:/x3-project diff bcd7c9cb1d9^1 bcd7c9cb1d9                                                    # P1 修复
git -C C:/x3-project diff a757240a199^1 a757240a199 -- gdconfig/tsv/ActvOnline__ActvOnline.tsv gdconfig/tsv/ActvKVKTask__ActvKvkTask.tsv  # P2
git -C C:/x3-project diff 8196b3c5706^1 8196b3c5706                                                    # P3 修复
```

审计脚本在会话临时目录里，没有沉淀成工具：按引用追第一周范围（closure.py）、逐行比对（rowdiff.py）、Text 按 key 比对（textdiff.py）、撞号比对（collide.py）、DK 三层解析（dkcheck.py）。
