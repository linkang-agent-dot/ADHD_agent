---
name: project-x3-supreme-skin-share
description: X3 至尊皮肤获得界面分享功能——代码已完成待 prefab 搭节点，含节点契约与形态决策
metadata:
  type: project
---

# X3 至尊皮肤获得界面「分享」（2026-09-15）

需求源头：制作人看竞品（恋与深空类）卡面获取界面 —— 视频 + 「至尊-XXXX」标题 + 右下分享按钮，
"分享就是获取截图直接发聊天框"。

## 三块的实际状态
1. **视频展示 = 白送，零改动**。`UIGetHeroShow.cs:118` → `UIHelper.ShowHeroSpine` → `ApplyHeroRoleDisplay`，
   优先级 **DK_Spine > DK_Video > DK_Fullbody**。至尊皮肤只要 `DK_Spine` 留空 + `DK_Video` 填 `xxx_sbs.mp4`，
   获得界面现在就是视频（先例=足球宝贝 104001，见 [[project_x3_hero_skin_video]]）。👤 2026-09-15 确认「SBS 有了，OK」。
2. **「至尊-XXXX」铭牌 = 本次未做**（用户明确只要分享）。数据是现成的：`Hero__HeroSkin` 没有品质字段，
   品质靠 `CollectTxt`(典藏标签) + `DK_CollectIcon` + `DK_SkinListFrame` 三列表达；
   prefab 里 `Root/Hero/Top/Personal/txt_Quality` 节点也早就在，只是 `RefreshSkinView()` 没渲染它。想补=几行。
3. **分享 = 本次做的**，见下。

## 🔑 形态决策：分享卡片，不是截图（👤 已拍板）
字面的「截图发聊天框」做不了：聊天只能发预置表情（`FileChatType` 只有 `Gif`，还得走 `CEmoticons` 配置 ID），
**没有任意图片的上传/图床/CDN/审核链路**，真做是另一个量级（服务端存储 + UGC 审核 + 流量）。
⇒ 改为只传 `playerId + skinCfgID`，接收端用本地配置 + DK 资源重建卡面，点一下跳 `UIHeroSkinPreview`
（那边走 ApplyHeroRoleDisplay，**能直接放动态视频**）。零带宽、零审核风险，表现力强于静态截图。

## 已落地（client `dev_festival`，✅ 双端 dotnet 编译 0 错误，⏳ 未提交）
`ChatShareType.HeroSkin = 18`，四改点全齐（手册见 [[reference_x3_chat_share_playbook]]）：
- `social.proto` +9：枚举 18 / `ChatShareHeroSkinInfo{playerId, skinCfgID, message}` / `ChatShareInfo.heroSkinInfo = 18`
- 生成产物：`Protos/social.cs` +152、`msgid.def` +1、`VersionControl.cs` **MESSAGE_VERSION 2622→2623**（⇒ 双端一起出包）
- `UIHelper.Chat.cs` +42：`ShareHeroSkinToChat(int skinCfgID, string message = null)`
- `UIGetHeroShow.cs` +36：`RefreshShareBtn()`，只在皮肤分支（`RefreshSkinView`）挂，英雄获得不出分享
- `UIShareHeroSkinUnit.cs` 新建 174 行 + `UIChatMessageUnit.cs` 注册
- `SocialEx.cs` +29：`Content`/`Title` 两个 switch + `GetHeroSkinShareDesc()`（会话列表显示「至尊·猩红弥散」）
- **零新增 i18n key**：档位标签复用 `CollectTxt`，皮肤名复用 `CHeroSkin.Name`，
  CollectTxt 为空时回落 `Text_BattlePass_Pack_Title`（`UIHelper.GetHeroSkinTierLabel` 既有逻辑）

## ⏳ 剩下的：prefab 节点（人手在 Unity 搭，代码已兜住缺节点的情况）
代码全部用 `UIHelper.GetChild` runtime 取节点，**prefab 没搭之前代码也能合、不崩、只是不出现**。

**A. `UIGetHeroShow.prefab` —— 分享按钮**
- 路径 `Root/Hero/BtnShare`
- ☠ **必须挂在 `Root/Hero` 下，不能放进 `Root/BackGround`** —— 背景节点上挂着关窗点击（`OnBtnBackGroundTrigger`），
  放进去会点一下就把界面关了。

**B. `UIChatMessageUnit.prefab` —— 气泡容器**
- 路径 `Root/contentTypes/coordShareHeroSkin`（和现有 `coordShareWishCard` / `coordShareMeteorWarMine` 同级，可直接复制改）

**C. 气泡内部节点契约**（缺任一节点只是那块不显示，不报错）
| 节点路径 | 组件 | 内容 |
|---|---|---|
| `Share/Coordinate/Coord` | TFWText | 档位标签「至尊」，至尊档自动套至尊字效 |
| `Share/ContCard/SkinCard` | TFWImage | 皮肤英雄卡 `DK_HeroCard`(306×418)，空则回落 `DK_Fullbody` |
| `Share/ContCard/Frame` | TFWImage | 卡片边框 `DK_SkinListFrame`，配置空则隐藏 |
| `Share/ContCard/CollectIcon` | TFWImage | 典藏图标 `DK_CollectIcon`，配置空则隐藏 |
| `Share/ContCard/SkinName` | TFWText | 皮肤名（TFWText 自带本地化） |
| `Share/ContBtn/BtnView` | GameObject | 「查看」按钮 → 跳皮肤预览（**按钮上的文字要配 i18n**，这是唯一需要新文案的地方） |
| `emojiText` + `emojiText/cont_text/lab` | TFWRichText | 附带留言，当前无留言入口恒隐藏 |

## 口径一致性（改一处要三处一起改）
**至尊判定 = `CHeroSkin.AdvanceFromSkinID > 0`**（进阶获得的皮肤），三处同口径：
`UIHeroName.RefreshSkinTierTextStyle` / `UIShareHeroSkinUnit.Refresh` / `SocialEx.GetHeroSkinShareDesc`。

## 🔀 2026-09-15 下午转向：制作人要「做一个特殊视频」，分享功能暂搁
👤 原话「算了还是得做一个特殊视频，你可以参考一下那个海妖的界面」→ 重心从分享转到**获得界面的视频表现**。
分享代码保持现状（编译通过、未提交、缺 prefab 节点），不作废。

**界面已研究透，规格全部实测**（完整版进了 `KB\方法论\活动程序开发\X3客户端GUI知识.md`
的「控件模式：英雄立绘/视频展示槽」一节，**别在这里重复维护**）。三条结论：
1. 立绘槽 **1024×1536 = 2:3**，获得/皮肤预览/英雄预览**三个界面完全一致**，一份素材三处复用。
2. 视频走 `ScaleMode.ScaleToFit`（`EffectDisplay.cs:448`）——**不会拉变形**，比例不符就留空。
   现役足球宝贝 720×1280(9:16) 进这个槽，左右各空 80px。2:3 的 SBS 成品 = **2048×1536**。
3. 海妖 333 个视频 / 245MB **全走 DownloadVideo 不进包**；主力规格 1620×1080（单边 810×1080=3:4）。

### 🔴 待你拍板的岔路（已抛给制作人，未回）
参考图那种「人物+玫瑰花背景铺满全屏」是**整屏不透明视频**，而现槽吃的是**抠好的透明立绘**（背景由 UI 出）：

| | A. 透明立绘（沿用现槽） | B. 整屏带景（=参考图） |
|---|---|---|
| 素材 | SBS 2048×1536（单边 2:3） | 不透明 1080×1920（9:16） |
| 改动 | **代码零改动**，配 DK 即可 | 要在 `Root/BackGround` 层加全屏视频节点 |
| 复用 | 三界面通吃 | 只能用在获得界面 |
| 包体 | 小 | 大 |

**猜是 B**（参考图的玫瑰花背景明显是视频的一部分），若确认是 B，工作量与分享功能不是一个量级，
且要同时决定**进包还是走 DownloadVideo**（判据=这类视频会不会按期持续新增，会就从第一条起走下载）。

---

# 2026-09-16 · 转向做 CG + ⚠️改动被冲事故

## 已拍板的方案（制作人定）
获得皮肤链路 = **先播获取 CG → 黑幕转场 → 现有 SBS 确认界面（界面本身不动）**。另在**福箱页**加一个按钮播宣传 CG。

| | 宣传 CG | 获取 CG |
|---|---|---|
| 位置 | 福箱页按钮（给**未拥有**玩家看，转化） | 获得瞬间自动播（仪式感） |
| 时长 | 10s：氛围起→出场→细节特写→**大场景定格** | 3-5s：带背景的形象展示，微动即可 |
| 尺寸 | **1080×1920（9:16）** | 同左 |
| 适配 | **ScaleToFit**，播放器补黑边；素材只做一个标准尺寸，16:9~20:9 全机型不裁 | 同左 |
| 可跳过 | 是 | 是（👤 定） |
| 范围 | 只至尊档（`AdvanceFromSkinID>0`） | 同左 |

☠ **别照抄海妖的适配**：海妖那批 CG 走的是默认 `ScaleAndCrop`（填满裁切，长屏边缘被吃掉），
本案要的是竞品那种「标准尺寸 + 播放器黑边」= `ScaleToFit`。两者不是一个口径。
- 美需脚本（已交制作人过稿）：`KB\产出-本地化与美术\X3_至尊皮肤CG_美需脚本_20260916.md`
- 现役两款至尊皮：`101402 盛宴礼服·柳柳·至尊`(liuliu_skin02) / `104303 鎏金纪年·凌霜·至尊`(frost_skin03)

## 🔴 事故：主仓 tracked 改动被 checkout 冲掉（2026-09-16 10:34 发现）
在 `C:\x3-project` 主仓直接改，**没开 worktree**。作业期间别人/别的会话跑了 checkout 类操作：
**untracked 新文件全活，tracked 文件的改动全被还原**（这是判别指纹）。今天 10:24 zhouyaoxu 的 merge
本身没碰我的文件，是之后另一次操作干的。⇒ [[workflow_x3_multiagent_worktree]] 那条早写了要用 worktree，我没执行。

### 存活（在主仓工作区，仍未提交、仍有风险）
- `UI/Hero/HeroSkinCGPlayer.cs`（新建 185 行）—— CG 取路径 + 播放编排，静态类
- `Entity/Player/Hero/HeroMeta.Skin.cs` —— 获得侧接线
- `UI/Actv/UIActvCraftingFrostPreview.cs` —— 福箱页按钮
- 备份：`scratchpad/cg_backup_1034/`（两个 .cs 全文 + 一份 patch）

### ❌ 需重做的四处（内容记全了，照着做约 15 分钟）
1. **`UI/Tools/UIHelper.Mecha.cs`** —— `PlayMechaDungeonFullScreenVideo` 加可选参数
   `UnityEngine.ScaleMode scaleMode = UnityEngine.ScaleMode.ScaleAndCrop`（默认值必须保持 ScaleAndCrop，
   否则改掉海妖现有行为），私有 `DoPlayMechaDungeonFullScreenVideo` 同步加参数，两处转调透传，
   最后落到 `VideoPlayerData.m_ScaleMode`（`RVideoPlayer.WrapForFullScreen` 本来就透传这个字段）。
   ⚠️ 用**全限定名** `UnityEngine.ScaleMode` —— 同项目 `UIHelper.DateMemory.cs` 也这么写，
   单编接不住 CS0104 命名空间二义。
2. **`TFWConfig/Protobuf/social.proto`** —— 分享功能三处：`ChatShareType` 加 `HeroSkin = 18`；
   新 message `ChatShareHeroSkinInfo { int64 playerId=1; int32 skinCfgID=2; string message=3; }`；
   `ChatShareInfo` 加 `ChatShareHeroSkinInfo heroSkinInfo = 18`。
   ☠ message 上方注释**只能写一行**（protogen 只吃第一行，后续行裸贴成非法 C#）。
   改完 `cd server/Tools/ProtogenCli && dotnet run` 重新生成。
3. **`UI/Tools/UIHelper.Chat.cs`** —— 加 `ShareHeroSkinToChat(int skinCfgID, string message = null)`
   （仿 `ShareWishCardToChat`），文件头补 `using TFW;`（`D.I` 在 TFW）。
4. **`CSShared/Common/ProtosExtension/SocialEx.cs`** —— `ChatShareInfo` 的 **两个** switch
   （`Content` 和 `Title`）各加 `case ChatShareType.HeroSkin` + 新方法 `GetHeroSkinShareDesc()`。

完整做法见 [[reference_x3_chat_share_playbook]]（分享四改点）。

### 下次开工先做
**开 worktree**，别再在 `C:\x3-project` 主仓直接改 —— 见 [[workflow_x3_multiagent_worktree]]。

## 📍 2026-09-24 现状核对（接万圣阿迪娜时查的）
- ✅ 代码已提交 `ef4da283a61`（09-18），dev / dev_festival / dev_festival_10 / qa / master 五条分支都有：分享卡片 + 获取 CG 接线（`HeroMeta.Skin.cs:158`）+ 福箱宣传 CG 按钮（`UIActvCraftingFrostPreview.cs`）。
- ❌ **一支 CG 都没进仓**：`client/Assets/Res/Video/DownloadVideo/HeroSkinCG/` 在五条分支上都不存在 ⇒ 柳柳/凌霜/阿迪娜的获取和宣传 CG 目前都是「没配→直接跳过」，这条链从没在真机跑过。
- ❌ **福箱按钮节点没搭**：`UIActvCrafting.prefab` 里只有 `FeatureEntries`，没有 `BtnPlayCG` ⇒ 就算有 CG，按钮也不会出现。
- 加一款至尊皮要改 3 处硬编码：`HeroSkinCGPlayer.SkinCGPrefixes`、`UIActvCraftingFrostPreview` 的套装徽章 switch（缺映射时徽章不刷新，会残留上一期的图）、Frame 显隐判断。
- ☠ DownloadVideo 是 OnDemand 池：新文件要等该环境的远端 ondemand 清单版本 ≥ 包版本才下得到（见 [[reference_x3_bundle_name_null_white_image]] C 类）。
- ✅ 2026-09-24 阿迪娜 102204 两支 CG 已入仓（分支 `feature/halloween-luckybox-adina-20260924` 提交 `ec789611444`，未 push）：`HeroSkinCG/adina_skin04_{obtain,promo}.mp4` 1080×1920；**这是 HeroSkinCG 目录第一批真文件**，柳柳/凌霜仍无。福箱徽章缺映射改回落 DKHeadIcon。按钮节点 BtnPlayCG 仍未搭。

## 🔊 2026-10-16 CG 声音现状（用户提「至尊 CG 先补声音」时查的）
- 播放侧**已支持放声**：`PlayMechaDungeonFullScreenVideo` 走 `m_Mute=false`，跟随玩家音乐开关、播放期间自动暂停 BGM ⇒ 补声音=只换 mp4 音轨，**代码零改动**。
- df 上 4 支（adina_skin04 / nightrose_skin03 的 obtain+promo）**已带音轨且有实声**（全程无静音段，应是 seedance 生成自带的音），但**从没被审过**，KB 无任何记录；响度不齐：平均 -14 dB（夜玫瑰 promo）~ -27 dB（两支 obtain）。
- 柳柳 101402 / 凌霜 104303 的 CG 仍未进仓。
- 俱乐部互动视频（含至尊互动三层 SBS）规范是无音轨，互动代码不播任何语音（只弹文字气泡）。
- ✅10-16 宣传 CG 两支已拉到 -20 LUFS（基线=海妖地牢放声视频实测中位），产物在 `KB\产出-本地化与美术\X3\至尊CG声音优化_20261016\`，⏳未落库、内容未试听；工具 `x3_video_loudnorm.py`。
- 🔀10-16 已提 MR !3824 → qa（分支 feature/supreme-cg-promo-loudness-20261016，提交 f126d7407b1，can_be_merged），用户定「后续跟车」；worktree `C:\x3-wt-cgloud`（稀疏检出，合后可删）。⏳获取 CG 两支约 -25 LUFS 未处理；⏳dev_festival 同名文件仍是旧音轨。
- 🔀10-16 同改动另提 MR !3825 → master（分支 feature/supreme-cg-promo-loudness-master-20261016，从 origin/master 拉 + cherry-pick，提交 0e5ad3ca803，can_be_merged）；用户问过人后定可以进 master。qa 比 master 超前 8 提交⇒不能直接把 qa 分支改投 master。
