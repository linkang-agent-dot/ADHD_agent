---
name: reference_x3_memorial_card_code_map
description: X3纪念卡代码事实：最高等级配置驱动(加LV7服务端0改)、UnlockContents枚举1-5、无品质字段(框画在卡图里)、视频不透明VideoRoot、飞出过场可借UIHeartDiary
metadata:
  type: reference
---
11-17 摸底（origin/dev_festival f1f8740d9e7，只读）：
- 最高等级 = `MemorialCardLevel` 配置（`MemorialCardUtils.GetMemorialCardMaxLevel` 读 GroupInfoMaxLevels，等级 ID=group*1000+level）。**只加属性的 LV7 = 只加一行配置，客户端、服务端都不用改**。
- `UnlockContents` 只有客户端读（服务端 ClientOnly）：1 回忆 1 / 2 第二卡面 / 3 回忆 2 / 4 动态卡面 1 / 5 动态卡面 2（枚举 `MemorialCardContentType`，在 MemorialCardUpgradeTestContent.cs）。加新内容类型要改：解锁反馈、详情页按钮行（写死 4 个按钮，ContentActions.cs:23-58）、预览 LevelFlow。
- **没有品质 / 稀有度字段**：紫卡 / 金卡只是卡图里画的框；`DK_Frame` 列从没被读过。`MemoryShowcaseRarity` 属于约会回忆卡，跟纪念卡无关。
- 卡面视频：`UIMemorialCardTemplate/Img/VideoRoot` + `RVideoPlayer.PlayEmbedVideo`，不透明 H.264，3 秒循环；全屏视频走 `PlayFullScreenVideo`。卡片飞入后播 CG 的 DOTween 在 `UIHeartDiary.cs:140-183`，做飞出就倒过来用。获得弹窗 `UIMemorialCardNew` 没有动画。
- 方案与效果图：`KB\产出-数值设计\X3_12月圣诞节\纪念卡表现优化_20261117\`。纪念卡美术坑见 [[feedback_memorial_card_face_not_skin_copy]]。
- ☠**换本期纪念卡要连「本期大奖」预览一起换**：大富翁、挖孔的「本期大奖」入口读 `ActvVoyage[ActvOnline.ContentID].MemorialCardPreviewID`（挖孔借用 8501 这行，UIDigKeys.MemCardPreview.cs），这一列只有客户端读。11-18 黑五挖孔的投放已从卡 92 换成 111，预览列漏了，界面一直显示上期卡，修复是 df !5844 / dev !5845。换卡时这一列也要 grep。
- 11-24 补（local/df-20261118 @58a3eb22553）：存档每卡只有 `level`+`number`；`UpgradeMemorialCardLevel`(MemorialCardMeta.cs:153-187) 按 MemorialCardLevel 第5列 cost 扣张数升级，首张入手自动升1级扣1张(`UnlockAutoMemorialCard`)。⇒ 球星卡「拿到即到档」= 复用 level 存档位，只需新增「直接置级不扣张 + 低档转回收分」一个方法。数值锚点：45 组卡；主流顶配 LV6=6000(60%单兵种)/24000战力，单兵种1%≈400战力；全兵种600≈18000战力(1%≈3000)。球星卡案入口 `KB\产出-数值设计\X3_12月圣诞节\集卡册×纪念卡_球星卡化_20261118\_目录说明.md`。
- 11-24 补「单卡深度基准」（大富翁卡，组 1017~1033）：练满 20 张，每级所需张数 1/1/2/4/6/6；满级 LV6 = 单兵种 60%，战力 24,000。每张卡的投放上限 37 张：阶段奖 8 + 成就礼包 6（$19.99/$49.99/$99.99 分别给 1/2/3 张）+ 拼图 1 + 集市 22（主档 19 + 尾档 3），比满级多 17 张，属于历史配超。节日套卡就是拿这个当深度单位来设计的（草案见球星卡案目录的 `节日套卡_深度对标2张纪念卡_草案_20261124.md`）。
- 11-24 设计范式（随机开卡的保底）：开箱时「满级卡移出卡池」，同时让总投放箱数 = 全部满级所需张数 ⇒ 第 N 箱 100% 集齐并满级，回收和兑换系统都可以省掉；再加「N 箱必出最高品质」压住最晚出货。模拟工具：球星卡案 `_tools/box_pity_sim.py`。☠这要按玩家卡等级动态出卡，Reward 随机组做不到，需要服务端新开箱逻辑。
- 12-01 补「深度视差」接入点（df-20261118 只读）：卡图 = UIMemorialCardTemplate 的 Root/Animation/Img（TFWImage，☠代码注释警告：不能改它的 material，会被换到全局共用材质通道）⇒ 视差走新子节点 ParallaxRoot（与 VideoRoot 平级，播视频时关）；列表/卡池走 isSmall，天然排除；客户端目前没有任何地方用 Input.gyro；画质分档用 GameQuality.Quality（Low/Medium/High/VeryHigh + QualityChanged 事件）；face1 是单张 Sprite，没有进图集，深度图可以共用 UV。方案在球星卡案 v7 第 ⑤ 节，深度图工具在 _tools/make_depth_map.py。
