# 钓鱼大师资源清理记录（2026-10-20）

基于 `3203978b7f8`，回溯从初始迁移 `611689ce4ed` 至当前的 14 个相关提交，只清理这些提交新增、当前工程无有效消费者的资源。

已删除 **210 个资源 + 210 个对应 meta**，删除工程资源共 **96.31 MiB**；同步移除 **13 条 DisplayKey 登记及常量**。运行回归已完成，提交范围为本次资源清理及本目录证据。

| 类别 | 数量 |
|---|---:|
| 旧 P2 UI 依赖 | 46 |
| 未引用的特效、材质、网格、贴图 | 42 |
| 未引用旧模型动画 | 1 |
| 未引用 Shader | 2 |
| 废弃 UI 动画 | 21 |
| 旧横屏界面及已替换贴图 | 85 |
| 未引用的 P2 源界面片段 | 3 |
| 已替换 UI 装饰 | 1 |
| 旧 V1/V2/V4 视频 | 9 |

## 引用判定与保留范围

- 检查代码、配置 TSV、Prefab/材质/动画等序列化 GUID、完整资源路径、DisplayKey 消费者和代码拼接的美术路径；从使用根计算递归依赖，允许删除互相引用但无人使用的资源子图。
- DisplayKey 登记、常量声明、导表白名单本身不作为业务消费者；同步删除登记，保持 Path keys/values 顺序、Display 条目和常量对应，总数减 13。
- Unity AssetDatabase.GetDependencies 原生复核保留资源的递归依赖，避免只靠文本扫描漏掉模型及导入器依赖。
- 保留当前 V5/V6 视频、海报、配置驱动的鱼种/道具/音频、当前 Prefab 依赖、菜单仍可使用的布局/重建输入和回归夹具。
- AIDocs 图册、参考图、源素材归档作为设计记录保留；检查了 104 个 HTML 的媒体链接，未发现需要删除资源作为其直接媒体来源。历史报告里的路径文字不算工程加载引用。
- 保留开始清理时已有的全部工作区改动，未改活动配置、网络协议或共享业务代码。
- 删除的是当前工作区资源，Git 历史和 LFS 缓存保持不变；此体积不等于构建包体减少量。

## 修改的登记文件

| 文件 | 改动 |
|---|---|
| `client/Assets/Editor/Config/DisplayKey/Display_FishingGame.asset:18` | 精确移除 13 项失效资源登记 |
| `client/Assets/Res/Config/DisplayKey/Path_FishingGame.asset:18` | 同步移除对应 keys/values，保留其余顺序及字段 |
| `client/Assets/Res/Config/DisplayKey/PathAssetList.asset:69` | displayKeyTotal 减 13 |
| `client/Assets/Scripts/Config/DisplayKeyConfig.cs:1817` | 删除 13 个无消费者常量 |

## 验证

- 删除后项目代码、配置、资源、ProjectSettings、服务端文本中，已删 GUID / 完整路径 / DK 引用为 **0**。
- 420 个删除目标均已不存在；原有 **39 个未提交文件哈希保持一致**。
- DisplayKey `--pre-build`：12815 条登记校验，悬空资源 **0**，重复/下标错位 **0**；原有 6 类历史警告未变化。
- 本次 4 个修改文件 `git diff --check` 通过。全工作区检查仍有先前远航赛奖励 Prefab 的尾空格，不属于本次清理，未改动。
- Unity 已恢复自动刷新并完成编译：isCompiling=false，GameMainLogic.dll 时间晚于 DisplayKeyConfig.cs，Console 错误 0；697 个保留根的 951 个递归依赖无文件缺失，43 个保留 Prefab 全部可加载。已补充逐界面游戏运行回归，详见下节。

## 运行回归（2026-10-20）

- 在本机 220 服 / 31860 角色，重新 Play 冷加载，经主界面活动入口进入钓鱼大师，未绕过活动入口。
- 正常入口覆盖主界面、活动介绍、图鉴、鱼种重量纪录、鱼篓、市集、订单规则/选鱼、渔场、今日鱼王排行、助力、鱼竿礼包、存钱罐、倍率等；稀有结果样式使用已有本地展示夹具打开，不发奖。
- 共 5 条路线、21 个界面、8 项断言通过，24 张截图；真实开始钓鱼 → 收线 → 收获结算完成，鱼饵由 2857 降至 2856。
- 两个渔场的 V5/V6 待机视频均已首帧就绪、循环开启，播放头持续推进；切换后正常返回首个渔场。
- 主代理查看了主界面、图鉴、市集、助力、收线和真实结算截图，未见丢图、粉色材质或白块。
- 全部运行路线结束后，Prefab/钓鱼业务源码与回归前哈希一致；开始清理时已有 39 个未提交文件仍保持原哈希。
- 日志增量有 82 条 LogError 消息，全部能在清理前日志找到相同消息（通用 DK 扫描、登录和其他模块），新消息 0；NullReferenceException / MissingReferenceException / error CS 均为 0。未把这些历史日志标为已修复。
- Play 自动重序列化 `NameplateAtlas.spriteatlas`、`AtlasItmeIcons.spriteatlas`；这两张无关图集不纳入本次提交，原工作区内容保留。
- 音频按既有要求未单独验证；无需服务端重启或 GM 改配置。

证据：[运行结果](runtime/summary.json)、[逐步操作与截图](runtime/runtime.json)、[日志核对](runtime/log-review.json)、[两渔场视频状态](runtime/video-playback.json)。

## 删除的 DisplayKey

- `DK_FishingGame_AminaFishingVideo`
- `DK_FishingGame_AminaHookedV2Video`
- `DK_FishingGame_AminaIdleV2Video`
- `DK_FishingGame_AminaIdleVideo`
- `DK_FishingGame_AminaIndigoHookedV4Video`
- `DK_FishingGame_AminaIndigoIdleV4Video`
- `DK_FishingGame_AminaIndigoPosterV4`
- `DK_FishingGame_AminaIndigoReelLoopV4Video`
- `DK_FishingGame_AminaReelLoopV2Video`
- `DK_FishingGame_FishingVideo`
- `DK_FishingGame_P2_151104154`
- `DK_FishingGame_P2_151104156`
- `DK_FishingGame_P2_151104157`

## 来源提交

- `3203978b7f8` X3NEW-修正合并后钓鱼活动协议字段号冲突
- `0fe350ff300` X3NEW-钓鱼活动X3界面统一与收线分层美术接入
- `2e5019237c5` X3NEW-钓鱼活动1.0点评修正与图鉴通用遮罩
- `9205b67fdbd` X3NEW-钓鱼海域视频入库与微动海面切换
- `d43563d0277` X3NEW-钓鱼活动X3界面批次落地与1.0归档
- `e8f88b62477` X3NEW-钓鱼大师V2视频拆分中鱼与收线循环
- `0505722ea31` X3NEW-钓鱼主界面控制台换图与布局调整
- `713e66e82f6` X3NEW-钓鱼活动改用阿米娜双视频表现
- `f2196683bce` X3NEW-钓鱼活动接入X3通用信息与顶部资源栏
- `dba01434a9b` X3NEW-钓鱼活动竖屏UI与X3风格调整进度快照
- `2cb7b3e4423` X3NEW-P2钓鱼联调修复：日任务跨日重置、主界面礼包入口与战令旧快照
- `76efbbff5e3` X3NEW-P2钓鱼迁移联调修复：正常活动入口、任务战令、图鉴订单与音效接入
- `19e3905c9fe` X3NEW-P2钓鱼小游戏差距修复：鱼竿礼包顺序解锁 + BtnShop 误绑 + 跨表引用导出阻塞
- `611689ce4ed` X3NEW-P2钓鱼小游戏完整迁移至X3：独立FishingGame域（客户端+服务端+配置表）

## 逐项删除清单

每个资源均同时删除 `.meta`。完整字节数、哈希及初始提交见 [deleted-resources.json](deleted-resources.json)。

| 资源路径 | KiB | 新增提交 |
|---|---:|---|
| `client/Assets/Res/FishingGame/Dependencies/P2/MiniGames/Public/Res/Atlas/Collection/CollectionWhiteRound.png` | 1.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/MiniGames/RougueCastle/Res/Sprite/CollectionWhiteRound.png` | 1.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/MiniGames/RougueCastle/Res/Sprite/discountTimeCircle.png` | 4.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/MiniGames/RougueCastle/Res/Texture/CollectionWhiteRound.png` | 1.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/Common/Fonts/SFArabicRounded-Regular.ttf` | 249.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Animation/UiarmFrameManualView.anim` | 3.7 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Atlas/CollectionBp/SXBP_banner2.png` | 31.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Atlas/CollectionBp/SXBP_gou.png` | 3.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Atlas/Hud/BubbleQueue.png` | 2.9 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Atlas/Public/Partnew/CommonBg 1.png` | 5.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Atlas/Public/Partnew/CommonBg.png` | 2.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Atlas/Public/Partnew/CommonBg3.png` | 2.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Atlas/Public/Partnew/CommonFrameBg2.png` | 1.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Atlas/Public/Partnew/CommonWhiteRound3.png` | 0.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Atlas/Public/Partnew/IconArrow2.png` | 0.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Atlas/Public/Partnew/IconCloseSmall.png` | 2.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Atlas/Public/Partnew/MiniButtonGreen.png` | 2.5 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Atlas/Public/Partnew/PopupWhiteBG.png` | 2.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Atlas/Public/Partnew/PopupWhiteTitleBG.png` | 1.9 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Material/UIWater.mat` | 3.9 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/BgGoldTitle.png` | 26.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/Cooking/CookingBp/Bp_banner01.png` | 122.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/Cooking/CookingBp/Bp_banner02.png` | 206.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/Cooking/CookingBp/Bp_bg01.png` | 17.5 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/Cooking/CookingBp/Bp_bg02.png` | 270.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/Cooking/CookingBp/Bp_bg04.png` | 3.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/Cooking/CookingBp/Bp_bg04.png.meta.png` | 58.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/Cooking/CookingBp/Bp_bg05.png` | 2.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/Cooking/CookingBp/Bp_btn01.png` | 49.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/Cooking/CookingBp/Bp_btn02.png` | 48.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/Cooking/CookingBp/Bp_icon_light.png` | 11.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/Cooking/CookingBp/Bp_icon_none.png` | 4.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/Cooking/CookingBp/Bp_iconfill.png` | 12.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/Cooking/CookingBp/bP_ROLE.png` | 718.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/Cooking/Icon_Add.png` | 3.5 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/Cooking/LMSY_banner21.png` | 1.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/Easterturntable/DFW_banner1.png` | 7.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Activity/GachaNew/7YGACHA_frame1.png` | 1.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/ActivityNewSever/Bg_Biaoti.png` | 12.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/FriendIntimacy/Img_Biaoti.png` | 56.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/MetroMiniGame/ADicon.png` | 1.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/MetroMiniGame/ADicon2.png` | 7.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/Other/Icon_AD.png` | 30.7 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/SoldierArms/Btn_Around.png` | 5.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/SoldierArms/SkillRectBlue.png` | 1.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Dependencies/P2/Res/UI/Sprite/TakeoverFight/MonkeyTakeoverFightRankMark4.png` | 2.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Material/Special/Glow_068_Ss_1a_UI.mat` | 4.7 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Material/Special/Ring_152_Mask_066_Vein_259_1b_UI.mat` | 4.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Material/Special/Trail_155_Mask_009_1a_UI.mat` | 5.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Material/Special/Trail_155_Mask_009_2a_UI.mat` | 5.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Material/Special/Trail_5040_kd_Vein_8018_1a_UI_kd.mat` | 4.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Material/Special/Trail_5040_kd_Vein_8018_2a_UI_kd.mat` | 4.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Material/Special/Water_011_3a_UI.mat` | 3.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Material/Special/Water_019_1a_Ys_UI_1a_kd.mat` | 4.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Material/Special/Water_021_1b_UI.mat` | 4.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Material/Special/Water_023_Water_5003_kd_Noise_259_1b_UI_kd.mat` | 5.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Material/Special/Water_029_ykn_2a_UI_kd.mat` | 4.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Material/Special/Water_029_ykn_Vien_321_Vien_8806_1a_UI_kd.mat` | 4.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Material/Special/Water_5006_kdMask_009_2a_UI_kd.mat` | 5.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Material/Special/Water_803_Mask_009_1a_UI.mat` | 5.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Material/Special/Water_813_rjn_1b_UI.mat` | 4.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Material/Special/Water_814_rjn_1b_UI.mat` | 4.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Material/Special/Water_824_rjn_mask_062_Vein_259_1a_UI.mat` | 4.7 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Mesh/Fxm_Plane_Dyg_001.FBX` | 40.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Mesh/Fxm_Plane_Yuanhuan007.FBX` | 22.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Mesh/Fxm_huan_04_rjn.FBX` | 40.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Mesh/Fxm_huan_05_rjn.FBX` | 27.7 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Mesh/Fxm_huan_06_rjn.FBX` | 16.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Mesh/Fxm_shangguang_001.FBX` | 15.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Prefab/UI/Fx_Ui_FishingGame_Jiangchi.prefab` | 695.7 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Prefab/UI/Fx_Ui_FishingGame_Shuibowen.prefab` | 348.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Prefab/UI/Fx_Ui_FishingGame_Tiganshuihua.prefab` | 930.5 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Prefab/UI/Fx_Ui_FishingGame_Waterln.prefab` | 1978.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Textures/mask/mask_062.tga` | 256.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Textures/trail/Trail_155.png` | 240.7 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Textures/trail/Trail_5040_kd.png` | 48.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Textures/vein/Vein_101.tga` | 256.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Textures/vein/Vein_8806.png` | 36.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Textures/water/Noise_4004_Ys.png` | 33.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Textures/water/Water_021.png` | 14.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Textures/water/Water_023.png` | 32.9 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Textures/water/Water_029_ykn.png` | 48.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Textures/water/Water_5003_kd.png` | 55.5 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Textures/water/Water_5006_kd.png` | 12.9 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Textures/water/Water_803.png` | 13.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Textures/water/Water_813_rjn.png` | 4.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Textures/water/Water_814_rjn.png` | 38.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Effect/Textures/water/Water_824_rjn.png` | 40.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Gameplay/Animation/Hardy_diaoyu@pull.FBX` | 1107.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Shader/FTE/FlipVertical.shader` | 4.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/Shader/UI/WaterDistortion_Simple.shader` | 3.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Animation/1570fishinggame.anim` | 8.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Animation/BubbleFly.anim` | 8.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Animation/ControlDeck20261015/UIActivityFishGame_Content_ec13891b.anim` | 14.7 | `0505722ea31` |
| `client/Assets/Res/FishingGame/UI/Animation/Feedback20261019Round17/UIActivityFishGame_Content_131597e0.anim` | 14.7 | `0fe350ff300` |
| `client/Assets/Res/FishingGame/UI/Animation/FishFly.anim` | 29.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Animation/FishFly2.anim` | 32.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Animation/FishingshopPkg.anim` | 1.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Animation/Portrait20261014/UIActivityFishGame_Content_02ace4ff.anim` | 14.7 | `dba01434a9b` |
| `client/Assets/Res/FishingGame/UI/Animation/Portrait20261014/UIFishingShop_Emoji_3bee865b.anim` | 8.7 | `dba01434a9b` |
| `client/Assets/Res/FishingGame/UI/Animation/Portrait20261014/UIFishingShop_item_466f3843.anim` | 32.1 | `dba01434a9b` |
| `client/Assets/Res/FishingGame/UI/Animation/Portrait20261014/UIFishingShop_item_f2f0d0e1.anim` | 29.0 | `dba01434a9b` |
| `client/Assets/Res/FishingGame/UI/Animation/Portrait20261014/UiFishingAtlas_Book_8d844099.anim` | 16.5 | `dba01434a9b` |
| `client/Assets/Res/FishingGame/UI/Animation/Portrait20261014/UiFishingAtlas_Card_c69d3e32.anim` | 136.2 | `dba01434a9b` |
| `client/Assets/Res/FishingGame/UI/Animation/Refined20261015/UIActivityFishGame_Content_906391e2.anim` | 14.7 | `dba01434a9b` |
| `client/Assets/Res/FishingGame/UI/Animation/Refined20261015/UIActivityFishGame_Content_e657ca3a.anim` | 14.7 | `dba01434a9b` |
| `client/Assets/Res/FishingGame/UI/Animation/Rich20261014/UIActivityFishGame_Content_82349fa2.anim` | 14.7 | `dba01434a9b` |
| `client/Assets/Res/FishingGame/UI/Animation/Rich20261014/UIFishingShop_Emoji_676310fc.anim` | 8.7 | `dba01434a9b` |
| `client/Assets/Res/FishingGame/UI/Animation/UiFishingAtlasCardShow.anim` | 6.5 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Animation/UiFishingAtlasCardSwitch.anim` | 136.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Animation/UiFishingAtlasMainShow.anim` | 16.5 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Animation/X3Layout20261014/FishingBtnMove.anim` | 14.7 | `76efbbff5e3` |
| `client/Assets/Res/FishingGame/UI/Sprite/11.png` | 32.5 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/151104062.png` | 46.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/151104063.png` | 26.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/151105558.png` | 89.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/AminaIndigo20261016/AminaIndigoPosterV4.jpg` | 340.4 | `2e5019237c5` |
| `client/Assets/Res/FishingGame/UI/Sprite/AtlasBookBg.png` | 2304.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/Background.png` | 2455.9 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/Background.tga` | 17961.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/Bg1.png` | 14.9 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/Bg2.png` | 1701.7 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/Bg3.png` | 2469.7 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/BlueBtn.png` | 28.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/BlueSmallBtn.png` | 19.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/BotPaper.png` | 16.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/Box.png` | 189.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/ChampionGuideBanner.png` | 235.7 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/ClamFrame.png` | 1685.5 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/ConchBanner.png` | 3274.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/ExchangeShopIcon.png` | 227.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FIshBasket.png` | 65.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FillBgMask.png` | 2.7 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/Fillbg.png` | 17.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishAtlasBookIn.png` | 203.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishAtlasBookIn2.png` | 1205.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishAtlasBookOut.png` | 434.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishAtlasTabSelected.png` | 6.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishBlueCard.png` | 5.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishBowlBoard.png` | 4013.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishCheest2.png` | 81.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishChest1.png` | 87.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishChest3.png` | 75.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishLine.png` | 24.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishProgressBg.png` | 9.5 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishRedCard.png` | 5.5 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishYellowCard.png` | 5.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBp_banner1.png` | 1024.9 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBp_banner2.png` | 18725.9 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBp_banner4.png` | 1.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBp_banner5.png` | 1.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBp_banner6.png` | 138.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBp_banner7.png` | 0.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBp_bg0.png` | 1710.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBp_bg1.png` | 1078.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBp_chosing.png` | 23.9 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBp_icon.png` | 288.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBp_level1.png` | 11.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBp_level2.png` | 32.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBp_line.png` | 4.1 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBp_shang.png` | 0.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBp_tap1.png` | 0.9 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBp_tap2.png` | 0.7 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBp_xia.png` | 0.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBtn2.png` | 221.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingBtn3.png` | 286.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingGuide.png` | 186.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingRod/fishingRobgift_Icon1.png` | 92.9 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingRod/fishingRobgift_Icon2.png` | 91.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingRod/fishingRobgift_Icon3.png` | 92.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingRod/fishingRobgift_Icon4.png` | 96.5 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FishingRod/fishingRobgift_Icon5.png` | 109.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/FrameBlue.jpg` | 188.9 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/GuideBook.png` | 216.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/IconFishAtlasBook.png` | 106.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/Item/15112561.png` | 18.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/Item/15112562.png` | 14.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/Item/15112563.png` | 19.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/Item/15112564.png` | 20.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/Item/15115983.png` | 17.9 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/PinkTab.png` | 5.7 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/PopBg.png` | 2.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/ProgressBg.png` | 37.7 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/SeaBubble.png` | 87.6 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/ShopBg1.png` | 2749.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/ShopBg2.png` | 5137.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/ShopGuideBanner.png` | 285.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/Tab1.png` | 42.0 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/Tab2.png` | 40.9 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/TabBlue.png` | 16.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/TabGold.png` | 17.3 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/bg4.png` | 12.8 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/bgwhite.png` | 14.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/fillbg2.png` | 26.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/fishingRobgift_bg1.png` | 937.4 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/fishingRobgift_bg2.png` | 955.2 | `611689ce4ed` |
| `client/Assets/Res/FishingGame/UI/Sprite/角色.png` | 268.3 | `611689ce4ed` |
| `client/Assets/Res/UI/Prefab/FishingGame/SourceFragments/Module/21201569.prefab` | 651.6 | `611689ce4ed` |
| `client/Assets/Res/UI/Prefab/FishingGame/SourceFragments/Standalone/21127700.prefab` | 38.4 | `611689ce4ed` |
| `client/Assets/Res/UI/Prefab/FishingGame/SourceFragments/Standalone/21127701.prefab` | 649.6 | `611689ce4ed` |
| `client/Assets/Res/UI/Spirits/FishingFeedback20261015/record/img_fishing_record_delta.png` | 147.0 | `d43563d0277` |
| `client/Assets/Res/Video/VideoRes/FishingGame/AminaFishing.mp4` | 717.0 | `713e66e82f6` |
| `client/Assets/Res/Video/VideoRes/FishingGame/AminaHookedV2.mp4` | 639.8 | `e8f88b62477` |
| `client/Assets/Res/Video/VideoRes/FishingGame/AminaIdle.mp4` | 1034.1 | `713e66e82f6` |
| `client/Assets/Res/Video/VideoRes/FishingGame/AminaIdleV2.mp4` | 1266.0 | `e8f88b62477` |
| `client/Assets/Res/Video/VideoRes/FishingGame/AminaIndigoHookedV4.mp4` | 707.7 | `2e5019237c5` |
| `client/Assets/Res/Video/VideoRes/FishingGame/AminaIndigoIdleV4.mp4` | 2715.8 | `2e5019237c5` |
| `client/Assets/Res/Video/VideoRes/FishingGame/AminaIndigoReelLoopV4.mp4` | 665.3 | `2e5019237c5` |
| `client/Assets/Res/Video/VideoRes/FishingGame/AminaReelLoopV2.mp4` | 602.2 | `e8f88b62477` |
| `client/Assets/Res/Video/VideoRes/FishingGame/FishingVideo.mp4` | 4437.5 | `611689ce4ed` |

## 后续：P2 水面特效已找回，禁止再按「未引用」清理（2026-11-05）

- 本次清理删掉的 P2 原版 4 个水面特效 `Fx_Ui_FishingGame_Shuibowen / Waterln / Tiganshuihua / Jiangchi`，用户要求恢复。
- 11-05 已从 `07091bf9009^` 按原 GUID 找回 33 个文件，放在归位后的标准目录：
  - `Res/Effect/Prefabs/UI/FishingGame/`
  - `Res/Effect/FishingGame/Material|Mesh|Textures/`
- 另有 11 个依赖当时只是挪了位置、GUID 现在仍在，没有重复找回。
- 现在的消费方：
  - 代码：`client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.SurfEffect.cs`，通过 `DisplayKeyConfig.DK_Fx_Ui_FishingGame_*` 加载；
  - DK 登记：`Display_Effect`（exportCode 1）、`Path_Effect`。
- 这属于业务引用。下次清理钓鱼资源时，这 4 个 prefab 及其材质、网格、贴图要列入保留根，不得删除。
