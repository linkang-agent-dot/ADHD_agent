本MR集中待合补丁，用户仅需审合master !5501与dev !5490。本轮源tip`2eac433d036b07357e0ce319b1b393d5ef7504b3`。

- 集卡册跳转：UIActvMainPanel.OnClickActivityTab的IsDirectWindowTab入口增加mAutoSwitchingTab时return及注释，6行新增、0删除；无整文件同步，保留本分支手动集卡册/钓鱼直达及既有改动。
- 私密皮图标：ActvOnline 100657.ActvIcon、ItemObtain 101920.ObtainIcon由DK_img_Activity_bf_icon_3改DK_img_Activity_bf_icon_1。master保持ad原2格修复不变；dev补同样2格，仅字段级修改，不覆盖整行其它值。
- **不含鉴赏证预览修复**：dev/master仍是CertPreview四项原型常量，按指令未动。df !5505已合入，merge eceb5af40c54d525e39d7f24aa11fb78568f0341，包含df跳转与配置预览。

验证：本轮离线编译exit0/0错，7601源/343引用，日志`D:\X3Export\bf-patch-bundle-dev-20261112\client_build\client_compile.log`，命令`C:\Python314\python.exe C:\ADHD_agent\KB\方法论\tools\x3_client_offline_compile.py --root D:\x3p-wt-bf-df-sync-dev-20261112 --out D:\X3Export\bf-patch-bundle-dev-20261112\client_build`，cwd`D:\x3p-wt-bf-df-sync-dev-20261112`。guard编译SHA`ee10da830870f43940469996d2bfcd6d7ec0066f8007ec9ff583842373cf57d7`与提交一致。原代码去掉guard新增块等于本轮修改前源文件。只读merge-tree对最新origin/dev exit0，正常钩子提交推送，未绕过检查。

已真3-way合入最新dev，merge parents `beec48f58fb3dbcabc9629fa1271c9d9d77e1eec` / `e3ebec10c4d5c311b0d259f0b62825835a1ded02`；全TSV三方双向审计0丢行/0单边值损失。原30表固定源迁移证据保留，本轮另存两格字节审计。本人WT完整ExportTable exit0，命令`C:\Python314\python.exe C:\ADHD_agent\KB\产出-数据分析\X3_万圣_分R投放偏好_20261111\run_daily_recharge_dev_export.py D:\X3Export\bf-patch-bundle-dev-20261112\export D:\x3p-wt-bf-df-sync-dev-20261112`，cwd`D:\x3p-wt-bf-df-sync-dev-20261112\gdconfig\Tools\table_exporter`，日志`D:\X3Export\bf-patch-bundle-dev-20261112\export\ExportTable.log`。未触发Jenkins/jolt。

代码与编译已验，**实机未验、未自行合并/部署**；未取得共享Unity交接，不改主仓/换DLL。CS须随客户端DLC发布，配置部署与DLC配套。待实际走集卡册退出重开活动中心、手动两类直达及仅直达页签边界；不宣称GUI完成。重复跳转MR !5507在内容纳入本MR后关闭。

证据：C:/ADHD_agent/KB/产出-配置生成/X3_df合集提dev_master_20261112/补丁合并5501_5490/。

---

以下保留原功能范围/固定基线证据；当前tip和本轮门禁以以上汇报为准。

### 8501误删修正（本轮最终状态）

已逐字节恢复850101/850102/850103，来源origin/master `12f1c9e8d25`；原ID、兑换价格和限购不改。8501为挖孔108501/108502无人机补给站货架，不是钓鱼8502。由官方x3_row_sync_branch搬行；本轮净增3行、0删、0改已有行，去掉新增3行后整表字节与本轮改前完全相同。

按用户/leader本次定稿，采纳[ad兼容复核 note892465](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5483#note_892465)：仅8501必须补；8502换号、鱼竿/Catch按可接受取舍放行，Reward删组与ResourceMgr缺签名为误报。旧兼容评论中的8501缺失问题已由本tip修复，其余待定状态由这次定稿取代。未自行合并。

本轮tip：`beec48f58fb3dbcabc9629fa1271c9d9d77e1eec`。本人WT完整ExportTable exit0，日志`D:\X3Export\restore8501-dev-20261112-r1\ExportTable.log`，三成功签名齐；有效cwd `D:\x3p-wt-bf-df-sync-dev-20261112\gdconfig\Tools\table_exporter`。单表双向审计通过，原有行/其他字节全部保留，3行SHA与master原行一致；AO→Content8501→Item两层引用通过。

导表命令：`C:\Python314\python.exe C:\ADHD_agent\KB\产出-数据分析\X3_万圣_分R投放偏好_20261111\run_daily_recharge_dev_export.py D:\X3Export\restore8501-dev-20261112-r1 D:\x3p-wt-bf-df-sync-dev-20261112`。

MESSAGE_VERSION=2671保持，未重复升号；dev/master合集已有的官方协议补丁随最终MR保留。本轮未动CS/资源，沿用前轮同字节源码的离线编译0错和协议全生成证据；不重跑30表全量审计。最终配置导表本轮已分别重跑。QTE真包/进包、边框和实机待验项继续保留。

证据：`C:/ADHD_agent/KB/产出-配置生成/X3_df合集提dev_master_20261112/restore8501/`。

---

将df已合的黑五功能集中同步到dev，保留目标分支已有修复；由用户或zhangli合并，本窗口不合并、不部署。

替代 !5443/!5456/!5467/!5472；旧4单由leader关闭，本窗口不操作。

## 源MR与范围

| df源MR | 内容 | df合并提交 |
|---|---|---|
| !5194 | Draft: X3NEW-0 钓鱼大师：找回 P2 原版 4 个水面特效并接回 | `f6c7136e730e` |
| !5441 | X3NEW-俱乐部互动边框：艾琳娜104703/星璃104404 回退原图，改为视频与首帧按皮肤内缩 | `e10b38bce069` |
| !5450 | X3NEW-俱乐部QTE 艾琳娜104703 时间轴文本 L1/L2/R1 多语言 | `cac993fa7948` |
| !5451 | X3NEW-3733 黑五限时抢购阶段奖：搭福箱式进度条（原临时版被页签条遮挡） | `892730d087aa` |
| !5465 | X3NEW-黑五皮肤阶梯礼包装饰视频 Q版→正常比例（黑天鹅907/秋林宁芙908） | `b8f66e3a4557` |
| !5350 | X3NEW-钓鱼 阿米娜「钓鱼大师」传说皮肤+纪念卡101（配置+资源+DK×14） | `1454e79a95b8` |
| !5327 | X3 钓鱼大师（3749）优化：鱼竿三档 + 一键全购、市集改目标鱼 + 鱼币即积分、入口精简到钓鱼活动组 | `f6c7136e730e` |
| !5471 | X3NEW-黑五大富翁四期背景重画棋盘面（格子贴合，同名替换4图）→ dev_festival | `dc286f520c89` |
| !5466 | X3NEW-节日每日累充同步并补齐罗盘老虎机白名单 | `a757240a1990` |
| !5478 | X3NEW-俱乐部互动QTE播放器 + 福箱「互动预览」（艾琳娜104703） | `0ec9b18a501f` |
| !5479 | X3NEW-俱乐部互动QTE：自然播完后淡完即释放声音并注销帧驱动 | `f5fbe3c97a9d` |

共11个源MR、10个独立合并提交；!5194与!5327共用合并提交，只搬一次。依赖满足!5441→!5478→!5479；源截止!5479 `f5fbe3c97a9`。

## 搬运与保护

- TSV使用官方x3_row_sync_branch逐业务键搬行，!5466按完整三方证据精确融合；无cherry-pick，无批量选边。
- !5466已有Item180200/Reward67130~67132不重复添加。复用任务表原空占位列TaskNameFormat，只给119/121/122/123增加每日格式；100653~656补8包；103912的中文源文及16语只删错误奖励句。标题不改，不加ItemRecycle或团购6包。
- ActivityMeta捐赠红点、StorageMeta.Item聊天背景券、Tools WebGL登记及目标新修复保留；客户端按源增量三方融合，DK/资源白名单保留双方增量，meta与LFS配套。
- 真3-way同步目标 `1f264e71bce88f3d994ddfd5476f80dc9cd62dba`，合并记录 `743acb4750e0cbebfdce19069d0d5a2907466125`（2父）；当前tip `beec48f58fb3dbcabc9629fa1271c9d9d77e1eec`，净变更287文件。
- !5327确实改变网络协议。已在各自WT物化官方ProtogenCli，官方完整再生成并逐文件比对通过、二次生成幂等；MESSAGE_VERSION 2670→2671，MESSAGE_FILE_MD5更新为9949029301858F5C0AB4D34FA560D82E。
- 不整文件覆盖源VersionControl：保留本目标MIN_SCRIPT_VERSION=7、TABLE_DATA_VERSION=115644。不带导表bytes/其他无关配置产物；CfgProtoTextEx.cs与官方导表结果逐字节一致。

## 验证

| 门禁 | 结果 |
|---|---|
| 本人dev WT完整本地ExportTable（补回3行后） | exit0；日志`D:\X3Export\restore8501-dev-20261112-r1\ExportTable.log` |
| 双向TSV审计 | 原30表搬运审计保留；本轮ActvExchange仅补3旧行，单表双向字节审计0丢行/0改原行；其余29表未变 |
| 本轮输入复核 | 仅ActvExchange补3行；其余TSV、导表器、CS和资源均未变 |
| 客户端编译（代码同字节，沿用前轮） | exit0，7599源/343引用，0错误；共307警告（305条CS＋UNT0006/RA1006各1），未逐条证明是否既有；日志`D:\X3Export\bf-df-sync-dev-20261112-final-protocol\client_build\client_compile.log` |
| GUID / LFS | 94GUID无三分支跨路径撞号；54对象共45811899字节，大小/SHA及物化回读通过 |
| 官方协议再生成 | 官方compare零差异，重跑幂等；正常提交钩子通过，无跳过 |
| 最终ref DK pre-build / 官方pre_push_check --dry-run | 均exit0；DK objPath/完整性blocking0，4个缺const告警保留 |

Export命令：`C:\Python314\python.exe C:\ADHD_agent\KB\产出-数据分析\X3_万圣_分R投放偏好_20261111\run_daily_recharge_dev_export.py D:\X3Export\restore8501-dev-20261112-r1 D:\x3p-wt-bf-df-sync-dev-20261112`；有效cwd `D:\x3p-wt-bf-df-sync-dev-20261112\gdconfig\Tools\table_exporter`。未触发Jenkins/jolt。

完整证据入口：C:\ADHD_agent\KB\产出-配置生成\X3_df合集提dev_master_20261112\README.md。

## 已知遗留与发布方式

- **!5478需打包负责人补核BundleConfig的`Res/Audio/HeroClubQte`进包登记并真打包。** 本次带原有收集器/Tools/BundleMark，不将Editor直读等同真包验收。
- **艾琳娜边框图留白不透明待df资源复核。** 本次按已合源搬运，不自行改美术。
- !5479已带入：自然播完、配乐淡出后释放音频节点并注销帧驱动；2个CS与固定df源逐字节一致。实际播放/领取/刷新状态未实机。
- !5327含非Hotfix DataModel/共享配置/协议，需完整服务端构建和相关进程部署重启，不能只发Hotfix；范围由发布owner确认。
- **协议2671须客户端与服务端配套发布。** 静态登录条件为公开版本且ENABLE_CHECK_MSG_VERSION开启时，不等消息版本回1001013；源码该开关默认false，线上实际开关未核，不能断言必拒旧版或必兼容。
- 客户端CS与资源配套交付，DLC/整包由发布owner结合基线判定；!5466每日任务名前缀仅Text热更不够。
- 离线客户端编译不代表服务器编译、Editor打包代码或实机验收；未占共享Unity、未部署，GUI runtime仍pending。
- 本次验收为已合源内容迁移及三门禁，不重算原源方案经济价值，不宣称全数值设计审查通过。

## 各源MR完整文件清单

已在目标相同的项幂等跳过，最终净清单见末尾。

<details><summary>!5194（163个源路径）</summary>

```text
AIDocs/fishing-game/resource-cleanup-20261020/README.md
client/Assets/Editor/Config/DisplayKey/Display_Effect.asset
client/Assets/Editor/Config/DisplayKey/Display_FishingGame.asset
client/Assets/Res/Config/DisplayKey/Path_Effect.asset
client/Assets/Res/Config/DisplayKey/Path_FishingGame.asset
client/Assets/Res/Config/Proto/ActvFishingGameRod.proto
client/Assets/Res/Effect/FishingGame/Material/Special/Glow_068_Ss_1a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Glow_068_Ss_1a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Ring_152_Mask_066_Vein_259_1b_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Ring_152_Mask_066_Vein_259_1b_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_155_Mask_009_1a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_155_Mask_009_1a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_155_Mask_009_2a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_155_Mask_009_2a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_5040_kd_Vein_8018_1a_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_5040_kd_Vein_8018_1a_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_5040_kd_Vein_8018_2a_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_5040_kd_Vein_8018_2a_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_011_3a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_011_3a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_019_1a_Ys_UI_1a_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_019_1a_Ys_UI_1a_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_021_1b_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_021_1b_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_023_Water_5003_kd_Noise_259_1b_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_023_Water_5003_kd_Noise_259_1b_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_029_ykn_2a_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_029_ykn_2a_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_029_ykn_Vien_321_Vien_8806_1a_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_029_ykn_Vien_321_Vien_8806_1a_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_5006_kdMask_009_2a_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_5006_kdMask_009_2a_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_803_Mask_009_1a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_803_Mask_009_1a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_813_rjn_1b_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_813_rjn_1b_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_814_rjn_1b_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_814_rjn_1b_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_824_rjn_mask_062_Vein_259_1a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_824_rjn_mask_062_Vein_259_1a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_Plane_Dyg_001.FBX
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_Plane_Dyg_001.FBX.meta
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_04_rjn.FBX
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_04_rjn.FBX.meta
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_05_rjn.FBX
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_05_rjn.FBX.meta
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_06_rjn.FBX
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_06_rjn.FBX.meta
client/Assets/Res/Effect/FishingGame/Textures/trail/Trail_155.png
client/Assets/Res/Effect/FishingGame/Textures/trail/Trail_155.png.meta
client/Assets/Res/Effect/FishingGame/Textures/trail/Trail_5040_kd.png
client/Assets/Res/Effect/FishingGame/Textures/trail/Trail_5040_kd.png.meta
client/Assets/Res/Effect/FishingGame/Textures/vein/Vein_101.tga
client/Assets/Res/Effect/FishingGame/Textures/vein/Vein_101.tga.meta
client/Assets/Res/Effect/FishingGame/Textures/water/Water_021.png
client/Assets/Res/Effect/FishingGame/Textures/water/Water_021.png.meta
client/Assets/Res/Effect/FishingGame/Textures/water/Water_023.png
client/Assets/Res/Effect/FishingGame/Textures/water/Water_023.png.meta
client/Assets/Res/Effect/FishingGame/Textures/water/Water_5003_kd.png
client/Assets/Res/Effect/FishingGame/Textures/water/Water_5003_kd.png.meta
client/Assets/Res/Effect/FishingGame/Textures/water/Water_5006_kd.png
client/Assets/Res/Effect/FishingGame/Textures/water/Water_5006_kd.png.meta
client/Assets/Res/Effect/FishingGame/Textures/water/Water_824_rjn.png
client/Assets/Res/Effect/FishingGame/Textures/water/Water_824_rjn.png.meta
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Jiangchi.prefab
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Jiangchi.prefab.meta
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Shuibowen.prefab
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Shuibowen.prefab.meta
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Tiganshuihua.prefab
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Tiganshuihua.prefab.meta
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Waterln.prefab
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Waterln.prefab.meta
client/Assets/Res/UI/Prefab/FishingGame/UIActivityFishGame.prefab
client/Assets/Res/UI/Spirits/FishingFeedback20261110Column.meta
client/Assets/Res/UI/Spirits/FishingFeedback20261110Column/target-column-wood.png
client/Assets/Res/UI/Spirits/FishingFeedback20261110Column/target-column-wood.png.meta
client/Assets/Res/UI/Spirits/FishingMultiBtn20261110.meta
client/Assets/Res/UI/Spirits/FishingMultiBtn20261110/img_fishing_multi_btn.png
client/Assets/Res/UI/Spirits/FishingMultiBtn20261110/img_fishing_multi_btn.png.meta
client/Assets/Res/UI/Spirits/FishingPiggy20261111.meta
client/Assets/Res/UI/Spirits/FishingPiggy20261111/img_fishing_piggy_base.png
client/Assets/Res/UI/Spirits/FishingPiggy20261111/img_fishing_piggy_base.png.meta
client/Assets/Res/UI/Spirits/FishingPiggy20261111/img_fishing_piggy_pig.png
client/Assets/Res/UI/Spirits/FishingPiggy20261111/img_fishing_piggy_pig.png.meta
client/Assets/Res/UI/Sprite/FishingGame/AminaStern20261110.meta
client/Assets/Res/UI/Sprite/FishingGame/AminaStern20261110/AminaSternPosterV7.jpg
client/Assets/Res/UI/Sprite/FishingGame/AminaStern20261110/AminaSternPosterV7.jpg.meta
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternHookedV7.mp4
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternHookedV7.mp4.meta
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternIdleV7.mp4
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternIdleV7.mp4.meta
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternReelLoopV7.mp4
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternReelLoopV7.mp4.meta
client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ActvFishingGameRod.cs
client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs
client/Assets/Scripts/CSShared/Game/DataModel/ActivityData.FishingGame.cs
client/Assets/Scripts/CSSharedHotfix/Common/Utils/FishingGameRodRules.cs
client/Assets/Scripts/CSSharedHotfix/Common/Utils/FishingGameRodRules.cs.meta
client/Assets/Scripts/CSSharedHotfix/Common/Utils/HeroUtils.Affix.cs
client/Assets/Scripts/Config/DisplayKeyConfig.cs
client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.FishingGame.Gift.cs
client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.FishingGame.RedPoint.cs
client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.FishingGame.cs
client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.cs
client/Assets/Scripts/Protos/fishingGame.cs
client/Assets/Scripts/UI/Actv/FishingGame/FishingGameDirectTabs.cs
client/Assets/Scripts/UI/Actv/FishingGame/FishingGameDirectTabs.cs.meta
client/Assets/Scripts/UI/Actv/FishingGame/FishingGameNavigation.cs
client/Assets/Scripts/UI/Actv/FishingGame/FishingGameText.cs
client/Assets/Scripts/UI/Actv/FishingGame/FishingWeightRank.cs
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.ActivityLayout.cs
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.BottomBar.cs
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.BottomBar.cs.meta
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.RankColumn.cs
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.RankColumn.cs.meta
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.SurfEffect.cs
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.SurfEffect.cs.meta
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.cs
client/Assets/Scripts/UI/Actv/FishingGame/UiFishingResult.cs
client/Assets/Scripts/UI/Actv/FishingGame/UiFishingRodPkg.cs
client/Assets/Scripts/UI/Actv/UIActvMainPanel.cs
client/Assets/Scripts/UI/Hero/UIHeroInfo.Skin.cs
client/Assets/Scripts/UI/Main/UIMainLeftPart.cs
client/Assets/TFWConfig/Protobuf/fishingGame.proto
gdconfig/Tools/table_exporter/def/item_def.py
gdconfig/tsv/ActvBattlePassScore__BattlePassScore.tsv
gdconfig/tsv/ActvBattlePassScore__BattlePassScoreReward.tsv
gdconfig/tsv/ActvExchange__ActvExchange.tsv
gdconfig/tsv/ActvFishingGameCfg__ActvFishingGameCfg.tsv
gdconfig/tsv/ActvFishingGameFarm__ActvFishingGameFarm.tsv
gdconfig/tsv/ActvFishingGameMilestone__ActvFishingGameMilestone.tsv
gdconfig/tsv/ActvFishingGameOrderRule__ActvFishingGameOrderRule.tsv
gdconfig/tsv/ActvFishingGameRank__ActvFishingGameRank.tsv
gdconfig/tsv/ActvFishingGameRod__ActvFishingGameRod.tsv
gdconfig/tsv/ActvOnline__ActvGroup.tsv
gdconfig/tsv/ActvOnline__ActvGroupSchedule.tsv
gdconfig/tsv/ActvOnline__ActvOnline.tsv
gdconfig/tsv/ActvPuzzle__ActvPuzzle.tsv
gdconfig/tsv/ActvPuzzle__ActvPuzzleReward.tsv
gdconfig/tsv/ActvPuzzle__ActvPuzzleTask.tsv
gdconfig/tsv/ActvScore__ActvScoreTask.tsv
gdconfig/tsv/ActvUnionRechargeBargain__ActvUnionRechargeBargainScore.tsv
gdconfig/tsv/HeroClubInteract__HeroClubInteract.tsv
gdconfig/tsv/Item__Item.tsv
gdconfig/tsv/Pack__ChainPack.tsv
gdconfig/tsv/Pack__Pack.tsv
gdconfig/tsv/Rank__RankCfg.tsv
gdconfig/tsv/Rank__RankRewardSlotCfg.tsv
gdconfig/tsv/Reward__Reward.tsv
gdconfig/tsv/i18n/Text__Text.tsv
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Bindings.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Catch.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/FishingGameBattlePassMigration.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/FishingGameDailyTaskRules.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/FishingGameRules.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Gm.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Items.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Lifecycle.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/OrdersAndCollection.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Payment.cs
server/GameServer.Hotfix/PlayerMeta/PayMeta.FishingGame.Gm.cs
server/GameServer.Hotfix/PlayerMeta/Storage/StorageMeta.Item.cs
server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs
```

</details>

<details><summary>!5441（5个源路径）</summary>

```text
client/Assets/Res/UI/Spirits/Skin/img_heroclub_celeste_104404_interact_frame_bg.png
client/Assets/Res/UI/Spirits/Skin/img_heroclub_elina_104703_interact_frame_bg.png
client/Assets/Scripts/UI/Club/HeroClubInteractFrameInset.cs
client/Assets/Scripts/UI/Club/HeroClubInteractFrameInset.cs.meta
client/Assets/Scripts/UI/Club/UIHeroClub.InteractLayer.cs
```

</details>

<details><summary>!5450（1个源路径）</summary>

```text
gdconfig/tsv/i18n/Text__Text.tsv
```

</details>

<details><summary>!5451（2个源路径）</summary>

```text
client/Assets/Res/UI/Prefab/Activity/FlashSale.prefab
client/Assets/Scripts/UI/UIActvFlashSale.StageReward.cs
```

</details>

<details><summary>!5465（2个源路径）</summary>

```text
client/Assets/Res/Video/VideoRes/video_bf_crystal_pack_decoration.mp4
client/Assets/Res/Video/VideoRes/video_bf_elysia_pack_decoration.mp4
```

</details>

<details><summary>!5350（49个源路径）</summary>

```text
client/Assets/Editor/Config/DisplayKey/Display_Activity.asset
client/Assets/Editor/Config/DisplayKey/Display_Item.asset
client/Assets/Editor/Config/DisplayKey/Display_Memory.asset
client/Assets/Editor/Config/DisplayKey/Display_Role.asset
client/Assets/Editor/Config/DisplayKey/Display_UI.asset
client/Assets/Editor/Config/DisplayKey/Display_Video.asset
client/Assets/Editor/Config/tableResInfo.txt
client/Assets/Res/Config/DisplayKey/Path_Activity.asset
client/Assets/Res/Config/DisplayKey/Path_Item.asset
client/Assets/Res/Config/DisplayKey/Path_Memory.asset
client/Assets/Res/Config/DisplayKey/Path_Role.asset
client/Assets/Res/Config/DisplayKey/Path_UI.asset
client/Assets/Res/Config/DisplayKey/Path_Video.asset
client/Assets/Res/UI/Spirits/ActvVoyage/img_Activity_Puzzle_fishing_bg.png
client/Assets/Res/UI/Spirits/ActvVoyage/img_Activity_Puzzle_fishing_bg.png.meta
client/Assets/Res/UI/Spirits/ItemIcons/New/icon_card_image_101.png
client/Assets/Res/UI/Spirits/ItemIcons/New/icon_card_image_101.png.meta
client/Assets/Res/UI/Spirits/ItemIcons/New/icon_global_amina_token_whisper.png
client/Assets/Res/UI/Spirits/ItemIcons/New/icon_global_amina_token_whisper.png.meta
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina.meta
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_face1.png
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_face1.png.meta
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_face2.png
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_face2.png.meta
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_memory1.png
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_memory1.png.meta
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_memory2.png
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_memory2.png.meta
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_puzzle.png
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_puzzle.png.meta
client/Assets/Res/UI/Spirits/Role/Character Portraits/Img_C_H_20_Skin04.png
client/Assets/Res/UI/Spirits/Role/Character Portraits/Img_C_H_20_Skin04.png.meta
client/Assets/Res/UI/Spirits/Role/FullLength/Role_F_20_Skin04.png
client/Assets/Res/UI/Spirits/Role/FullLength/Role_F_20_Skin04.png.meta
client/Assets/Res/UI/Spirits/Role/HeroCard/Role_C_20_Skin04.png
client/Assets/Res/UI/Spirits/Role/HeroCard/Role_C_20_Skin04.png.meta
client/Assets/Res/UI/Spirits/Skin/img_heroclub_amina_102004_interact_drink_locked_firstframe.png
client/Assets/Res/UI/Spirits/Skin/img_heroclub_amina_102004_interact_drink_locked_firstframe.png.meta
client/Assets/Res/Video/HeroClubVideo/video_heroclub_amina_102004_interact_drink.mp4
client/Assets/Res/Video/HeroClubVideo/video_heroclub_amina_102004_interact_drink.mp4.meta
client/Assets/Res/Video/VideoRes/HeroSkin/amina_skin04_sbs.mp4
client/Assets/Res/Video/VideoRes/HeroSkin/amina_skin04_sbs.mp4.meta
gdconfig/tsv/Dialogue__Dialogue.tsv
gdconfig/tsv/HeroClubInteract__HeroClubInteract.tsv
gdconfig/tsv/Hero__HeroSkin.tsv
gdconfig/tsv/Item__Item.tsv
gdconfig/tsv/MemorialCard__MemorialCard.tsv
gdconfig/tsv/MemorialCard__MemorialCardLevel.tsv
gdconfig/tsv/i18n/Text__Text.tsv
```

</details>

<details><summary>!5327（163个源路径）</summary>

```text
AIDocs/fishing-game/resource-cleanup-20261020/README.md
client/Assets/Editor/Config/DisplayKey/Display_Effect.asset
client/Assets/Editor/Config/DisplayKey/Display_FishingGame.asset
client/Assets/Res/Config/DisplayKey/Path_Effect.asset
client/Assets/Res/Config/DisplayKey/Path_FishingGame.asset
client/Assets/Res/Config/Proto/ActvFishingGameRod.proto
client/Assets/Res/Effect/FishingGame/Material/Special/Glow_068_Ss_1a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Glow_068_Ss_1a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Ring_152_Mask_066_Vein_259_1b_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Ring_152_Mask_066_Vein_259_1b_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_155_Mask_009_1a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_155_Mask_009_1a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_155_Mask_009_2a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_155_Mask_009_2a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_5040_kd_Vein_8018_1a_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_5040_kd_Vein_8018_1a_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_5040_kd_Vein_8018_2a_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_5040_kd_Vein_8018_2a_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_011_3a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_011_3a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_019_1a_Ys_UI_1a_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_019_1a_Ys_UI_1a_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_021_1b_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_021_1b_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_023_Water_5003_kd_Noise_259_1b_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_023_Water_5003_kd_Noise_259_1b_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_029_ykn_2a_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_029_ykn_2a_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_029_ykn_Vien_321_Vien_8806_1a_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_029_ykn_Vien_321_Vien_8806_1a_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_5006_kdMask_009_2a_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_5006_kdMask_009_2a_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_803_Mask_009_1a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_803_Mask_009_1a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_813_rjn_1b_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_813_rjn_1b_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_814_rjn_1b_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_814_rjn_1b_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_824_rjn_mask_062_Vein_259_1a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_824_rjn_mask_062_Vein_259_1a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_Plane_Dyg_001.FBX
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_Plane_Dyg_001.FBX.meta
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_04_rjn.FBX
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_04_rjn.FBX.meta
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_05_rjn.FBX
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_05_rjn.FBX.meta
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_06_rjn.FBX
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_06_rjn.FBX.meta
client/Assets/Res/Effect/FishingGame/Textures/trail/Trail_155.png
client/Assets/Res/Effect/FishingGame/Textures/trail/Trail_155.png.meta
client/Assets/Res/Effect/FishingGame/Textures/trail/Trail_5040_kd.png
client/Assets/Res/Effect/FishingGame/Textures/trail/Trail_5040_kd.png.meta
client/Assets/Res/Effect/FishingGame/Textures/vein/Vein_101.tga
client/Assets/Res/Effect/FishingGame/Textures/vein/Vein_101.tga.meta
client/Assets/Res/Effect/FishingGame/Textures/water/Water_021.png
client/Assets/Res/Effect/FishingGame/Textures/water/Water_021.png.meta
client/Assets/Res/Effect/FishingGame/Textures/water/Water_023.png
client/Assets/Res/Effect/FishingGame/Textures/water/Water_023.png.meta
client/Assets/Res/Effect/FishingGame/Textures/water/Water_5003_kd.png
client/Assets/Res/Effect/FishingGame/Textures/water/Water_5003_kd.png.meta
client/Assets/Res/Effect/FishingGame/Textures/water/Water_5006_kd.png
client/Assets/Res/Effect/FishingGame/Textures/water/Water_5006_kd.png.meta
client/Assets/Res/Effect/FishingGame/Textures/water/Water_824_rjn.png
client/Assets/Res/Effect/FishingGame/Textures/water/Water_824_rjn.png.meta
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Jiangchi.prefab
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Jiangchi.prefab.meta
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Shuibowen.prefab
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Shuibowen.prefab.meta
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Tiganshuihua.prefab
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Tiganshuihua.prefab.meta
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Waterln.prefab
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Waterln.prefab.meta
client/Assets/Res/UI/Prefab/FishingGame/UIActivityFishGame.prefab
client/Assets/Res/UI/Spirits/FishingFeedback20261110Column.meta
client/Assets/Res/UI/Spirits/FishingFeedback20261110Column/target-column-wood.png
client/Assets/Res/UI/Spirits/FishingFeedback20261110Column/target-column-wood.png.meta
client/Assets/Res/UI/Spirits/FishingMultiBtn20261110.meta
client/Assets/Res/UI/Spirits/FishingMultiBtn20261110/img_fishing_multi_btn.png
client/Assets/Res/UI/Spirits/FishingMultiBtn20261110/img_fishing_multi_btn.png.meta
client/Assets/Res/UI/Spirits/FishingPiggy20261111.meta
client/Assets/Res/UI/Spirits/FishingPiggy20261111/img_fishing_piggy_base.png
client/Assets/Res/UI/Spirits/FishingPiggy20261111/img_fishing_piggy_base.png.meta
client/Assets/Res/UI/Spirits/FishingPiggy20261111/img_fishing_piggy_pig.png
client/Assets/Res/UI/Spirits/FishingPiggy20261111/img_fishing_piggy_pig.png.meta
client/Assets/Res/UI/Sprite/FishingGame/AminaStern20261110.meta
client/Assets/Res/UI/Sprite/FishingGame/AminaStern20261110/AminaSternPosterV7.jpg
client/Assets/Res/UI/Sprite/FishingGame/AminaStern20261110/AminaSternPosterV7.jpg.meta
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternHookedV7.mp4
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternHookedV7.mp4.meta
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternIdleV7.mp4
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternIdleV7.mp4.meta
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternReelLoopV7.mp4
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternReelLoopV7.mp4.meta
client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ActvFishingGameRod.cs
client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs
client/Assets/Scripts/CSShared/Game/DataModel/ActivityData.FishingGame.cs
client/Assets/Scripts/CSSharedHotfix/Common/Utils/FishingGameRodRules.cs
client/Assets/Scripts/CSSharedHotfix/Common/Utils/FishingGameRodRules.cs.meta
client/Assets/Scripts/CSSharedHotfix/Common/Utils/HeroUtils.Affix.cs
client/Assets/Scripts/Config/DisplayKeyConfig.cs
client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.FishingGame.Gift.cs
client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.FishingGame.RedPoint.cs
client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.FishingGame.cs
client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.cs
client/Assets/Scripts/Protos/fishingGame.cs
client/Assets/Scripts/UI/Actv/FishingGame/FishingGameDirectTabs.cs
client/Assets/Scripts/UI/Actv/FishingGame/FishingGameDirectTabs.cs.meta
client/Assets/Scripts/UI/Actv/FishingGame/FishingGameNavigation.cs
client/Assets/Scripts/UI/Actv/FishingGame/FishingGameText.cs
client/Assets/Scripts/UI/Actv/FishingGame/FishingWeightRank.cs
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.ActivityLayout.cs
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.BottomBar.cs
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.BottomBar.cs.meta
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.RankColumn.cs
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.RankColumn.cs.meta
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.SurfEffect.cs
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.SurfEffect.cs.meta
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.cs
client/Assets/Scripts/UI/Actv/FishingGame/UiFishingResult.cs
client/Assets/Scripts/UI/Actv/FishingGame/UiFishingRodPkg.cs
client/Assets/Scripts/UI/Actv/UIActvMainPanel.cs
client/Assets/Scripts/UI/Hero/UIHeroInfo.Skin.cs
client/Assets/Scripts/UI/Main/UIMainLeftPart.cs
client/Assets/TFWConfig/Protobuf/fishingGame.proto
gdconfig/Tools/table_exporter/def/item_def.py
gdconfig/tsv/ActvBattlePassScore__BattlePassScore.tsv
gdconfig/tsv/ActvBattlePassScore__BattlePassScoreReward.tsv
gdconfig/tsv/ActvExchange__ActvExchange.tsv
gdconfig/tsv/ActvFishingGameCfg__ActvFishingGameCfg.tsv
gdconfig/tsv/ActvFishingGameFarm__ActvFishingGameFarm.tsv
gdconfig/tsv/ActvFishingGameMilestone__ActvFishingGameMilestone.tsv
gdconfig/tsv/ActvFishingGameOrderRule__ActvFishingGameOrderRule.tsv
gdconfig/tsv/ActvFishingGameRank__ActvFishingGameRank.tsv
gdconfig/tsv/ActvFishingGameRod__ActvFishingGameRod.tsv
gdconfig/tsv/ActvOnline__ActvGroup.tsv
gdconfig/tsv/ActvOnline__ActvGroupSchedule.tsv
gdconfig/tsv/ActvOnline__ActvOnline.tsv
gdconfig/tsv/ActvPuzzle__ActvPuzzle.tsv
gdconfig/tsv/ActvPuzzle__ActvPuzzleReward.tsv
gdconfig/tsv/ActvPuzzle__ActvPuzzleTask.tsv
gdconfig/tsv/ActvScore__ActvScoreTask.tsv
gdconfig/tsv/ActvUnionRechargeBargain__ActvUnionRechargeBargainScore.tsv
gdconfig/tsv/HeroClubInteract__HeroClubInteract.tsv
gdconfig/tsv/Item__Item.tsv
gdconfig/tsv/Pack__ChainPack.tsv
gdconfig/tsv/Pack__Pack.tsv
gdconfig/tsv/Rank__RankCfg.tsv
gdconfig/tsv/Rank__RankRewardSlotCfg.tsv
gdconfig/tsv/Reward__Reward.tsv
gdconfig/tsv/i18n/Text__Text.tsv
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Bindings.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Catch.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/FishingGameBattlePassMigration.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/FishingGameDailyTaskRules.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/FishingGameRules.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Gm.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Items.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Lifecycle.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/OrdersAndCollection.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Payment.cs
server/GameServer.Hotfix/PlayerMeta/PayMeta.FishingGame.Gm.cs
server/GameServer.Hotfix/PlayerMeta/Storage/StorageMeta.Item.cs
server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs
```

</details>

<details><summary>!5471（4个源路径）</summary>

```text
client/Assets/Res/UI/Spirits/ActvVoyage/img_Activity_voyage_blackfriday_bg_celeste.png
client/Assets/Res/UI/Spirits/ActvVoyage/img_Activity_voyage_blackfriday_bg_crystal.png
client/Assets/Res/UI/Spirits/ActvVoyage/img_Activity_voyage_blackfriday_bg_elina.png
client/Assets/Res/UI/Spirits/ActvVoyage/img_Activity_voyage_blackfriday_bg_elysia.png
```

</details>

<details><summary>!5466（13个源路径）</summary>

```text
client/Assets/Editor/Config/DisplayKey/Display_Chest&Key.asset
client/Assets/Editor/Config/tableResInfo.txt
client/Assets/Res/Config/DisplayKey/Path_Chest&Key.asset
client/Assets/Res/UI/Spirits/ItemIcons/AtlasItmeIcons_P6.spriteatlas
client/Assets/Res/UI/Spirits/ItemIcons/icon_memorial_card_choice_chest.png
client/Assets/Res/UI/Spirits/ItemIcons/icon_memorial_card_choice_chest.png.meta
client/Assets/Scripts/CSShared/Common/Cfg/CfgProtoTextEx.cs
client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityKvkTaskCondition.cs
gdconfig/tsv/ActvKVKTask__ActvKvkTask.tsv
gdconfig/tsv/ActvOnline__ActvOnline.tsv
gdconfig/tsv/Item__Item.tsv
gdconfig/tsv/Reward__Reward.tsv
gdconfig/tsv/i18n/Text__Text.tsv
```

</details>

<details><summary>!5478（63个源路径）</summary>

```text
client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/AssetBundleCollect.HeroClubQte.cs
client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/AssetBundleCollect.HeroClubQte.cs.meta
client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/AssetBundleCollect.cs
client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/Tools/Tools.cs
client/Assets/Res/Audio/HeroClubQte.meta
client/Assets/Res/Audio/HeroClubQte/104703.meta
client/Assets/Res/Audio/HeroClubQte/104703/RoleF1047_104703_interact_intimate_qte.json
client/Assets/Res/Audio/HeroClubQte/104703/RoleF1047_104703_interact_intimate_qte.json.meta
client/Assets/Res/Audio/HeroClubQte/104703/elina_amb_temple_water_night.ogg
client/Assets/Res/Audio/HeroClubQte/104703/elina_amb_temple_water_night.ogg.meta
client/Assets/Res/Audio/HeroClubQte/104703/elina_sfx_gown_fall_long.ogg
client/Assets/Res/Audio/HeroClubQte/104703/elina_sfx_gown_fall_long.ogg.meta
client/Assets/Res/Audio/HeroClubQte/104703/elina_sfx_hand_clasp_cloth.ogg
client/Assets/Res/Audio/HeroClubQte/104703/elina_sfx_hand_clasp_cloth.ogg.meta
client/Assets/Res/Audio/HeroClubQte/104703/elina_sfx_kiss_soft.ogg
client/Assets/Res/Audio/HeroClubQte/104703/elina_sfx_kiss_soft.ogg.meta
client/Assets/Res/Audio/HeroClubQte/104703/elina_sfx_strap_slide.ogg
client/Assets/Res/Audio/HeroClubQte/104703/elina_sfx_strap_slide.ogg.meta
client/Assets/Res/Audio/HeroClubQte/104703/heroclub_qte_bgm_elina_doubao.ogg
client/Assets/Res/Audio/HeroClubQte/104703/heroclub_qte_bgm_elina_doubao.ogg.meta
client/Assets/Res/Audio/HeroClubQte/104703/voice.meta
client/Assets/Res/Audio/HeroClubQte/104703/voice/cn.meta
client/Assets/Res/Audio/HeroClubQte/104703/voice/cn/line_01.ogg
client/Assets/Res/Audio/HeroClubQte/104703/voice/cn/line_01.ogg.meta
client/Assets/Res/Audio/HeroClubQte/104703/voice/cn/line_02.ogg
client/Assets/Res/Audio/HeroClubQte/104703/voice/cn/line_02.ogg.meta
client/Assets/Res/UI/Spirits/Club/images/img_heroclub_qte_icon_hand.png
client/Assets/Res/UI/Spirits/Club/images/img_heroclub_qte_icon_hand.png.meta
client/Assets/Res/UI/Spirits/Club/images/img_heroclub_qte_icon_hug.png
client/Assets/Res/UI/Spirits/Club/images/img_heroclub_qte_icon_hug.png.meta
client/Assets/Res/UI/Spirits/Club/images/img_heroclub_qte_icon_lips.png
client/Assets/Res/UI/Spirits/Club/images/img_heroclub_qte_icon_lips.png.meta
client/Assets/Res/Video/HeroClubVideo/RoleF1047_104703_interact_intimate_qte.mp4
client/Assets/Res/Video/HeroClubVideo/RoleF1047_104703_interact_intimate_qte.mp4.meta
client/Assets/Scripts/UI/Actv/UIActvCrafting.InteractPreview.cs
client/Assets/Scripts/UI/Actv/UIActvCrafting.InteractPreview.cs.meta
client/Assets/Scripts/UI/Actv/UIActvCraftingFrostPreview.cs
client/Assets/Scripts/UI/Club/HeroClubQteArt.cs
client/Assets/Scripts/UI/Club/HeroClubQteArt.cs.meta
client/Assets/Scripts/UI/Club/HeroClubQteAudio.cs
client/Assets/Scripts/UI/Club/HeroClubQteAudio.cs.meta
client/Assets/Scripts/UI/Club/HeroClubQteLoader.cs
client/Assets/Scripts/UI/Club/HeroClubQteLoader.cs.meta
client/Assets/Scripts/UI/Club/HeroClubQtePlayer.cs
client/Assets/Scripts/UI/Club/HeroClubQtePlayer.cs.meta
client/Assets/Scripts/UI/Club/HeroClubQtePreviewPopup.cs
client/Assets/Scripts/UI/Club/HeroClubQtePreviewPopup.cs.meta
client/Assets/Scripts/UI/Club/HeroClubQteStyle.cs
client/Assets/Scripts/UI/Club/HeroClubQteStyle.cs.meta
client/Assets/Scripts/UI/Club/HeroClubQteTimeline.cs
client/Assets/Scripts/UI/Club/HeroClubQteTimeline.cs.meta
client/Assets/Scripts/UI/Club/HeroClubQteView.cs
client/Assets/Scripts/UI/Club/HeroClubQteView.cs.meta
client/Assets/Scripts/UI/Club/UIHeroClub.Interact.cs
client/Assets/Scripts/UI/Club/UIHeroClub.InteractLayer.cs
client/Assets/Scripts/UI/Club/UIHeroClub.Qte.cs
client/Assets/Scripts/UI/Club/UIHeroClub.Qte.cs.meta
client/Assets/Scripts/VideoPlay/MediaPlayerProxy.cs
client/Assets/Scripts/VideoPlay/QuickPlayer/QuickPlayer.cs
client/Assets/Scripts/VideoPlay/RVideoPlayer.cs
client/Assets/Scripts/VideoPlay/UI/UIVideoPlayer.cs
client/Assets/TFWConfig/BuildConfig/BundleMarkConfig.asset
gdconfig/tsv/i18n/Text__Text.tsv
```

</details>

<details><summary>!5479（2个源路径）</summary>

```text
client/Assets/Scripts/UI/Club/HeroClubQteAudio.cs
client/Assets/Scripts/UI/Club/UIHeroClub.Qte.cs
```

</details>

<details><summary>本MR最终净文件清单</summary>

```text
AIDocs/fishing-game/resource-cleanup-20261020/README.md
client/Assets/Editor/Config/DisplayKey/Display_Activity.asset
client/Assets/Editor/Config/DisplayKey/Display_Effect.asset
client/Assets/Editor/Config/DisplayKey/Display_FishingGame.asset
client/Assets/Editor/Config/DisplayKey/Display_Item.asset
client/Assets/Editor/Config/DisplayKey/Display_Memory.asset
client/Assets/Editor/Config/DisplayKey/Display_Role.asset
client/Assets/Editor/Config/DisplayKey/Display_UI.asset
client/Assets/Editor/Config/DisplayKey/Display_Video.asset
client/Assets/Editor/Config/tableResInfo.txt
client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/AssetBundleCollect.HeroClubQte.cs
client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/AssetBundleCollect.HeroClubQte.cs.meta
client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/AssetBundleCollect.cs
client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/Tools/Tools.cs
client/Assets/Res/Audio/HeroClubQte.meta
client/Assets/Res/Audio/HeroClubQte/104703.meta
client/Assets/Res/Audio/HeroClubQte/104703/RoleF1047_104703_interact_intimate_qte.json
client/Assets/Res/Audio/HeroClubQte/104703/RoleF1047_104703_interact_intimate_qte.json.meta
client/Assets/Res/Audio/HeroClubQte/104703/elina_amb_temple_water_night.ogg
client/Assets/Res/Audio/HeroClubQte/104703/elina_amb_temple_water_night.ogg.meta
client/Assets/Res/Audio/HeroClubQte/104703/elina_sfx_gown_fall_long.ogg
client/Assets/Res/Audio/HeroClubQte/104703/elina_sfx_gown_fall_long.ogg.meta
client/Assets/Res/Audio/HeroClubQte/104703/elina_sfx_hand_clasp_cloth.ogg
client/Assets/Res/Audio/HeroClubQte/104703/elina_sfx_hand_clasp_cloth.ogg.meta
client/Assets/Res/Audio/HeroClubQte/104703/elina_sfx_kiss_soft.ogg
client/Assets/Res/Audio/HeroClubQte/104703/elina_sfx_kiss_soft.ogg.meta
client/Assets/Res/Audio/HeroClubQte/104703/elina_sfx_strap_slide.ogg
client/Assets/Res/Audio/HeroClubQte/104703/elina_sfx_strap_slide.ogg.meta
client/Assets/Res/Audio/HeroClubQte/104703/heroclub_qte_bgm_elina_doubao.ogg
client/Assets/Res/Audio/HeroClubQte/104703/heroclub_qte_bgm_elina_doubao.ogg.meta
client/Assets/Res/Audio/HeroClubQte/104703/voice.meta
client/Assets/Res/Audio/HeroClubQte/104703/voice/cn.meta
client/Assets/Res/Audio/HeroClubQte/104703/voice/cn/line_01.ogg
client/Assets/Res/Audio/HeroClubQte/104703/voice/cn/line_01.ogg.meta
client/Assets/Res/Audio/HeroClubQte/104703/voice/cn/line_02.ogg
client/Assets/Res/Audio/HeroClubQte/104703/voice/cn/line_02.ogg.meta
client/Assets/Res/Config/DisplayKey/Path_Activity.asset
client/Assets/Res/Config/DisplayKey/Path_Effect.asset
client/Assets/Res/Config/DisplayKey/Path_FishingGame.asset
client/Assets/Res/Config/DisplayKey/Path_Item.asset
client/Assets/Res/Config/DisplayKey/Path_Memory.asset
client/Assets/Res/Config/DisplayKey/Path_Role.asset
client/Assets/Res/Config/DisplayKey/Path_UI.asset
client/Assets/Res/Config/DisplayKey/Path_Video.asset
client/Assets/Res/Config/Proto/ActvFishingGameRod.proto
client/Assets/Res/Effect/FishingGame/Material/Special/Glow_068_Ss_1a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Glow_068_Ss_1a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Ring_152_Mask_066_Vein_259_1b_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Ring_152_Mask_066_Vein_259_1b_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_155_Mask_009_1a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_155_Mask_009_1a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_155_Mask_009_2a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_155_Mask_009_2a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_5040_kd_Vein_8018_1a_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_5040_kd_Vein_8018_1a_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_5040_kd_Vein_8018_2a_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Trail_5040_kd_Vein_8018_2a_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_011_3a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_011_3a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_019_1a_Ys_UI_1a_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_019_1a_Ys_UI_1a_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_021_1b_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_021_1b_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_023_Water_5003_kd_Noise_259_1b_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_023_Water_5003_kd_Noise_259_1b_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_029_ykn_2a_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_029_ykn_2a_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_029_ykn_Vien_321_Vien_8806_1a_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_029_ykn_Vien_321_Vien_8806_1a_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_5006_kdMask_009_2a_UI_kd.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_5006_kdMask_009_2a_UI_kd.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_803_Mask_009_1a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_803_Mask_009_1a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_813_rjn_1b_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_813_rjn_1b_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_814_rjn_1b_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_814_rjn_1b_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Material/Special/Water_824_rjn_mask_062_Vein_259_1a_UI.mat
client/Assets/Res/Effect/FishingGame/Material/Special/Water_824_rjn_mask_062_Vein_259_1a_UI.mat.meta
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_Plane_Dyg_001.FBX
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_Plane_Dyg_001.FBX.meta
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_04_rjn.FBX
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_04_rjn.FBX.meta
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_05_rjn.FBX
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_05_rjn.FBX.meta
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_06_rjn.FBX
client/Assets/Res/Effect/FishingGame/Mesh/Fxm_huan_06_rjn.FBX.meta
client/Assets/Res/Effect/FishingGame/Textures/trail/Trail_155.png
client/Assets/Res/Effect/FishingGame/Textures/trail/Trail_155.png.meta
client/Assets/Res/Effect/FishingGame/Textures/trail/Trail_5040_kd.png
client/Assets/Res/Effect/FishingGame/Textures/trail/Trail_5040_kd.png.meta
client/Assets/Res/Effect/FishingGame/Textures/vein/Vein_101.tga
client/Assets/Res/Effect/FishingGame/Textures/vein/Vein_101.tga.meta
client/Assets/Res/Effect/FishingGame/Textures/water/Water_021.png
client/Assets/Res/Effect/FishingGame/Textures/water/Water_021.png.meta
client/Assets/Res/Effect/FishingGame/Textures/water/Water_023.png
client/Assets/Res/Effect/FishingGame/Textures/water/Water_023.png.meta
client/Assets/Res/Effect/FishingGame/Textures/water/Water_5003_kd.png
client/Assets/Res/Effect/FishingGame/Textures/water/Water_5003_kd.png.meta
client/Assets/Res/Effect/FishingGame/Textures/water/Water_5006_kd.png
client/Assets/Res/Effect/FishingGame/Textures/water/Water_5006_kd.png.meta
client/Assets/Res/Effect/FishingGame/Textures/water/Water_824_rjn.png
client/Assets/Res/Effect/FishingGame/Textures/water/Water_824_rjn.png.meta
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Jiangchi.prefab
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Jiangchi.prefab.meta
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Shuibowen.prefab
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Shuibowen.prefab.meta
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Tiganshuihua.prefab
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Tiganshuihua.prefab.meta
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Waterln.prefab
client/Assets/Res/Effect/Prefabs/UI/FishingGame/Fx_Ui_FishingGame_Waterln.prefab.meta
client/Assets/Res/UI/Prefab/Activity/FlashSale.prefab
client/Assets/Res/UI/Prefab/FishingGame/UIActivityFishGame.prefab
client/Assets/Res/UI/Spirits/ActvVoyage/img_Activity_Puzzle_fishing_bg.png
client/Assets/Res/UI/Spirits/ActvVoyage/img_Activity_Puzzle_fishing_bg.png.meta
client/Assets/Res/UI/Spirits/ActvVoyage/img_Activity_voyage_blackfriday_bg_celeste.png
client/Assets/Res/UI/Spirits/ActvVoyage/img_Activity_voyage_blackfriday_bg_crystal.png
client/Assets/Res/UI/Spirits/ActvVoyage/img_Activity_voyage_blackfriday_bg_elina.png
client/Assets/Res/UI/Spirits/ActvVoyage/img_Activity_voyage_blackfriday_bg_elysia.png
client/Assets/Res/UI/Spirits/Club/images/img_heroclub_qte_icon_hand.png
client/Assets/Res/UI/Spirits/Club/images/img_heroclub_qte_icon_hand.png.meta
client/Assets/Res/UI/Spirits/Club/images/img_heroclub_qte_icon_hug.png
client/Assets/Res/UI/Spirits/Club/images/img_heroclub_qte_icon_hug.png.meta
client/Assets/Res/UI/Spirits/Club/images/img_heroclub_qte_icon_lips.png
client/Assets/Res/UI/Spirits/Club/images/img_heroclub_qte_icon_lips.png.meta
client/Assets/Res/UI/Spirits/FishingFeedback20261110Column.meta
client/Assets/Res/UI/Spirits/FishingFeedback20261110Column/target-column-wood.png
client/Assets/Res/UI/Spirits/FishingFeedback20261110Column/target-column-wood.png.meta
client/Assets/Res/UI/Spirits/FishingMultiBtn20261110.meta
client/Assets/Res/UI/Spirits/FishingMultiBtn20261110/img_fishing_multi_btn.png
client/Assets/Res/UI/Spirits/FishingMultiBtn20261110/img_fishing_multi_btn.png.meta
client/Assets/Res/UI/Spirits/FishingPiggy20261111.meta
client/Assets/Res/UI/Spirits/FishingPiggy20261111/img_fishing_piggy_base.png
client/Assets/Res/UI/Spirits/FishingPiggy20261111/img_fishing_piggy_base.png.meta
client/Assets/Res/UI/Spirits/FishingPiggy20261111/img_fishing_piggy_pig.png
client/Assets/Res/UI/Spirits/FishingPiggy20261111/img_fishing_piggy_pig.png.meta
client/Assets/Res/UI/Spirits/ItemIcons/AtlasItmeIcons_P6.spriteatlas
client/Assets/Res/UI/Spirits/ItemIcons/New/icon_card_image_101.png
client/Assets/Res/UI/Spirits/ItemIcons/New/icon_card_image_101.png.meta
client/Assets/Res/UI/Spirits/ItemIcons/New/icon_global_amina_token_whisper.png
client/Assets/Res/UI/Spirits/ItemIcons/New/icon_global_amina_token_whisper.png.meta
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina.meta
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_face1.png
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_face1.png.meta
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_face2.png
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_face2.png.meta
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_memory1.png
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_memory1.png.meta
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_memory2.png
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_memory2.png.meta
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_puzzle.png
client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Amina/img_memorial_card_101_puzzle.png.meta
client/Assets/Res/UI/Spirits/Role/Character Portraits/Img_C_H_20_Skin04.png
client/Assets/Res/UI/Spirits/Role/Character Portraits/Img_C_H_20_Skin04.png.meta
client/Assets/Res/UI/Spirits/Role/FullLength/Role_F_20_Skin04.png
client/Assets/Res/UI/Spirits/Role/FullLength/Role_F_20_Skin04.png.meta
client/Assets/Res/UI/Spirits/Role/HeroCard/Role_C_20_Skin04.png
client/Assets/Res/UI/Spirits/Role/HeroCard/Role_C_20_Skin04.png.meta
client/Assets/Res/UI/Spirits/Skin/img_heroclub_amina_102004_interact_drink_locked_firstframe.png
client/Assets/Res/UI/Spirits/Skin/img_heroclub_amina_102004_interact_drink_locked_firstframe.png.meta
client/Assets/Res/UI/Spirits/Skin/img_heroclub_celeste_104404_interact_frame_bg.png
client/Assets/Res/UI/Spirits/Skin/img_heroclub_elina_104703_interact_frame_bg.png
client/Assets/Res/UI/Sprite/FishingGame/AminaStern20261110.meta
client/Assets/Res/UI/Sprite/FishingGame/AminaStern20261110/AminaSternPosterV7.jpg
client/Assets/Res/UI/Sprite/FishingGame/AminaStern20261110/AminaSternPosterV7.jpg.meta
client/Assets/Res/Video/HeroClubVideo/RoleF1047_104703_interact_intimate_qte.mp4
client/Assets/Res/Video/HeroClubVideo/RoleF1047_104703_interact_intimate_qte.mp4.meta
client/Assets/Res/Video/HeroClubVideo/video_heroclub_amina_102004_interact_drink.mp4
client/Assets/Res/Video/HeroClubVideo/video_heroclub_amina_102004_interact_drink.mp4.meta
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternHookedV7.mp4
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternHookedV7.mp4.meta
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternIdleV7.mp4
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternIdleV7.mp4.meta
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternReelLoopV7.mp4
client/Assets/Res/Video/VideoRes/FishingGame/AminaSternReelLoopV7.mp4.meta
client/Assets/Res/Video/VideoRes/HeroSkin/amina_skin04_sbs.mp4
client/Assets/Res/Video/VideoRes/HeroSkin/amina_skin04_sbs.mp4.meta
client/Assets/Res/Video/VideoRes/video_bf_crystal_pack_decoration.mp4
client/Assets/Res/Video/VideoRes/video_bf_elysia_pack_decoration.mp4
client/Assets/Scripts/CSShared/Common/Cfg/CfgProtoTextEx.cs
client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ActvFishingGameRod.cs
client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs
client/Assets/Scripts/CSShared/Game/DataModel/ActivityData.FishingGame.cs
client/Assets/Scripts/CSSharedHotfix/Common/Utils/FishingGameRodRules.cs
client/Assets/Scripts/CSSharedHotfix/Common/Utils/FishingGameRodRules.cs.meta
client/Assets/Scripts/CSSharedHotfix/Common/Utils/HeroUtils.Affix.cs
client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityKvkTaskCondition.cs
client/Assets/Scripts/Config/DisplayKeyConfig.cs
client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.FishingGame.Gift.cs
client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.FishingGame.RedPoint.cs
client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.FishingGame.cs
client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.cs
client/Assets/Scripts/Protos/fishingGame.cs
client/Assets/Scripts/UI/Actv/FishingGame/FishingGameDirectTabs.cs
client/Assets/Scripts/UI/Actv/FishingGame/FishingGameDirectTabs.cs.meta
client/Assets/Scripts/UI/Actv/FishingGame/FishingGameNavigation.cs
client/Assets/Scripts/UI/Actv/FishingGame/FishingGameText.cs
client/Assets/Scripts/UI/Actv/FishingGame/FishingWeightRank.cs
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.ActivityLayout.cs
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.BottomBar.cs
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.BottomBar.cs.meta
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.RankColumn.cs
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.RankColumn.cs.meta
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.SurfEffect.cs
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.SurfEffect.cs.meta
client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.cs
client/Assets/Scripts/UI/Actv/FishingGame/UiFishingResult.cs
client/Assets/Scripts/UI/Actv/FishingGame/UiFishingRodPkg.cs
client/Assets/Scripts/UI/Actv/UIActvCrafting.InteractPreview.cs
client/Assets/Scripts/UI/Actv/UIActvCrafting.InteractPreview.cs.meta
client/Assets/Scripts/UI/Actv/UIActvCraftingFrostPreview.cs
client/Assets/Scripts/UI/Actv/UIActvMainPanel.cs
client/Assets/Scripts/UI/Club/HeroClubInteractFrameInset.cs
client/Assets/Scripts/UI/Club/HeroClubInteractFrameInset.cs.meta
client/Assets/Scripts/UI/Club/HeroClubQteArt.cs
client/Assets/Scripts/UI/Club/HeroClubQteArt.cs.meta
client/Assets/Scripts/UI/Club/HeroClubQteAudio.cs
client/Assets/Scripts/UI/Club/HeroClubQteAudio.cs.meta
client/Assets/Scripts/UI/Club/HeroClubQteLoader.cs
client/Assets/Scripts/UI/Club/HeroClubQteLoader.cs.meta
client/Assets/Scripts/UI/Club/HeroClubQtePlayer.cs
client/Assets/Scripts/UI/Club/HeroClubQtePlayer.cs.meta
client/Assets/Scripts/UI/Club/HeroClubQtePreviewPopup.cs
client/Assets/Scripts/UI/Club/HeroClubQtePreviewPopup.cs.meta
client/Assets/Scripts/UI/Club/HeroClubQteStyle.cs
client/Assets/Scripts/UI/Club/HeroClubQteStyle.cs.meta
client/Assets/Scripts/UI/Club/HeroClubQteTimeline.cs
client/Assets/Scripts/UI/Club/HeroClubQteTimeline.cs.meta
client/Assets/Scripts/UI/Club/HeroClubQteView.cs
client/Assets/Scripts/UI/Club/HeroClubQteView.cs.meta
client/Assets/Scripts/UI/Club/UIHeroClub.Interact.cs
client/Assets/Scripts/UI/Club/UIHeroClub.InteractLayer.cs
client/Assets/Scripts/UI/Club/UIHeroClub.Qte.cs
client/Assets/Scripts/UI/Club/UIHeroClub.Qte.cs.meta
client/Assets/Scripts/UI/Hero/UIHeroInfo.Skin.cs
client/Assets/Scripts/UI/Main/UIMainLeftPart.cs
client/Assets/Scripts/UI/UIActvFlashSale.StageReward.cs
client/Assets/Scripts/VideoPlay/MediaPlayerProxy.cs
client/Assets/Scripts/VideoPlay/QuickPlayer/QuickPlayer.cs
client/Assets/Scripts/VideoPlay/RVideoPlayer.cs
client/Assets/Scripts/VideoPlay/UI/UIVideoPlayer.cs
client/Assets/TFWConfig/BuildConfig/BundleMarkConfig.asset
client/Assets/TFWConfig/Protobuf/fishingGame.proto
gdconfig/Tools/table_exporter/def/item_def.py
gdconfig/tsv/ActvBattlePassScore__BattlePassScore.tsv
gdconfig/tsv/ActvBattlePassScore__BattlePassScoreReward.tsv
gdconfig/tsv/ActvExchange__ActvExchange.tsv
gdconfig/tsv/ActvFishingGameCfg__ActvFishingGameCfg.tsv
gdconfig/tsv/ActvFishingGameFarm__ActvFishingGameFarm.tsv
gdconfig/tsv/ActvFishingGameMilestone__ActvFishingGameMilestone.tsv
gdconfig/tsv/ActvFishingGameOrderRule__ActvFishingGameOrderRule.tsv
gdconfig/tsv/ActvFishingGameRank__ActvFishingGameRank.tsv
gdconfig/tsv/ActvFishingGameRod__ActvFishingGameRod.tsv
gdconfig/tsv/ActvKVKTask__ActvKvkTask.tsv
gdconfig/tsv/ActvOnline__ActvGroup.tsv
gdconfig/tsv/ActvOnline__ActvGroupSchedule.tsv
gdconfig/tsv/ActvOnline__ActvOnline.tsv
gdconfig/tsv/ActvPuzzle__ActvPuzzle.tsv
gdconfig/tsv/ActvPuzzle__ActvPuzzleReward.tsv
gdconfig/tsv/ActvPuzzle__ActvPuzzleTask.tsv
gdconfig/tsv/ActvScore__ActvScoreTask.tsv
gdconfig/tsv/ActvUnionRechargeBargain__ActvUnionRechargeBargainScore.tsv
gdconfig/tsv/Dialogue__Dialogue.tsv
gdconfig/tsv/HeroClubInteract__HeroClubInteract.tsv
gdconfig/tsv/Hero__HeroSkin.tsv
gdconfig/tsv/Item__Item.tsv
gdconfig/tsv/MemorialCard__MemorialCard.tsv
gdconfig/tsv/MemorialCard__MemorialCardLevel.tsv
gdconfig/tsv/Pack__ChainPack.tsv
gdconfig/tsv/Pack__Pack.tsv
gdconfig/tsv/Rank__RankCfg.tsv
gdconfig/tsv/Rank__RankRewardSlotCfg.tsv
gdconfig/tsv/Reward__Reward.tsv
gdconfig/tsv/i18n/Text__Text.tsv
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Bindings.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Catch.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/FishingGameBattlePassMigration.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/FishingGameDailyTaskRules.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/FishingGameRules.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Gm.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Items.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Lifecycle.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/OrdersAndCollection.cs
server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Payment.cs
server/GameServer.Hotfix/PlayerMeta/PayMeta.FishingGame.Gm.cs
server/GameServer.Hotfix/PlayerMeta/Storage/StorageMeta.Item.cs
server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs
```

</details>