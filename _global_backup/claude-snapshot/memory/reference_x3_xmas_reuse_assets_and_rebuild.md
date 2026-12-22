---
name: reference_x3_xmas_reuse_assets_and_rebuild
description: X3 仓里现成的去年圣诞整套 UI 资源（分组129框/页签、ice_Christmas 入口图标、背景、拼图）可直接替换黑五借用DK；以及旧 MR 在新 tip 重建时 Reward 行号撞号与 Text 别名行冲突的处理法
metadata:
  node_type: memory
  type: reference
  originSessionId: 3824077e-4f45-4e79-8f52-a8717ea111cb
  modified: 2026-12-01T02:47:20.619Z
---

**去年圣诞现成资源（2026-12-01 盘点核实，尺寸与黑五槽位一一对应）**
- 分组框：ActvGroup 129「圣诞庆典」= 入口 ice_Christmas_icon_4 + 顶 Christmas_bg_2(1080×112) + 底 Christmas_bg_1(1080×140) + 退出 btn_1 + 亮页签 btn_3 + 暗页签 btn_2。
- 入口图标 124×136：ice_Christmas_icon_2 礼盒 / 3 彩灯船 / 4 花环奖杯 / 5 金拼图 / 6 糖果加绿箭头（兑换）/ 7 鹿角 / 8 驯鹿桌，Christmas_icon_1 圣诞树礼物堆。
- 背景：540×500 用 Christmas_bg_3/6/7/12；540×960 RGB 用 bg_4/8；拼图 800² 用 Xmas_bg_1，格子 160² 用 Christmas_bg_11；福箱箱体用 Christmas_box_1/2（720²）。
- DK 注册查 `client/Assets/Res/Config/DisplayKey/Path_*.asset`（`key:` 行）；Editor 下的 Display_*.asset 不全，用它判断会误报缺失。
- 道具 icon_global_Christmas_1/2/box 已被旧道具 1030/1031/1118~1120 占用，新货币别借（会撞图）。
- ☠ 预购连锁头像 DK_img_multi_tier_buy_hero4 是万圣魔女（南瓜帽），黑五在用，圣诞必须换。
- 盘点明细：`KB\产出-数值设计\X3_12月圣诞节\第1包复用配置_20261124\美术盘点_20261201\`

**旧 MR 在 df 新 tip 上重建（row_sync）时的两类冲突**
- Reward 行号（col0）被别人先占：`x3_row_sync_baseline_check.py` 报 Reward「冲突 N」。处理方法是把本包全部新行的行号统一加同一个偏移，挪到空号段；RewardID 组号不变，组内顺序和连续性保持。新旧行号映射存 json。行号不被别的表引用，事先用 git grep 核过。
- Text 表：旧分支把新 key 用「|」并进共享别名行，df 又改过同一行 ⇒ row_sync 拒绝执行（报「基线不同」）。先确认旧分支没改任何既有 key 的内容，再把本包新增 key 按内容分组、单独成新行追加到文件末尾，共享行一字不动。
- 双向丢行审计：本包旧行（Reward 按映射）在新分支全部存在，df 全部行也全部保留 ⇒ 都是 0 才算过。脚本思路见 `rebuild_20261201_dual_audit.json`。
- 解析 tsv 表头要用 csv 模块（表头格含带引号的多行注释），英文字段名行 = col0=="ID" 那一行；不能固定取第 6 行。

**☠福箱的「传说/至尊视频」（ActvCrafting.DK_LegendVideo / DK_SupremeVideo，例如 elina_skin02/03_entrance_sbs）是大奖皮肤的单人透明 SBS 展示，画面里没有背景。**「换节日版视频」只能靠改皮肤服装来实现，结果会跟玩家实际拿到的大奖对不上。所以这两段视频跟着大奖皮走：大奖不换，视频就不换。☠ 换大奖时有 3 处视频要一起改：ActvCrafting 的两列视频，加上 **ActvOnline.DK_Video**（UIHelper.Activity.cs:307-330 会优先拿它播福箱主界面的角色展示）。还要连带查榜奖铭牌、集市里在卖的旧皮、活动描述里的角色名（2026-12-01 赛米拉换大奖时漏了 DK_Video，被审查抓到）。要节日感，去换箱体、背景、底座和累充场景。（2026-12-01 盘点核实，已交 leader 转用户二选一。）

**换皮出图/克隆配置的两个小坑（2026-12-01）**
- 「实底背景」不一定是 RGB：很多 540×500 活动背景是 RGBA，底部有一段 Alpha 渐隐（例：bf_bg_17 第 350~450 行 Alpha 从 239 降到 0），这样才能跟 UI 衔接。后处理前先读原件的 mode 和 Alpha 分布；新图裁切缩放后直接套原件的 Alpha 通道，不要存成 RGB。
- 克隆大富翁岛组（ActvVoyageIsland 和 ActvVoyageEvent）时，岛名和岛介绍的 Text key 是按行号自动生成的（TXT_ActvVoyageIsland_IslandName/IslandStory_<ID>）。新行号一定要补对应的 Text 行（内容照抄原 key），否则岛名显示为空。克隆映射见 `island_clone_20261201.json`。

**纪念卡卡面与小图标规格（2026-12-01 赛米拉卡 1085）**
- 现役 t2 卡面：face1、face2 都是 680×1024 RGB，金色华框和底部宝石画在图里；`MemorialCardUpgrade/<英雄>/<英雄>_tN_face1/2.png`。
- 卡片道具小图标（icon_card_image_*）：256×256 RGBA，face1 缩小后倾斜约 2.4°，外加一圈软阴影。用工具 `KB/方法论/tools/x3_memorial_card_icon_from_face.py` 生成，不要直接拉伸。
- 新卡出图：用 muse 的 portrait_2_3（1280×1920）出，等比缩到高 1024 后居中裁成 680 宽。face2 要拿已定稿的 face1 当唯一参考，保证同一个人、同一场景。

**D 盘紧张时，在稀疏 WT 里落 DK 图（2026-12-01）**
- 不要整目录检出 ActivityImg_Download（LFS 大图很多）。sparse 只加 `<目录>/*.meta`（给 meta 模板和 guid 用）和新文件名 pattern；提交时用 `git add --sparse <路径>`，提交后用 `git show --stat HEAD` 数一下文件数。
- `.meta` 不要用工具默认的「目录里第一个 png.meta」当模板。按要替换的原件逐张抄它的 meta，再换 guid 和 spriteID，这样压缩、尺寸、类型都和原槽位一致。先把 meta 写好，`x3_dk_register.py` 发现已有 meta 会直接沿用。
- 纪念卡等同族按角色名命名的图（`samira_tN_faceX.png`），注册时要手写 Display 和 Path，不能用工具（工具会按 DK 名重命名文件）。Path 的 keys 段和 values 段必须插在同一个下标（按 lower() 排序找位置）。
- 受管图集的范围看 `AtlasPagingConfig.asset` 的 managedRoots 和 scope：`Res/UI` 是根，ItemIcons 和 ItemIconsHigh 受管；ActivityImg_Download、ActvVoyage、MemorialCardUpgrade 不受管，可以直接落图。
- ☠ 纪念卡只要填了 DK_ImageBig2（第二卡面），对应等级组就必须有一级的 UnlockContents 含 2，否则导表报「已配置 SecondFace，但 group 没有任何等级解锁它」。编号含义：1=回忆1，2=第二卡面，3=回忆2，4=动态卡面1，5=动态卡面2。反过来，挂了解锁却没配对应资源也会报错。所以回忆剧情不做时，Lv2、Lv4 的解锁要留空，照 `def/memorialcard_content_validation.py` 的校验来。

**借共享 Unity 给受管图集（ItemIcons）分页（2026-12-01）**
- ☠ 开工前做基线：主仓里已经脏的文件（别人的未提交改动），除了记 SHA，还要把原文 cp 一份。只记 SHA 的话，Unity 自动维护会把同族的其他分页（P8/P9）也一起重写，原文就找不回来了，只能按 SHA 枚举重建（工具 `KB/方法论/tools/x3_atlas_baseline_recon.py`）。
- 流程：把图和 meta 拷进 `ItemIcons/New` → 桥调 `AssetDatabase.ImportAsset` → 轮询 `TFWEditor.AtlasAutoSplit.IsBusy` 直到 false、`LastError` 为 null → **先把产物存进过程稿** → 还原主仓（删图、写回分页、写回 `Library/AtlasPagingValidation.json`）→ 再跑一次 `AssetDatabase.Refresh`，让资源库忘掉已删的图，然后复核 SHA。
- 搬进分支：只把自己的 guid 追加到目标页四段的末尾（`x3_spriteatlas_insert.py`，df 的惯例是追加，不排序）。不能整文件覆盖：主仓分支旧，页内容和 df 不一样。
- 后台长轮询可能因为系统内存不足被杀。被杀后不要自动重跑，改成单次查询 IsBusy。

**新铭牌（PlayerTitle Category=2）出 NP 三图（2026-12-01 狂猎 349~351）**
- 现役头衔图标 DK_icon_global_xmastitle_* 本身就是带右尖角的气泡框，直接作 self 源图。只有 map 版要 gpt EDIT 去掉右尖角（prompt 要写明框体金属色按档位不变，绿幕底 → remove_background）。
- 然后跑 `x3_nameplate_build.py`。尖角大的用 `tail_rule: body`，否则聊天预览右侧会露出原生气泡。落库用 `x3_nameplate_register.py`，加手写 NameplateDeco 三张表。Nameplate 是受管图集，要排共享 Unity 分页。

**脚本克隆配置行的两个坑（2026-12-01 B 类并入 !6450）**
- Reward 克隆行时 DisplayOrder（col14）要在组内重新排成不重复的值；整行照抄会被导表报「DisplayOrder 重复」。照源组的递增值依次填。
- 不是所有 tsv 的英文字段行都叫 `ID`：ActvFlashSale / ActvFlashSalePack 叫 `Id`。定位表头用 `in ('ID','Id')`。脚本中途失败时，已写盘的表要先 `git checkout` 还原，再整体重跑，否则断言原值会不过。
- 抢购分期：BuyCount=1 很可能是整期每人一份。后续期次要照黑五二期，礼包按期整套克隆（新 Pack ID），不要和前一期共用同一批包。
