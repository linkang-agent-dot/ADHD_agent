先读错题本：`C:\ADHD_agent\KB\方法论\活动程序开发\X3活动UI复刻换皮错题本.md`（16 条全读）、复用清单 `Prefab复用清单_1215验收.md`、最新用户原话台账 `用户原话台账_1215验收.md`（新增 U15、U16 两条用户亲手截图指出的 P0 问题）。

# 派单 R2（agy · 原生 1080×1920 超清 UI 升级 + 7 处精细排版 + 特权弹窗动态循环视频接入）

> R1（`ccff66c09fb`）成果已审：性能大幅提升（录屏齐射 47fps / P95 25.5ms，击沉 53.5fps / P95 18ms）、134 连击与断连淡出、05 NIKKE 对照、双榜/英文切换、12 音效触发、三态 0 碰撞全部跑通。
> **本轮 R2 聚焦用户亲手截图指出的两个最高优先级 P0 缺陷（U15 整屏发糊+排版粗糙、U16 特权弹窗纯黑底贴小人），全部对照预期效果图彻底根治！**

## 〇、先看预期效果图与用户截图（本轮唯一视觉基准）
先打开以下图片对照：
1. 用户截图 1（主界面发糊+排版）：`C:\Users\linkang\.gemini\antigravity-cli\brain\2566a59c-e21f-4cf5-ab9f-8bb9b2defaf2\.user_uploaded\uploaded_media_1797256027633.jpg`
2. 用户截图 2（特权黑底）：`C:\Users\linkang\.gemini\antigravity-cli\brain\2566a59c-e21f-4cf5-ab9f-8bb9b2defaf2\.user_uploaded\uploaded_media_1797256916655.jpg`
3. 主界面预期效果图（540×960 布局示意，实机按 1080×1920 超清渲染）：
   - `D:\KB_录屏过程稿\_D盘直写\圣诞打飞艇_Stage4_20261214\预期效果图\预期效果图_01_正常在航待机.png`
   - `D:\KB_录屏过程稿\_D盘直写\圣诞打飞艇_Stage4_20261214\预期效果图\预期效果图_02_击沉结算.png`
   - `D:\KB_录屏过程稿\_D盘直写\圣诞打飞艇_Stage4_20261214\预期效果图\预期效果图_03_齐射与连击.png`
4. **特权弹窗预期效果图（必看，严格按此落地）**：
   - `D:\KB_录屏过程稿\_D盘直写\圣诞打飞艇_Stage4_20261214\预期效果图\预期效果图_04_特权弹窗.png`
   - 参照真机样本（异族大富翁 R10 特权窗）：`E:\KB_录屏过程稿_fromD\异族大富翁实机录屏_R3_20261202\r13_v51_r9_native_live\r9_shots\09_r10_privilege_fullscreen.png`

---

## 一、P0 根治：主界面从 `540×960 × 2.0` 升级为原生 `1080×1920`（`localScale ≈ 1.0`）1:1 超清渲染

### 根因
目前 `CannonBoard.sizeDelta = (540, 960)`，运行时把 `mBoard.localScale` 强拉成 `2.000`。导致所有 `TFWText` 按 `10~14px` 生成低分字体贴图后再双线性放大 2 倍，整屏文字与描边发虚发糊；而 `CoinPusher` 克隆件先缩 0.5× 再拉大 2.0×，画质损失严重。

### 最稳零回归方案（必须采用，保证 175 帧 0.00px 炮口追踪与弹道 100% 不偏移）
1. **`CannonBoard` 升级为 `1080 × 1920`**：
   - `XmasCannonWindowBuilder.cs`：`logicalRect.sizeDelta = new Vector2(1080, 1920)`；
   - `UIXmasCannon.cs`：`scale = Mathf.Min(mViewport.rect.width / 1080f, mViewport.rect.height / 1920f)`（1080p 屏幕下严格 `1.000`！）。
2. **战场层 `BattleStage` 保留 `540×960` 逻辑空间（零风险不改弹道/炮口/弱点公式）**：
   - 在 `CannonBoard` 下建一个 `BattleStage`（`sizeDelta = (540, 960)`, `localScale = (2, 2, 1)`, 居中锚点 `0.5, 0.5`），把战场渲染与手势层（`VideoDecoder`, `BackgroundOld`, `Background`, `Playfield`, `OcclusionOld`, `Occlusion`, `Aim`, `Sight`, `Art`）挂在 `BattleStage` 下（仍保持各自 Sub-Canvas 动静分离！）；
   - `XmasCannonAimInput` / `CurrentMuzzle` / `UpdateTargetVisual` / `UpdateFlights` / `mWaterEffects` / `mSightEffects` / `WeakPosition` 统一以 `mBattleStage`（540×960）为坐标参考，**所有经过验证的炮口轨迹、弱点椭圆、弹道曲线、遮罩 shader 0 偏移、100% 保持 0.00px 精度！**
   - 仅将 `WeakProgressBg` / `WeakProgress` / `PointFlight` / `mWeakBreakLabel` / `RewardFlight` 放在 `CannonBoard`（1080×1920）层上，按 `PositionUI(rect, pos540 * 2f)` 渲染，连战斗飘字和弱点数字都变成 1080p 超清锐利！
3. **所有 HUD / UI 节点原生建在 `CannonBoard`（1080×1920, `localScale = 1.0`）**：
   - `XmasCannonWindowBuilder.cs` 读取 `XmasCannonLayout.json`（仍可用 540×960 逻辑坐标写或乘以 `UiScale = 2f` 构建，推荐在 Builder 里对 UI 节点自动按 `×2` 展开到 `1080×1920`：`x*2, y*2, width*2, height*2, fontSize*2, stroke*2`，但注意 `Outline.effectDistance` 适当收细至 `1.8~2.5px` 避免 1080p 下描边过粗！）；
   - **`TFWText` 原生超清字号**：正文 `22~28px`、副标题 `26~28px`、大标题 `52~64px`、`BestFit` 范围同步 `×2`，**严禁再出现 `localScale > 1.01` 拉伸文本！**
   - **`CoinPusher` 克隆原件（`Return`/`ContAward`/`Lucky`/`LiveCombo`/`Title`/`Subtitle`/`BtnHelp`）**：全部在 1080×1920 下以真实原生尺寸（`localScale ≈ 0.8~1.0`）摆放，彻底恢复推币机原件的 1080p 清晰度！
   - `UIItemTemplate`（左侧奖励格）在 1080p 下缩放比从 `~0.4` 提到 `~0.82`，道具图标和原生 `×914` 数量瞬间变清晰锐利！

---

## 二、P0 精修：主界面 7 处排版彻底对齐预期效果图

全部按 1080×1920（括号内对应 540×960 逻辑值）统一精修：
1. **左列笔直一条左对齐基准线**：
   - 标题底板、副标题、撤离倒计时、排行榜、幸运大奖、总积分卡、奖励栏、左下炮弹卡、左下返回，**左边缘全部严格对齐 `x = 24`（540p 的 `x = 12`）**，消除参差不齐！
2. **排行榜动态收高（消除 1 人时的空黑框）**：
   - 修改 `UIXmasCannon.Visuals.cs` 的 `SetRankHeight(int rows, bool inTop)`：根据实际显示的行数（`visibleRows = rows + (inTop ? 0 : 1)`，最少 1 行），动态计算并设置 `Rank/Backing` 的高度与中心 Y，以及 `Rank/BottomLine` 的位置；当只有 1 人上榜时，底框紧贴第 1 行下方留 10px（1080p）收口，绝不留一大块空黑框！
3. **顶部齐射状态条加半透明暗底胶囊（不压红帆骷髅头）**：
   - `SalvoBadge/ClockBg` 换 `Common_frame_blackBg.png`（`kind="slice"`）染深蓝暗底 `#0A182EDB`，宽度收紧包住「齐射中 · 伤害×3 射速×3   00:22」（540p `x=175..520, y=108..134`，即 1080p `x=350..1040, y=216..268`），`Boost` 和 `Time` 紧凑排在同一胶囊内，高对比清晰醒目！
4. **标题条底板 `Top/TitleStrip` 右端柔和渐隐**：
   - 去掉生硬的上下截断直线盒感：用 `GradientWhiteLeft.png`（左实右透渐隐）做主体暖金棕底条，上下两条 1px（1080p 2px）暖金线也用 `GradientWhiteLeft.png` 染 `#E6B86ACC` 同步向右自然渐隐消失，跟 `用户截图_推币机标题说明.png` 一样高级！
   - 副标题描边在 1080p 下改为细净 `stroke = 2px`（等效 540p 1px），字体清晰不发毛不糊成团。
5. **左下角炮弹区紧凑亮堂**：
   - 炮弹图标 + 数量紧跟在「冰晶炮弹」下，`+` 按钮拉近至数字右侧合理间距（不要中间留一大块空洞）；
   - `Controls/FreeBg` 染亮堂柔和的深海夜蓝 `#203F7AE0` 配清晰亮暖白金字 `今日免费 10/10`（不要暗灰发死）。
6. **右列细节精修**：
   - 换装头像下的 `Lv.15` 加一块小半透明暗底圆角胶囊，居中贴头像底缘清晰可读不压绿环；
   - 齐射按钮保持 `(497, 636)` `68×68`（1080p `(994, 1272)` `136×136`）不动！右上角 `SalvoCount`（如 `×118` 三位数）加宽文本框并微调左移 4px（1080p 8px）确保三位数绝不贴屏边或糊成一团；
   - 血条文字在 1080p 下 `fontSize = 24`、`stroke = 2.2px` 纯深棕黑描边，锐利易读。
7. **连击 `LiveCombo`（1080p 原生精度）**：
   - 确认 1080p 缩放下 `ContNice`/`ContGreat`/`ContFantastic`/`ContFantasticS+` 的「伤害 +5%/+10%/+20%」清晰位于数字下方、绝不与「连击」两字挤叠，且不压人物脸与左下炮弹卡。

---

## 三、P0 新需求：特权弹窗接入 5 秒无缝循环动态视频 + 冬夜深蓝原生底板（U16）

### 已生成并审片通过的成品视频（直接使用，不重生成）
- 无声 5 秒无缝循环 MP4（1280×720 H.264 yuv420p, 1.67MB）：
  `E:\CodexTemp\xmas_cannon_stage4\privilege_video\PrivilegeHeaderLoop.mp4`
- 同构图首帧垫底图（防止打开弹窗前 1 帧黑闪）：
  `D:\KB_录屏过程稿\_D盘直写\圣诞打飞艇_Stage4_20261214\预期效果图\特权背景_首帧定稿.png`

### 工程接入要求（严格对照 `预期效果图_04_特权弹窗.png` 与异族大富翁 `UICombinationPack.ShopScene.cs`）
1. **资产入库与 DisplayKey**：
   - 复制 `PrivilegeHeaderLoop.mp4` → `client/Assets/Res/Video/VideoRes/XmasCannon/PrivilegeHeaderLoop.mp4`（参考同目录已有视频的 `.meta` 与 DisplayKey 注册方式，加 `DK_XmasCannon_PrivilegeVideo`，并同步检查 `BuildConfigValidatorSettings` 白名单及 `AutoScanner`）；
   - 复制 `特权背景_首帧定稿.png` → `client/Assets/Res/UI/Spirits/XmasCannon/XmasCannon_PrivilegeHeader.jpg`（压缩为高质量 JPG 1280×720，做首帧静态垫底图，视频出首帧前无黑屏！）。
2. **`UICombinationPack.cs` 视觉升级（彻底干掉纯黑底 `Color32(25,20,14)` 与孤立小人！）**：
   - **下半屏背景**：不要把 `FindChild("Bg")` 和 `Animation/Content` 涂成死黑！参考异族大富翁 `UICombinationPack.ShopScene.cs` 做法，使用原生冬夜深蓝暗金纹饰底板（如 `Common_Bg_tips1` 或保留/重染原生 `Content` 精致深蓝底板 `#101A30` 带暗金边框），承托蓝/紫/金三根柱子与底部「一键全购」按钮！
   - **上半屏动态视频头图（`1080 × 700` 左右，锚顶铺满，对应 0~36.5% 屏高）**：
     - 建 `CannonPrivilegeHeader` 容器（锚顶 `1080×700`，挂 `RectMask2D` softness `(0, 96)` 底部柔边融入下方深蓝底板，参考 `FishingRodHeader`！）；
     - 内放静态垫底图 `XmasCannon_PrivilegeHeader`（等比 cover 铺满，左偏微调保证人物居左中、右侧夜空留白）+ 嵌入 `VideoRoot.prefab` 播放器节点，调 `RVideoPlayer.PlayEmbedVideo` 循环静音播放 `PrivilegeHeaderLoop.mp4`（`m_IsLoop = true, m_Mute = true, m_PauseBgm = false, m_NeedRelease = false`），首帧就绪后显示动态视频覆盖垫底图！
     - **关窗 `OnHidden()` / `RestoreFishingRodScene()` 必调用 `RVideoPlayer.HideEmbedVideo` 停播释放，并还原所有节点可见性，绝不泄漏视频解码器或污染其他组合礼包！**
   - **右上留白区排版（严格对齐 `预期效果图_04_特权弹窗.png`，绝不挡人物脸和炮身！）**：
     - 标题 `mTextTitle`（「炮手特权」）：金色大字居右上区域（如 `x ≈ +180, y` 对齐顶部），避开最右上关闭钮 `X`；
     - 倒计时 `mTextTime`：深海蓝圆角小胶囊居中位于标题正下方；
     - 副标题说明条（半透明深蓝底条）：放在右侧中段极光夜空处（两行紧凑文案，走 `Text__Text.tsv` 新建/复用中英文 key，绝不写死中文！）；
     - 返场皮肤铭牌（暖金细框暗底）：放在副标题下方、柱顶上方右侧空区（「返场皮肤 · 圣诞炮手（黑丝）」走多语言 key）；
   - **金柱返场皮肤格升级**：把第三柱里的裸贴黑框小图 `mCannonReturningOutfit` 升级为带精致品质金框（或克隆原生 `ItemUnitView`）的道具格，清晰美观！

---

## 四、性能最后微调（冲刺纯运行 P95 ≤ 45ms）
- 检查 R1 中「30 级炮手纯运行齐射 P95 = 52.59ms」的尖峰来源（如 `R1_纯运行计时` 里每 ~180ms 一次 46~96ms 抖动，疑似每批 `SendFire`/`OnFire` 触发 `RepaintRewards` 或 `OnMiniRank` 或 `Audio` 加载或红点刷新），做针对性轻量优化并复测纯运行 + 录屏帧时间。

---

## 五、实机全量取证（输出到 `D:\KB_录屏过程稿\_D盘直写\圣诞打飞艇_Stage4_20261214\R2_验收交付\`）
1. **检查 `R2_验收交付\hud_repair_矩形检查.json`**（适配 1080×1920 坐标系，同时断言所有文本节点 `lossyScale` 均 ≤ `1.05`，证明 1:1 超清无 2× 拉伸！在航/击沉/齐射连击三态全 `passed: true`）；
2. **「预期效果图 | 1080p 超清实机图」并排对比图（每张均须 1080×1920 原始分辨率截屏，绝不先缩 540 再放回！）**：
   - `R2_01_待机对照.png`（左：预期效果图 01｜右：1080p 超清在航实机）
   - `R2_02_击沉对照.png`（左：预期效果图 02｜右：1080p 超清击沉实机）
   - `R2_03_齐射连击对照.png`（左：预期效果图 03｜右：1080p 超清齐射+连击实机）
   - `R2_04_特权弹窗对照.png`（左：`预期效果图_04_特权弹窗.png`｜右：1080p 实机动态视频特权弹窗截图！另截 2 张隔 1.5s 的特权弹窗帧拼图 `R2_04b_特权视频动态验证.png` 证明视频真的在播动！）
   - `R2_05_英德语对照.png`（英文 + 德语 1080p 超清实机并排）
   - `R2_06_弹窗四联.png`（规则/今日榜/总榜/获取途径 1080p 实机）
   - `R2_07_清晰度局部放大对比.png`（同位置裁块 1:1 放大对比 R1 540p×2 糊图 vs R2 1080p 超清图：标题副标题/血条/总积分/左下炮弹/右列齐射）
   - 同步更新 `对比\10_界面修复对照.png`（修前炸屏 vs R2 1080p 超清修后）
3. **带声实录更新**：
   - `视频\03_特权与自动炮击.mp4`（重录！展示新版动态视频背景特权窗播放 4 秒+全购+自动炮击扣弹全过程）
   - `视频\01_齐射_优化.mp4`、`视频\04_连击_优化.mp4`（1080p 超清版复录 1 条即可覆盖清晰度+连击+齐射+性能）
   - `性能对比统计.json`（纯运行 + 录屏帧时间复测）
4. **本地服活动检查**：确保 6870 上 `10072513` 活动实例剩余时间仍覆盖到明早 12-15 12:00 以后（不够就续期/重部署）。

---

## 六、工程守则（同 R1）
- 只改 worktree `E:\X3Worktrees\xmas-cannon-nikke-df-20261212`（分支 `feature/xmas-cannon-nikke-df-20261212`）；离线全量编译客户端 + Editor + 服务端 + 本地 `ExportTable.py` 全 0 错，推送远端分支（**MR `!7210` 保持 Draft 不合，不碰 `!6206`/beta/iGame/Jenkins**）。
- 动主仓/共享 Unity 前跑 `x3_agent_queue.py acquire --who XmasCannon-AgyR2 --runtime codex --resource unity/main_repo`，每 10~15 分钟心跳，**启动 Unity 务必最小化不抢前台**；结束前跑 `restore_stage4.py` 逐字节还原主仓、关 Unity/6870 并 `release --who XmasCannon-AgyR2 --resource all`。
- 三盘护栏（现 C 8.06G / D 12.39G / E 11.2G）：**注意 C 盘只有 8G，录屏原始帧序列务必放到空间最多的 D 盘或 E 盘临时目录，压成 MP4 后立即删除原始 JPG 帧！** 任一盘 <3G 暂停清理，<1.5G 停机还原。
- 禁止自评字样；报告写入 `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\实机落地_Unity\Stage4_AgyR2_报告.md`。
