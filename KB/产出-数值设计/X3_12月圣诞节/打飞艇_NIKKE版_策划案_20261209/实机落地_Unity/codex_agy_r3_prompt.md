先读错题本：`C:\ADHD_agent\KB\方法论\活动程序开发\X3活动UI复刻换皮错题本.md`（16 条全读）以及独立盲测验收报告 `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\实机落地_Unity\独立盲测记录_R1_对R2.md`。

# 派单 R3（agy · 严格按独立盲测 Round 1 差异清单逐条清零）

> 独立盲测验收对 R2（`d4e3e57107f`）判定 **`VERDICT: FAIL`**。按铁律，我们不争辩、不推翻盲测结论，**逐条清零全部 8 项 P0 + 4 项 P1，并保持 R2 已达成的 1080×1920 `boardScale=1.0` 超清精度与 54~57fps 性能！**

---

## 一、P0-1：修复多语言缓存 Bug + 补齐全部 23 个德语 Key + 德语矩形机检
1. **`UIXmasCannon.Visuals.cs` & `UIXmasCannon.Hud.cs`**：
   - `mAutoAmount` 缓存加入 `mDisplayedAutoLang != LocalizationMgr.CurrentLanguage` 判断；`OnLanguageChanged`（或检测到语言变化时）必须同步重置 `mDisplayedAutoMinute = -1`、`mLastDeadline = -1`、`mLastSalvoTime = -1`，并立即调用 `UpdateHud()`、`RefreshTargetHud()`、`RefreshNativeHud()`、重刷 `mRankMine`、`mLiveComboBonus` 与 `AlignTitleHelp()`，彻底消除英/德屏残留中文 `已关闭`！
2. **`gdconfig/tsv/i18n/Text__Text.tsv`（并同步 `runtime_stage4.py` i18n 合并表）**：
   - 补全所有缺失 `de`（德语）译文的 `TXT_XmasCannon_*` 行（盲测查出 23 个 Key 缺德语，含 `Title`/`Subtitle`/`LuckyShort`/`Rewards`/`Salvo`/`Rank`/`Sunk`/`Retreat`/`RulePlayTab`/`RuleRewardTab`/`RulePlay`/`RuleLucky`/`RuleRewards`/`WeakBroken`/`LuckyAward`/`LuckyRecords*` 以及特权副标题与铭牌 key）；
   - 将 `TXT_XmasCannon_VipReturningName` 的中文去掉内部备注 `（黑丝）`，改为正式玩家向名称：**`返场皮肤 · 圣诞炮手`**（EN：`Returning Outfit · Christmas Gunner`；DE：`Rückkehr-Outfit · Weihnachts-Kanonierin`）；
   - 德语标题/按钮文案要简洁优雅，防止折行溢框（例如 `TXT_XmasCannon_Title` DE=`Stille Nacht` 或 `Heiliger Schlag`，`TXT_XmasCannon_Salvo` DE=`Salve`，`TXT_XmasCannon_Rewards` DE=`Belohnung`，`TXT_XmasCannon_LuckyShort` DE=`Glückspreis`）。
3. 补跑 worktree 本地 `ExportTable.py` 确保 `cn/en/de` 全部 bytes 生效；`hud_repair_矩形检查.json` **必须新增 `Deutsch`（德语）态全节点碰撞与越界检查，且 `passed: true`！**

---

## 二、P0-2：修复 `UIItemObtain` 冰晶炮弹名称空白 + 统一同屏冰晶炮弹图标
1. **修 `UIItemObtain` 顶部道具名与描述空白**：
   - 核查 `gdconfig/tsv/Item__Item.tsv` 中 `9820091`（冰晶炮弹）、`9820092`（齐射能源）、`9820093`（金色雪花）、`9820094`（圣诞炮手返场皮肤券）的 `Name`/`Desc` 列：X3 的 `Item__Item.tsv` 要求填 `TXT_Item_Name_9820091` / `TXT_Item_Desc_9820091` 等多语言 Key 并在 `Text__Text.tsv` 补齐 `cn/en/de` 行，同时确认 `runtime_stage4.py` 合并 i18n 时把 `9820091`~`9820094` 全部 4 个道具的 `Name` 和 `Desc` 都合并进去！
   - 实机验证打开 `UIItemObtain`（冰晶炮弹与齐射能源）顶部完整显示道具名称与说明，绝不纯白空白；核查「炮手特权」获取条目的图标，改用炮击活动专属图标或更契合的图标（别用圣诞树城堡）。
2. **统一同屏冰晶炮弹图标（消除错题 12 蓝球 vs 蓝火箭分裂）**：
   - `XmasCannonLayout.json` 的 `Controls/AmmoIcon`（左下角冰晶炮弹图标）停止错借推币机 `Activity_icon_GoldShell.png` 蓝球，改为与 `Item__Item.tsv` `9820091` 完全一致的 **`Assets/Res/UI/Spirits/XmasCannon/XmasCannon_Bullet2.png`**（不染蓝圆球、等比清晰呈现，与左列奖励栏和 `UIItemObtain` 100% 统一！）。
3. **修复 `UIItemObtain` 右上资源条叠压底层船号**：
   - 检查 `UIItemObtain` 弹窗打开时自带的半透明遮罩或资源条层级，若无法改通用 `UIItemObtain`，可在 `UIXmasCannon` 被顶层窗口遮盖时或无需改动通用窗的情况下验证原生表现（若通用 `UIItemObtain` 在所有活动中均显示顶部钻石栏且带遮罩压暗背景，实测确认遮罩正常压暗即可，如遮罩透明度太低导致船号刺眼透出，记录原因；若 `UIXmasCannon` 根 Canvas sortingOrder 过高导致穿透，修正 Canvas 层级！）。

---

## 三、P0-3：特权弹窗 `UICombinationPack.cs` 彻底对齐异族大富翁原件（`09_r10_privilege_fullscreen.png`）+ 压平连续 >50ms 帧
1. **关闭按钮换原生件**：像 `UICombinationPack.FishingGame.cs:60-67` 一样，将 `mGoBtnClose` 替换为 `Assets/Res/UI/Spirits/Common/Shared/img_cm_zhizuo_guanbianniu.png`（暖金棕圆钮，彻底干掉刺眼白圆黑粗叉 `X`！），关窗 `mFishingRodUndo` 还原。
2. **上下屏柔边过渡 + 下半屏真正用原生冬夜暗金纹饰底板**：
   - 参考 `UICombinationPack.ShopScene.cs`（异族大富翁 `09_r10_privilege_fullscreen.png`）：下半屏真正复用原生 `Common_Bg_tips1`（深蓝暗金纹饰底板，不要用纯黑平板框 `Common_frame_blackBg` 露出四周蓝缝！）；
   - 上半屏动态视频容器 `CannonPrivilegeHeader` 高度稍微往下延展 30px 与下半屏叠交，加 `RectMask2D.softness = new Vector2Int(0, 140)` 叠加一层底部向上渐隐的深蓝渐变遮罩（`GradientWhiteLeft` 旋转 90° 染 `#0E172AFF`），**彻底消除 `y=700` 一刀水平硬切**！
   - 倒计时 `mTextTime` 加清晰柔和的深海蓝圆角胶囊底板；副标题与铭牌均走 `Text__Text.tsv`（含 `cn/en/de`）。
3. **第三档返场皮肤格真正克隆原生 `ItemUnitView`（`mFishingRodSkinItem`）**：
   - 不再在 `UICombinationPack.cs` 手搓 `NewNode`/`NewLocalImage`/`NewText` 塞黑底竖全身小人！
   - 复用 `mFishingRodSkinItem`（原件 `ItemUnitView`），给 `Item 9820094` 配一张**带暖夜背景的精致方框人物半身特写头像图**（从 `特权背景_首帧定稿.png` 裁切白发黑丝女炮手脸部+上半身+冰晶炮的高清方形头像 `XmasCannon_Outfit_Icon_9820094.png` 256×256 注册给 `9820094.DKIcon`），在金柱中用原生 `ItemUnitView` 优雅呈现，品质金框与 `×1` 完全遵循原生组件规范！
4. **修复三柱文字越界与孤字断行**：
   - 收窄各柱文本框有效宽度至柱内金线以内（距左右金线各留 ≥14px），启用 `BestFit` + `WrapWords`（参考 `UICombinationPack.EvoLab.cs`）：
     - 彻底消除第一/二柱 `炮手等级 +5`、`炮手等级 +10` 撞出柱体右金边；
     - 炮弹与能源写成两行或紧凑单行（如 `炮弹 ×300` / `能源 ×1`，或字号适当收至 `24~26` 单行完整装下），**绝不把 `×1`/`×2` 孤立甩到下一行！**
     - 第三柱 `圣诞炮手返场皮肤` 字号适当微调，左右距金边留白充足！
5. **消除特权弹窗打开时连续 4 帧 >50ms（压至 ≤2 帧）**：
   - 在 `UIXmasCannon.WarmPoseAssets()` 时一并调用 `MediaPlaybackUrlResolver.ExtractOnceAsync(privilegeVideoPath).Forget()` 提前预解 `PrivilegeHeaderLoop.mp4`，避免打开特权弹窗首帧同步 IO 解压导致连续 4 帧卡顿！复测 `特权` 录屏确认 `连续超过50ms最长帧数 <= 2`！
6. **补齐错题 7 实机证据**：实拍特权弹窗 **未购态 + 模拟购买第 1 档后的「已购置灰禁点态」 + 关闭/切回后不污染其他窗口的复原态**，以及 **德语版特权弹窗**！

---

## 四、P0-4：修复齐射状态条、击沉态结算与连击 HUD
1. **顶部齐射状态条 (`SalvoBadge`)**：
   - 补强底板不透明度：`SalvoBadge/ClockBg` 用 `Common_frame_blackBg.png` 染 `#08162CE8` + 细亮青外框描边（`#58D8FFAA`），绝不透明隐身；
   - `TXT_XmasCannon_SalvoBoost` 加上「齐射中 · 」前缀（CN：`齐射中 · 伤害×3 射速×3`；EN：`Salvo · DMG×3 Rate×3`；DE：`Salve · DMG×3 Rate×3`），把 `Boost` 和 `Time` 紧凑排列在胶囊内，右侧 `00:16` 稳稳落在暗蓝胶囊内不糊在红船帆上！
   - **击沉态（`CANNON_TARGET_SUNK`）隐藏 `SalvoBadge`**（`salvo >= 0 && !sinking`），让击沉横幅干净独享飞艇区！
2. **击沉横幅下方两行衬底 + 右翼微左移**：
   - 给 `Settlement/LastHit` 和 `Settlement/Detail` 背后加一条半透明深色渐隐底条（`GradientWhiteLeft` 或 `common_gradient.png` 染 `#091322CC`），彻底解决在红白骷髅船帆上撞色模糊；
   - 整个 `Settlement` 中心从 `x=336`（1080p `672`）微左移 12px 至 `660`，让右翼离屏幕右边缘留足呼吸缝！
3. **连击 HUD (`LiveCombo`) 恢复清晰档位标与高对比度**：
   - 保留推币机原生 `ContNice / ContGreat / ContFantastic / ContFantasticS+` 各档节点及动画特效，**不要硬拆 `ContGreat` 的 `Layout/Num2` 改父节点**；
   - 确保档位名称清晰可见（或紧贴连击上方/内嵌推币机原件的档位艺术字），`伤害 +5%/+10%/+20%` 改为高对比暖金白字 `#FFE99E` + 深棕黑粗描边 `#1A0E06`（`stroke=2.5`）并配极淡暗衬，彻底解决暗粉字糊在亮光背景上看不清的问题；
   - 3 秒倒计时进度条补清晰暗底槽（`#0C182AD8`），一眼看清剩余续连时间！
   - 补交 **`R3_连击四态对照.png`**（实机截出 Nice / Great / Fantastic / S+ 跨档 + 倒计时即将归零淡出 四格实机图）！

---

## 五、P0-5：排行榜满数据 + 跨页名词统一 + P1 排版收口
1. **排行榜造满数据（禁止空态交卷！）**：
   - 在 6870 本地服通过脚本/GM 模拟至少 **5 名不同测试玩家** 上榜（给 5 个测试号分别发炮/加分到日榜与总榜），重拍主屏左上 **3 行满态 + 本人排名** 与 `UIRank` **前三领奖台满人 + 下方多行列表**，彻底消除「虚位以待」和空白列表！
   - 排查 `UIRank` 领奖台背景：核查 `Rank__RankCfg.tsv` 中 `105130`/`105131` 是否有可配置背景/图标字段避免航海船舵；若舵轮与默认头像是 X3 全局通用 `UIRankTemplate_New.prefab` 硬编码公用资产（动了会影响全游戏 28 个活动），在报告里注明源码/prefab 路径并给 1~3 名测试号设置非海盗通用头像！
2. **统一跨页名词口径（消除错题 12）**：
   - 主屏左上榜入口与 `UIRank` 内页标题统一：`Rank__RankCfg.tsv` 中 `105130` 叫「今日榜」（或 `今日积分榜`）、`105131` 叫「总榜」（或 `总积分榜`），`UIRank` 标题统一叫「活动积分榜 / 排行榜」，与主屏「总积分」完全一致，不再一边叫「总积分」一边叫「伤害排行」！
3. **主界面 P1 四项精修**：
   - `Top/TitleStrip`：增强暖金棕横幅底带饱和度与上下渐隐金线，副标题加极淡暗底渐变托底更清晰；
   - `ScoreHud`：保留/补强推币机原件上下渐隐金线横幅底托（居中对齐小炮图标 + 千分位数值，不再紧贴左缘），并把 `Rewards` 下移 16px（1080p）拉开 `70.00%` 与下方「奖励」图标间距；左列 `Withdraw / Rank / LuckyHud / ScoreHud / Rewards / Wallet / Close` 左边缘严格统一在 `x = 24`（1080p）；
   - 左下 `Controls/Wallet`：底板加深至 `#142342C8` 配柔细亮边，炮弹图标左内边距 ≥12px（1080p）不再贴框边；
   - 右列：齐射按钮保持 `(994, 1272)` `136×136` 不动，将 `SalvoCount` (`×21`) 移至外圈右上清晰不骑压金环；炮手头像 `Lv.30` 胶囊微下移 6px（1080p）不压绿色经验环底缘！

---

## 六、P0-6：补齐 `ActvOnline` 配置与缺失实机图 + R3 新版音效表
1. **`gdconfig/tsv/ActvOnline__ActvOnline.tsv` 行 `10072513`**：
   - 补齐 `ActvRule`（指向规则 key `TXT_XmasCannon_RulePlay`）、`ActvDesc`（指向副标题 `TXT_XmasCannon_Subtitle`）；核查 `MailID` 与 `GroupId`（如排行榜/结算邮件模板用现役通用活动奖励邮件 ID，若 `GroupId` 需待圣诞总排期合入再填，在报告写明原因不乱挂黑五旧组！）。
2. **输出全套 R3 验收交付到 `D:\KB_录屏过程稿\_D盘直写\圣诞打飞艇_Stage4_20261214\R3_验收交付\`**（1080×1920 原生截屏）：
   - `R3_01_待机对照.png`（满 3 行榜 + 统一炮弹图标 + 精修左列/钱包/右列）
   - `R3_02_击沉对照.png`（击沉态无齐射条 + 副文暗衬底 + 横幅右翼留白）
   - `R3_03_齐射连击对照.png`（高对比齐射中胶囊 + 清晰档位/加成/倒计时连击）
   - `R3_03b_连击四态对照.png`（Nice / Great / Fantastic / S+ 跨档 + 倒计时淡出四格）
   - `R3_04_特权弹窗对照.png`（原生棕金关闭钮 + 柔边视频过渡 + 冬夜暗金底板 + 原生 `ItemUnitView` 皮肤头像 + 三柱不越界不孤字）
   - `R3_04b_特权状态验证.png`（未购态 / 单档已购置灰禁点态 / 德语特权弹窗 / 切回复原态 四联）
   - `R3_05_英德语对照.png`（英/德双语 0 中文残留、0 德语回落英文！）
   - `R3_06_规则三页签.png`（玩法介绍 / 幸运大奖含本艘中奖记录或幸运值 / 奖励说明 三联）
   - `R3_07_排行榜满态.png`（今日榜满 5 人列表 + 总榜满 5 人列表）
   - `R3_08_获取途径双联.png`（冰晶炮弹获取弹窗含完整名称描述 + 齐射能源获取弹窗/补给点击）
   - 补录 1080p 带声视频：`02_击沉_优化.mp4`、`03_特权与自动炮击.mp4`（验证连续 >50ms ≤2 帧）
   - `hud_repair_矩形检查.json`（含在航 / 击沉 / 齐射连击 / 英文 / **德语** 全部 5 态 `passed: true` + `boardScale=1.0` + `textScaleExceeded=[]`）
   - `性能对比统计.json`（确认含特权在内所有场景 `连续超过50ms最长帧数 <= 2`）
   - `12音效对齐表.json`（R3 新版实测，确认 `ship_sink` 等全部 12 音效均有实战触发记录与对齐验证）

---

## 七、硬性守则
- 只改 worktree `E:\X3Worktrees\xmas-cannon-nikke-df-20261212`（分支 `feature/xmas-cannon-nikke-df-20261212`）；离线全量编译 + 本地 `ExportTable.py` 全 0 错，推送远端分支（**MR `!7210` 保持 Draft 不合，不碰 `!6206`/beta/iGame/Jenkins**）。
- 防撞锁：`x3_agent_queue.py acquire --who XmasCannon-AgyR3 --runtime codex`，每 10~15 分钟心跳，Unity 最小化不抢前台；结束跑 `restore_stage4.py` 逐字节还原主仓、关 Unity/6870 并释放锁。
- 磁盘护栏：中间帧放 D/E 盘并压完即删，三盘严守 <3G 暂停、<1.5G 停机还原。
- 报告写入 `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\实机落地_Unity\Stage4_AgyR3_报告.md`（不写自评字样）。
