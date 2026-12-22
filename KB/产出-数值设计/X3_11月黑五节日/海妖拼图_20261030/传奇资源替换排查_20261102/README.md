# 海妖传奇资源：历史盘点（替换任务已撤回）

> 海妖18:21提供的!4878在途源已与df11旧快照区分，见[接收回执](海妖在途引用_1821接收回执.md)。本窗口没有新的用户版本选择；待机v5不视为已定稿。

> **任务已撤回：用户澄清问题在传奇皮肤本体，拼图不改。以下为历史只读盘点，拟替换建议作废，不是待执行清单。** 详见[撤回与交接](任务撤回_转交海妖.md)。

用户关心：拼图中海妖形象应与高级/橙色传奇皮肤一致；先确认哪些图要改、用哪版。

只读依据：fresh fetch后的 origin/dev_festival_11 @ f68c9f6eb5bc9689d14552a497ae8023cb32d9cf，配置AO101845→Puzzle1845→卡111；Path与Display双查，本地文件SHA与已定卡资源交接比较。未调用Unity/Bridge，不能以这些静态结论冒充当前海妖窗口的运行态。

## 结论

拼图底图仍是旧王座繁鳞图（SHA41b235782a78...）；卡111窗边卡面/图标/两张剧情/双动态已是后续定稿版本。皮肤40020203虽然Quality=4，远端头像和五支演出仍复用一期purple_tiamat_pirate。三条链互相独立：换皮肤视频不会自动更新拼图底图或卡面。

|位置|现DK|现资源（Assets/下）|现状|应换成（待确认）|归属|
|---|---|---|---|---|---|
|拼图逐格揭开后底图|DK_img_memorial_card_111_puzzle|Assets/Res/UI/Spirits/MemorialCardUpgrade/Tiamat/img_memorial_card_111_puzzle.png|旧二期王座/繁鳞图；不是当前人形v2|建议改为设计稿_v3_加冕/03_human_idle_v2.png的拼图适配版；尚无已确认800×800新成品，需确认后制作|本窗口|
|卡111列表/第一静态卡面|DK_img_memorial_card_111_face1|Assets/Res/UI/Spirits/MemorialCardUpgrade/Tiamat/img_memorial_card_111_face1.png|已换窗边首面v5，与卡面v5交接SHA一致|建议保留已定窗边卡面；不直接替换成皮肤待机图|本窗口|
|全亮大奖/奖励预览的纪念卡图标|DK_icon_card_image_111|Assets/Res/UI/Spirits/ItemIcons/icon_card_image_111.png|已换窗边版本图标，与交接SHA一致|建议保留；若用户要求改第一卡面则图标同步|本窗口|
|卡111第二静态/只读预览海报|DK_img_memorial_card_111_face2|Assets/Res/UI/Spirits/MemorialCardUpgrade/Tiamat/img_memorial_card_111_face2.png|已换窗边私密面，与整套交接SHA一致|建议保留已定私密卡面；PreviewFace2ResourcePath直接指相同文件|本窗口|
|卡111回忆一剧情CG|DK_img_memorial_card_111_memory1|Assets/Res/UI/Spirits/MemorialCardUpgrade/Tiamat/img_memorial_card_111_memory1.png|已换窗边剧情CG，与整套交接SHA一致|建议保留；剧情1110101起|本窗口|
|卡111回忆二剧情CG|DK_img_memorial_card_111_memory2|Assets/Res/UI/Spirits/MemorialCardUpgrade/Tiamat/img_memorial_card_111_memory2.png|已换窗边剧情CG，与整套交接SHA一致|建议保留；剧情1110201起|本窗口|
|卡111第一动态|DK_video_memorial_card_111_face1|Assets/Res/Video/Memory/video_memorial_card_111_face1.mp4|窗边3秒动态，与交接SHA一致|建议保留3秒/H264/无音轨，和皮肤待机v5为不同资源|本窗口|
|卡111第二动态/只读预览视频|DK_video_memorial_card_111_face2|Assets/Res/Video/Memory/video_memorial_card_111_face2.mp4|窗边3秒动态，与交接SHA一致|建议保留；PreviewDynamic2AssetPath直指此MP4|本窗口|
|拼图活动外背景|DK_img_Activity_Monopoly_deepsea_bg|Assets/Res/UI/Spirits/ActvVoyage/img_Activity_Monopoly_deepsea_bg.png|复用深海场景包装；不是角色立绘键|保留背景；须实机复核组合显示|本窗口|
|拼图框|DK_img_Activity_navigation_bg_7|Assets/Res/UI/Spirits/ActvVoyage/img_Activity_navigation_bg_7.png|复用航海框；不是角色立绘键|保留|本窗口|
|未领取格子遮片|DK_img_Activity_bf_voyage_puzzle_tile|Assets/Res/UI/Spirits/ActvVoyage/img_Activity_bf_voyage_puzzle_tile.png|现役黑五号角遮片；不是角色立绘键|保留；本次不改变任务或40铲|本窗口|
|活动入口ICON|DK_img_Activity_bf_icon_5|Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_icon_5.png|活动入口图标；不绑定MechaSkin40020203|暂保留；若用户指入口海妖形象再单独确认|本窗口|
|传奇皮肤40020203头像|DK_Img_C_H_40020202|Assets/Res/UI/Spirits/Role/Siren Portraits/Img_C_H_40020202.png|明确仍指一期紫黑头像|交海妖窗口换传奇专属头像；不可覆盖一期共用DK|01a19b0d|
|传奇皮肤40020203海兽待机|DK_video_siren_purple_tiamat_pirate_0|Assets/Res/Video/VideoRes/siren_purple_tiamat_pirate_0.mp4|明确仍指一期紫黑演出|视频_v1/siren_gold_tiamat_coronation_0.mp4；独立注册高级DK，不改一期共用键|01a19b0d|
|传奇皮肤40020203人形待机|DK_video_siren_purple_tiamat_pirate_1|Assets/Res/Video/VideoRes/siren_purple_tiamat_pirate_1.mp4|明确仍指一期紫黑演出|视频_v1/siren_gold_tiamat_coronation_1.mp4 或高级特效强化_v5_呼吸加微流光/siren_gold_tiamat_coronation_1_breathing_glint_v5_noaudio.mp4（候选，须用户选）；独立注册高级DK，不改一期共用键|01a19b0d|
|传奇皮肤40020203人形激活|DK_video_siren_purple_tiamat_pirate_2|Assets/Res/Video/VideoRes/siren_purple_tiamat_pirate_2.mp4|明确仍指一期紫黑演出|视频_v1/siren_gold_tiamat_coronation_2.mp4；独立注册高级DK，不改一期共用键|01a19b0d|
|传奇皮肤40020203海兽升级|DK_video_siren_purple_tiamat_pirate_3|Assets/Res/Video/VideoRes/siren_purple_tiamat_pirate_3.mp4|明确仍指一期紫黑演出|视频_v1/siren_gold_tiamat_coronation_3.mp4；独立注册高级DK，不改一期共用键|01a19b0d|
|传奇皮肤40020203人形升级|DK_video_siren_purple_tiamat_pirate_4|Assets/Res/Video/VideoRes/siren_purple_tiamat_pirate_4.mp4|明确仍指一期紫黑演出|视频_v1/siren_gold_tiamat_coronation_4.mp4；独立注册高级DK，不改一期共用键|01a19b0d|

## 使用边界

- 建议本窗口仅把旧拼图底图适配为已定高级人形v2。原图2048×2048，当前拼图800×800；不改变5×5布局、25格/10线/全亮40铲奖励。此方案尚待用户确认，不生成新图、不覆文件。
- 窗边第一面、私密面、双剧情、3秒动态已经按此前用户意见制作，不自行改回皮肤待机镜头；若用户要整卡也改，须明确范围。
- 高级v5静音候选为5.041667秒，不能直接替代纪念卡3秒动态。皮肤待机原片/v5选择交用户，随后由皮肤owner接入。
- df11当前快照未找到40020204行；普通版在海妖在途分支，未以旧df11状态断言该分支缺资源，不写其WT。
- 卡111第一/第二面DK、两段剧情已追到资源；只读预览另走PreviewFace2ResourcePath/PreviewDynamic2AssetPath，必须与第二卡面同步查。
- !4705已合并，后续确认后从最新df11新分支新WIP MR修，不能修改已合MR充当修复。
- 需用户确认清单与源版本后才落库；然后DK登记/门禁、完整导表、排队共享Unity连续录屏，用户点头后合入。

## 核验文件

DK引用链.json保存精确路径、Display GUID、当前本地SHA；位置资源替换清单.json供交接。代码绑定：UIActvPuzzle.RefreshView使用PuzzleImg；SquareItem只以DKbg1画遮片；大奖ItemUnitView读Item180111.DKIcon。
