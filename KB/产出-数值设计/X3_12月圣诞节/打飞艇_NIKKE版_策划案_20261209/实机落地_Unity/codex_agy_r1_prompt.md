先读错题本：`C:\ADHD_agent\KB\方法论\活动程序开发\X3活动UI复刻换皮错题本.md`（16 条全读），再读复用清单 `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\实机落地_Unity\Prefab复用清单_1215验收.md` 与用户原话台账 `用户原话台账_1215验收.md`。

# 派单 R1（agy 接手 · 预期效果图对照修复 + 性能根治 + 阶段 B 实机全补齐）

> 目标：在 12-15 09:30 用户真机验收前，彻底修完所有肉眼可见 HUD 瑕疵与性能掉帧，并重开满血测试船把所有未完成的实机录屏、并排对照图、12 音效音画核验一次性补齐。

## 〇、先看预期效果图（本轮唯一视觉基准）
用看图工具先打开以下 3 张预期效果图（540×960）以及你上一轮的实机图 `D:\KB_录屏过程稿\_D盘直写\圣诞打飞艇_Stage4_20261214\界面返工证据\00_修后正常在航.png`、`04_榜单幸运积分奖励.png`、`05b_已击沉换船.png`：
1. `D:\KB_录屏过程稿\_D盘直写\圣诞打飞艇_Stage4_20261214\预期效果图\预期效果图_01_正常在航待机.png`
2. `D:\KB_录屏过程稿\_D盘直写\圣诞打飞艇_Stage4_20261214\预期效果图\预期效果图_02_击沉结算.png`
3. `D:\KB_录屏过程稿\_D盘直写\圣诞打飞艇_Stage4_20261214\预期效果图\预期效果图_03_齐射与连击.png`（注：左下连击块只示意摆放区域，实机连击艺术字/特效继续用推币机原件 `LiveCombo` 的 `ContNice/Great/Fantastic/S+` 与粒子，不要改成普通方框）

参照原件图：
- `E:\CodexTemp\xmas_cannon_stage4\用户截图_推币机积分宝箱HUD.png`
- `E:\CodexTemp\xmas_cannon_stage4\用户截图_推币机标题说明.png`
- `D:\KB_录屏过程稿\_D盘直写\打飞艇三方对比页\参照\推币机2.0.mp4`
- `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏\`

---

## 一、HUD 排版与视觉精准修复（逐条根因已查明，照预期效果图改）

1. **彻底消除「总积分」与数字重叠（`UIXmasCannon.Hud.cs` + `XmasCannonLayout.json`）**
   - 根因：`ScoreHud/BuffItem` 克隆自 `CoinPusher.prefab`，父节点 `BuffItem` 上挂着 `VerticalLayoutGroup`（`UIXmasCannon.Hud.cs` 只禁用了子节点 `Layout` 的 `LayoutGroup`，忘了禁用 `BuffItem` 的 `VerticalLayoutGroup` 和 `ContentSizeFitter`），导致运行时 `Name(T=297~313)` 与 `Value(T=304~322)` 重叠 9px。
   - 改法：
     - 在 `LoadNativeHud()` 里禁用 `points` (`BuffItem`) 及其子节点上全部 `LayoutGroup` 和 `ContentSizeFitter`；
     - 放宽 `BuffItem` 卡片为 `w=96, h=52`，`ScoreHud` 移至 `(132, 312)`，`BuffItem` 偏移 `(-74, 4)`（左缘约 10px，右缘 106px，距宝箱圆框左缘 108px 留 2px 缝）；
     - `Name`（「总积分」）放 `(0, 14, 88, 18)`、`alignment = TextAnchor.MiddleCenter`、`max=13, min=9`；
     - `Layout` 放 `(0, -11, 90, 20)`，中心距 25px 彻底不碰；`Img` 放 `(-36, 0, 14, 14)`，`Value` 放 `(8, 0, 68, 18)`、`alignment = TextAnchor.MiddleLeft`、`max=13, min=8`；
     - 同步调整 `ScoreHudHit` 覆盖整个积分卡+宝箱区域 `(84, 314, 152, 72)`。

2. **修复标题条底板 `Top/TitleStrip` 不可见 + `?` 按钮换暖金框并紧贴标题右侧**
   - 根因：`CoinPusher.prefab` 的 `TitleBk` 默认 `m_IsActive: 0`，克隆后隐藏；且 `TitleBk` 原图带航海罗盘暗纹（防错题 9 残留）；`Top/RulesHit` 用无框白问号且写死 `x=243` 飘太远。
   - 改法：
     - `XmasCannonWindowBuilder.cs` 中当 `!node.hidden` 时显式 `gameObject.SetActive(true)`；
     - `Top/TitleStrip` 改为柔和暖金棕渐变横条（用 `Assets/Res/UI/Atlas/Public/GradientWhiteLeft.png` 染 `#3A2616D8` 配上下各 1px 暖金细线 `#E6B86ACD`，居中左对齐 `(128, 24, 240, 34)`，零航海罗盘暗纹，质感对齐 `预期效果图_01_正常在航待机.png`）；
     - `Top/RulesHit` 改用现役暖金八角框问号 **`Assets/Res/UI/Spirits/WonderGoddess/img_goddess_btn_help_sq.png`**，尺寸 `26×26`；
     - 在 `UIXmasCannon.Hud.cs` 中实现 `AlignTitleHelp()`：在 `LoadNativeHud()`、首帧及语言切换时，按 `Title.preferredWidth` 把 `Top/RulesHit` 动态定位到 `Title` 实际文字右缘 + 18px（最小 `x=136`，最大 `x=320`），并同步微调 `TitleStrip` 宽度包住标题与 `?`（中英文都紧凑贴合、绝不碰撞也不留大空洞）；
     - `Top/Subtitle` 保持 `y=56`，确保与 `Title`（`y=24, h=34` → 底缘 41）之间保留 ≥4px 净空。

3. **左下角「冰晶炮弹 + 今日免费」质感升级与间距收齐**
   - `Controls/FreeBg` 从刺眼纯蓝条 `#5965CF` 改为 `kind="slice"` + `Assets/Res/UI/HighQualitySprite/Common_frame_blackBg.png` 染深海夜蓝 `#1C3462DC`（柔和圆角，见预期效果图）；
   - 确保 `Controls/Wallet`(86,849,152,68)、`Controls/Currency`(72,825,112,14)、`Controls/Ammo`(79,846,82,22)、`Controls/AmmoIcon`(26,846,16,20)、`Controls/AmmoPlus`(142,842,28,28)、`Controls/FreeBg`/`Controls/Free`(86,870,134,17) 上下左右均保留 ≥2px 清晰间距，0 碰撞。

4. **血条文字可读性 + 右列间距 + 击沉横幅彻底避开左列**
   - `Health/Value`：`fontSize=13`, `outline="#1A1008"`, `stroke=1.8`，在亮黄绿血条上清晰锐利；
   - **齐射按钮 `Controls/Salvo` 保持 `(497, 636)`、`68×68` 不动**；`Controls/SalvoGlow` 改为 `58×58`（45° 旋转外接圆半径 41.0px，右侧 538 < 540）；`Controls/Auto` 上移至 `y=528`（`AutoIcon` 526、`AutoLabel` 558、`AutoAmount` 576 h=15 → 底缘 583.5，距旋转光环顶缘 595 足有 11.5px 间隙）；
   - `Settlement` 击沉横幅整体右移收紧至飞艇区中心 `x=336`（对齐 `预期效果图_02_击沉结算.png`）：
     - `Settlement/Victory` `(336, 236, 320, 60)`、`Settlement/Retreat` `(336, 236, 320, 64)`；
     - `Settlement/Wings/Left` `(186, 233, 48, 52)`（左缘 `162` > 左列右缘 `158`，彻底不压排行/幸运/奖励栏！）；
     - `Settlement/Wings/Right` `(486, 233, 48, 52)`（右缘 `510 < 540`）；
     - `Status` `(336, 235, 300, 38, fontSize=28)`、`Settlement/LastHit` `(336, 282, 340, 22, fontSize=14)`、`Settlement/Detail` `(336, 306, 340, 22, fontSize=14)`、`Settlement/Next` `(336, 330, 260, 20, fontSize=14)`；
   - 飞艇击沉下沉淡出期延长：`UIXmasCannon.cs` 中 `fade` 改为 `1f - Mathf.SmoothStep(0f, 1f, (elapsed - 1.50f) / 1.40f)`（到 2.90s 才完全淡出），横幅停留高光期飞艇持续在画面中倾斜下沉冒烟溅水花。

5. **升级矩形自动检查器 `check_hud_repair_rects.py`（堵住复合控件内部重叠漏洞）**
   - 将 `ScoreHud` 内部拆为独立组：`ScoreHud/BuffItem/Name`、`ScoreHud/BuffItem/Layout/Img`、`ScoreHud/BuffItem/Layout/Value`、`ScoreHud/Icon`、`ScoreHud/Txt`（仅 `BG/TopLine/DownLine/Frame/Bar` 允许与各自所属元素重叠）；
   - 同样检查 `Settlement` 显示态（击沉态）与左列（排行/幸运/积分/奖励）0 碰撞；
   - 要求实机导出在航态 + 击沉态 + 齐射连击态，检查器全部 **`passed: true`（0 出屏、0 碰撞、0 缺失）**！

---

## 二、性能优化根治（目标 ≥30fps，P95 ≤45ms，消除连续 ≥3 帧 >50ms 卡顿）

1. **UGUI 动静分离 Sub-Canvas（`XmasCannonWindowBuilder.cs`）**
   - 根因：整窗 200+ 节点共用唯一根 `Canvas`，每帧 `XmasCannonEffects.Advance` / `SalvoGlow` / 弹体标脏都会触发整棵 Canvas 全量重建。
   - 改法：在 `XmasCannonWindowBuilder.Build()` 中给 `Playfield`、`Occlusion`、`Sight`、`LiveCombo` 各添加独立 `Canvas` 组件（不设 `overrideSorting`，纯按兄弟顺序保持原有前后遮挡关系，不加 `GraphicRaycaster`），把高频重绘层与静态 HUD 彻底隔离！
2. **消除每帧 GC Alloc 与无效属性写脏（`UIXmasCannon.cs` / `UIXmasCannon.Hud.cs` / `UIXmasCannon.Visuals.cs` / `XmasCannonEffects.cs`）**
   - `UIXmasCannon.cs`：缓存 `mLastViewportSize`，仅宽高变化时才改 `mBoard.localScale`；`UpdateVideoSurface()` 缓存 `mLastVideoTex` 与 `mLastFlip`，未变不重复写 `RawImage.texture` 和 `material.SetFloat`；`UpdateTargetVisual()` 缓存每个弱点上次的 `remainingHits`，未变不写 `label.text`；
   - `UIXmasCannon.Hud.cs`：`RefreshNativeHud()` 缓存 `mLastNativePoints`、`mLastNativeProgressBp`（万分比整数）、`mLastNativePool`、`mLastNativeLang`，仅变化时才格式化字符串写 `TFWText.text`，待机和持续射击期间每帧 0 string GC！
   - `UIXmasCannon.Visuals.cs`：`mSalvoGlow` 仅在 `activeSelf` 时更新旋转；`mSalvoButton` / `mSalvoTime` 仅在按压或最后 3 秒脉动期才改 `localScale`；
   - `XmasCannonEffects.cs`：弱点弧段步数 `5 → 4`；仅当存在活跃水线/暗角/弱点/尾迹/炮口/粒子/准星时才调用 `SetVerticesDirty()`。
3. **消除录屏器自身造成的 GC 卡顿（`XmasCannonQaCapture.cs`）**
   - 把 `AddFrameRow` 里每帧 20+ 次无缓存反射改成 `static readonly FieldInfo/PropertyInfo/MethodInfo`；
   - 复用 `byte[]` 缓冲池（`ConcurrentBag<byte[]>` + `NativeArray<byte>.CopyTo(buf)`）替代 `GetData<byte>().ToArray()`（消除每帧 2MB GC 尖峰）；
   - 实机测两组帧时间写入报告：**① 纯运行（不触发 GPU 截帧，仅轻量记录 `Time.unscaledDeltaTime`）10 秒连续齐射** + **② 带音画录屏的连续齐射/击沉**，分别报告 avg FPS / P50 / P95 / 最长连续 >50ms 帧数。

---

## 三、音效补强与 12 音效逐项音画核验

1. `ship_sink.wav` 当前仅 0.58s（过裁），从原始 `E:\CodexTemp\xmas_cannon_stage4\sfx\ship_sink.mp3`（3.48s）重新用 ffmpeg 去首静音并保留约 2.35s 饱满爆炸+船体塌陷+水花尾音，更新 `client\Assets\Res\Audio\UI\XmasCannon\ship_sink.wav` 与 `gdconfig\tsv\Audio__AudioList.tsv`（ID `100416` 的 `Time` 改为 `2.35`），重跑 worktree 本地导表 `ExportTable.py`。
2. 实机录制阶段，确认 12 个音效（`100410`–`100421`）全部至少触发 1 次（补齐弱点击破、升级、连击跨档、奖励入栏、自动炮击开关、齐射开启、击沉），在 `XmasCannonQaCapture` 或独立钩子记录每次 `PlayCannonSound(effect)` 的 `ms` 时间戳，并与 `game.wav` 能量峰值比对，输出 **12 音效逐项音画对齐表**（ID / 音效名 / 触发画面事件 ms / 音频峰值 ms / 偏差 ms）。

---

## 四、本地服 6870 活动重部署（解决 22:49 到期 + 恢复 300,000 满血船）与清屏防干扰

1. 本地服 6870 原实例 22:49 到期且血量已撤离衰减到 ~2,139 HP 导致无法连击跨档。
2. 起 6870 后，先用 GM `GMDeployServerActivity 10072513 <now-60s> <now+36h>` 部署新满血活动实例（持续至 12-16 早上，保障明天 09:30 用户真机验收期间持续有效），并确认第 1 艘船 `maxHp = 300000`！
3. 录屏前给测试号跑 `skipallguide` + 关闭任何残留剧情对话窗口（防止 `05b_已击沉换船.png` 里那种「贝拉：啊呀」主线对话弹窗挡屏）。

---

## 五、实机全套证据交付（进 Unity 一次性收齐，必须自己看图确认）

统一输出到 `D:\KB_录屏过程稿\_D盘直写\圣诞打飞艇_Stage4_20261214\R1_验收交付\`，并同步更新 `对比\10_界面修复对照.png`：

1. **「预期效果图 | 实机图」并排对比图（每张均需亲自打开肉眼检查无误）**：
   - `R1_01_待机对照.png`（左：`预期效果图_01_正常在航待机.png`｜右：修后中文正常在航实机）
   - `R1_02_击沉对照.png`（左：`预期效果图_02_击沉结算.png`｜右：修后击沉横幅+飞艇仍在下沉实机）
   - `R1_03_齐射连击对照.png`（左：`预期效果图_03_齐射与连击.png`｜右：修后满血船齐射+高档连击实机）
   - `R1_04_英文待机.png`（英文切语言实机，验证标题+`?`动态贴合无重叠无裁切）
   - `R1_05_弹窗四联.png`（实机打开的 `UIRuleDesc` 玩法/幸运页、`UIRank` 今日榜/总榜、`UICombinationPack` 特权面板、`UIItemObtain` 炮弹来源四张实机截图拼图）
   - `对比\07_连击对照.png`（推币机2.0 vs 我们：出现 / 同档叠加 / 跨档 / 倒计时淡出 四格并排）
   - `对比\08_积分宝箱HUD对照.png`（推币机 `用户截图_推币机积分宝箱HUD.png` vs 我们修后局部放大并排）
   - `对比\09_击沉重做.png`（横幅入场 / 停留含尾刀行与下沉船体 / 奖励飞入 / 退场与新船进场 四格）
   - `对比\10_界面修复对照.png`（更新为：修前用户炸屏截图 vs 本轮修后正常在航图）
2. **完整带游戏声音实录（MP4 30fps + 48kHz AAC，无黑帧，无剧情弹窗挡屏）**：
   - `视频\01_齐射_优化.mp4`（满血船 ≥8 秒持续齐射，含普通→齐射开启→持续连射）
   - `视频\02_击沉_优化.mp4`（含击沉下沉→横幅→尾刀→奖励飞入→新船入场完整同一段；可先打残血再开录或连击段打残后接自动炮击击沉）
   - `视频\03_特权与自动炮击.mp4`（新号未购态→点自动炮击开特权面板→GM 模拟全购 `251304`→关弹窗→自动炮击开启+剩余时间+扣弹→手动关闭）
   - `视频\04_连击_优化.mp4`（满血船连击完整过程：出现 → 同档叠加 → 10 跨 Great → 30 跨 Fantastic → 60+ 跨 S+ → 松手 3 秒倒计时条走完淡出）
   - `视频\05_对照NIKKE.mp4`（NIKKE 原片 vs 我们原速并排：掩体→起身→首发→持续连射→停火蹲回，不加速不剪等待段）
3. **客观机检与遥测文件**：
   - `hud_repair_矩形检查.json`（在航/击沉/齐射连击三态全 `passed: true`）
   - `性能对比统计.json`（纯运行 + 录屏两口径的 FPS / P50 / P95 / 最长连续 >50ms 帧数）
   - `12音效对齐表.json`

---

## 六、硬性工程守则
- **分支与编译**：所有改动只在 worktree `E:\X3Worktrees\xmas-cannon-nikke-df-20261212`（分支 `feature/xmas-cannon-nikke-df-20261212`）；离线全量编译客户端 + Editor + 服务端 0 错，worktree 本地跑 `ExportTable.py` 0 错，推送远端分支（**MR `!7210` 保持 Draft，绝对不合、不碰 `!6206`/beta/iGame/Jenkins**）。
- **防撞锁与还原**：动主仓/共享 Unity 前先跑 `python C:\ADHD_agent\KB\方法论\tools\x3_agent_queue.py acquire --who XmasCannon-AgyR1 --runtime codex --resource unity --paths "*" --why "圣夜截击R1预期图对照修复与全量实机"`（以及 `main_repo`），长任务每 10~15 分钟 `heartbeat`；**结束前必须执行 `python E:\CodexTemp\xmas_cannon_stage4\restore_stage4.py` 逐字节还原主仓、关 Unity 与 6870、并 `release --who XmasCannon-AgyR1 --resource all`**。
- **磁盘护栏**：三盘（C/D/E）任一 <3G 暂停先清自己产生的原始 JPG 帧序列，<1.5G 立即停 Unity 并还原；录屏中间帧先放空间最多的盘，压成 MP4 后立即删除原始 JPG 帧。
- **用户已定事项绝不改动**（见台账 U01~U06；价格/数量/免费 10 发/金色雪花×1 占位保持现状）。
- **报告**：禁止在报告或图注里写「通过/终版/全闭环/0缺陷」这类自评词，只写客观实测数据与产物绝对路径；完整报告写入 `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\实机落地_Unity\Stage4_AgyR1_报告.md`。
