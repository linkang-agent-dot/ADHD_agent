# 钓鱼 3749 主界面场景（阿米娜站船尾·夜海）· 2026-11-10 在做

派单：leader linkang-7f；集成人 linkang-e8；制作 linkang-1f。

## 为什么要做
v2.6 定稿的主界面是「阿米娜站船尾甲板、夜海」大场景，但它只是运镜分镜概念帧（`KB\产出-数值设计\X3_11月黑五节日\钓鱼优化_效果图_20261105\运镜分镜\01_进入待机.png`），工程里没有成片；实机还是旧的坐码头视频。

## ☠ 关键事实（e8 11-10 给）
- 场景**不是分层图，是整屏视频**：UIActivityFishGame/VideoBackground 下 Poster（TFWImage）+ VideoRoot（RVideoPlayer.PlayEmbedVideo）。人物/竿/线/浮漂全在视频里，程序只在固定屏幕位置叠 4 个水花粒子。
- 交付 = **海报 1 张 + 视频 3 段**（1080×1920 / 24fps / ~8s / 静音）：待机循环、咬钩（播一次）、收线循环。
- 现役 V6：`Assets/Res/Video/VideoRes/FishingGame/AminaIndigo{Idle,Hooked,ReelLoop}V6.mp4` + `Assets/Res/UI/Sprite/FishingGame/AminaSeaUniform20261016/AminaIndigoPosterV6.jpg`。
- 新 DK：`DK_FishingGame_AminaStern{Idle,Hooked,ReelLoop}V7Video` / `DK_FishingGame_AminaSternPosterV7`；Display_Video/Path_Video + UI 海报 + tableResInfo 白名单（x3-dk-register）。
- 鱼篓是 UI 节点（不画进画面）；底部约 520px 是按钮区，别放脸/浮漂。
- 分支：从 !5327 tip 开自己 WT，资源+DK 一个 commit 交 e8；.cs / prefab 由 e8 改。

## 流程
1. `01_整图\`：gpt 出海报母版（ref=运镜01 构图 + R4 FINAL 服装 + Amina_render_style 画风 + Amina_face）→ 去鱼篓、核底部 520px → 与 v2.6 并排给 leader → 用户确认。
2. 海报定稿后当首帧出 3 段视频（循环段首尾同帧），选模型前读 x3-media `references/video-model-routing.md`。
3. 落库 DK → commit 交 e8。

## 决策
- 母版选主版不选 alt1：两张构图同，主版衬衫/竿更完整；alt1 留备选。
- 视频模型 = seedance 9:16（有角色脸，路由表 §1）；循环段首尾同帧。

- ☠ 海报构图必须叠 v2.6 的 UI 位置核：右侧收集目标列约占宽 86%~100%、高 10%~44%，浮漂/竿尖不能进；底部 520px 只放甲板和腿。

## 状态
- [x] 母版 2 张（task 20261110-200616-fe0a，`01_整图\整图母版.png` 选用、`_alt1` 备选；脸/手裁图验过）
- [x] 第1版去鱼篓（task 20261110-201213-dd01 → `02_海报\海报_去鱼篓.png`）——☠浮漂在宽90%会被右侧收集目标UI列挡，人物偏小 ⇒ 弃
- [x] **第2版（推荐）**（task 20261110-201547-63a8，ref=第1版+v2.6无批注+R4）→ `02_海报\第2版\海报_v2.png`；导出 `02_海报\AminaSternPosterV7_1080x1920.jpg`
- [ ] 并排图 `对比_v26_vs_V7海报.png` 已交 leader 7f → 等用户确认
- [ ] 3 段视频
- [ ] DK 落库

## 11-10 进度（1f 额度用尽，停在这）
- ✅ 海报第2版用户确认「推荐版本可以」＝定稿；路径已交 e8 先接静图（提醒水花粒子固定位置跟新浮漂≈宽80%/高33%挪）。
- ⏳ 视频未开工。现役规格（ffprobe V6）：h264 1080×1920 24fps；Idle **8.04s**、Hooked **2.63s**、ReelLoop **2.38s**（不是都 8s）。
- 下一步：①先 EDIT 海报出「收线关键帧」（竿大弯、线绷紧、浮漂被拉入水起水花、身体后仰握竿，其余不变）；②seedance 9:16：Idle 首尾=海报；Hooked 首=海报 尾=收线关键帧；ReelLoop 首尾=收线关键帧；prompt 带「不准加任何新物件」锁；③交前跑 `KB\方法论\tools\x3_video_luma_jumps.sh` + 循环首尾 MAD + 逐 0.5s 抽帧目检；④x3-dk-register 落 DK_FishingGame_AminaStern{Idle,Hooked,ReelLoop}V7Video / PosterV7，从 !5327 tip 开 WT，一个 commit 交 e8。下载一次一个。
- 11-10 22:01 恢复：收线关键帧 EDIT task 20261110-220103-5806 → `03_收线关键帧\`；待机循环 seedance task 20261110-220134-e80b（首尾双锁海报，8s，9:16）→ `04_视频\AminaSternIdleV7_raw.mp4`。咬钩/收线等关键帧验过再派。
- 11-10 22:07 收线关键帧定稿 = `03_收线关键帧\修正\收线关键帧_修正.png`（首版水花在宽90%被右侧UI列挡，EDIT 移到≈78%）→ 导出 `03_收线关键帧\AminaSternReelKey_1080x1920.jpg`。
- 视频：✅ Idle 已下载 `04_视频\AminaSternIdleV7_raw.mp4`（1080×1920/24fps/8.08s，带 aac 音轨→落库前去音轨，画面未验）。
  ⏳ Hooked（grfal `generate_video_208fd6f6_1794319586`，4s，首=海报 尾=关键帧）、ReelLoop（grfal `generate_video_b8f0df8f_1794319593`，4s，首尾=关键帧）**服务端已提交，下载被内存不足回收打断**——续做直接 `poll_grfal.py <id> 04_视频 <名>`，禁重新提交。下载后 ffmpeg setpts 缩到 2.63s / 2.38s、去音轨，再跑查跳变/首尾MAD/逐0.5s抽帧。
- 11-10 22:30 Idle 质检：亮度跳变 0 处；循环首尾 MAD 3.29（先例 3.39 过）；逐 0.5s 抽帧人物一致、无多余物件。☠ **seedance 出片比首帧约放大 1.1 倍**（首帧 vs 海报 MAD 25.6）⇒ 海报换成 Idle 第 0 帧（否则海报→视频切换会跳），三段若缩放一致就统一用视频帧当海报。
- 11-10 22:40 倍数方钮（leader 追加，规格 e8）：✅ `05_倍数方钮\img_fishing_multi_btn.png` 224×200 RGBA（2 倍图，按 1 倍 112×100 用）。做法：gpt 绿幕出（ref=开始钓鱼 `CommonNew/img_bm_anniu_jianding_2.png`）→ 出成 1.9:1 → `远航赛_任务框去角花_20261021\AI重出\chroma_cut.py --nine 56` 确定性抠绿 + 保两端裁中段到 224×200（中段横向均匀，裁中段无变形）→ despill（绿超出 -1.4）。verify_transparency 报 BORDER_OPAQUE = 铺满底板预期（SKILL 15za）。**九宫格建议 border L56 R56 T56 B56（2 倍图像素）**。无字、单常态，按下/置灰程序做。落点 `Assets/Res/UI/Spirits/FishingMultiBtn20261110/`，不注册 DK，png+meta 随视频同一 commit。对比图 `05_倍数方钮\对比_开始钓鱼vs倍数方钮.png`。
- 11-10 22:50 落库准备（未 commit）：稀疏 WT `C:\x3p-wt-fishing-scene-v7`，分支 `feature/fishing-scene-v7-20261110` @ !5327 tip `b0ddebcdebe`。
  - ☠ e8 已在 066ebed8cbb 自己注册了 `DK_FishingGame_AminaSternPosterV7`（Display/Path/DisplayKeyConfig const 都有，路径 `Assets/Res/UI/Sprite/FishingGame/AminaStern20261110/AminaSternPosterV7.jpg`）⇒ 我只**换 jpg 内容**（=Idle 第 0 帧，`06_落库\AminaSternPosterV7.jpg`），meta/guid 不动。
  - 已放入 WT：海报 jpg（新内容）、`Video/VideoRes/FishingGame/AminaSternIdleV7.mp4`（去音轨，crf27，8.04s，2.6Mbps）+ 新 meta、`UI/Spirits/FishingMultiBtn20261110/img_fishing_multi_btn.png` + meta（textureType 8，spriteBorder 56×4）+ 目录 meta。guid 三个全仓查重无重复。
  - 待：Hooked/ReelLoop 下载 → 缩时长去音轨 → 放 WT → Display_FishingGame 在 AminaSternPosterV7 条目后追加 3 条（exportCode 1，同 V6）、Path_FishingGame keys/values 在 AminaSternPosterV7 后同锚插 3 条 → `--pre-commit` 门禁 → 一个 commit 发 hash 给 e8。DisplayKeyConfig 视频 const 由 e8 加（它不让我动 .cs）。

## ✅ 11-11 交付（client 本地 commit，未 push；e8 cherry-pick）
- WT `C:\x3p-wt-fishing-scene-v7` 分支 `feature/fishing-scene-v7-20261110` @ b0ddebcdebe 之上：
  - `9e58a3a0a6e` 待机 AminaSternIdleV7（8.04s）+ 海报换 Idle 第0帧（e8 已有 DK，只换 jpg）+ 倍数方钮 FishingMultiBtn20261110（spriteBorder 56×4）+ DK_FishingGame_AminaSternIdleV7Video
  - `4cae4ce3861` 咬钩 AminaSternHookedV7（2.625s）+ 收线循环 AminaSternReelLoopV7（2.375s）+ 两个 DK
  - DisplayKeyConfig 三个 const 由 e8 合时加（先加门禁报「有常量没登记」）。
- 落库成片 = `06_落库\`（raw 在 `04_视频\`）。做法：seedance 4s 出 → `setpts` 缩到 V6 时长、crf27、去音轨。
- 验收：luma 跳变 Idle/Reel 0，Hooked 0.5s/2.0s 两处=大水花（设计内）；MAD 待机首尾3.9、待机→咬钩3.1~4.2、咬钩→收线4.1、收线首尾5.95；三段缩放一致；逐0.25s抽帧无多余物件。
- FINAL：海报/三段视频/方钮 = `06_落库\` + `05_倍数方钮\img_fishing_multi_btn.png`；其余（01_整图、02_海报第1版、03 首版关键帧）= 过程稿。
- 11-11 追加 存钱罐底座 → `..\存钱罐底座_20261111\img_fishing_piggy_base.png`（946×955，大富翁骰子台 EDIT 换钓鱼元素，台面对齐，叠金猪验证）；commit `57892c81a89`（Spirits/FishingPiggy20261111，不注册 DK，复用 UIMonopolyPigBanck Pig/bg）。☠抠绿：网兜围出的绿不连通边界 ⇒ chroma_cut 的「边界连通」漏抠；金色件改「全图强绿 + g>r 去绿 + 橄榄色成片(r<140,g≥0.88r)」三道。
- 三个 commit 顺序：9e58a3a0a6e → 4cae4ce3861 → 57892c81a89（WT `C:\x3p-wt-fishing-scene-v7`，均未 push，e8 cherry-pick）。
- 11-11 e8 已 cherry-pick 进钓鱼分支（本地）：30c49a70b99 / 72479c3f9a0 / 91a48c7de49；代码接三段 V7 + DisplayKeyConfig 三常量 + 倍数方钮 + 存钱罐底座。待 e8 实机：木锤×鱼篓遮挡、咬钩大水花贴右侧 UI 列是否挪锚点。WT `C:\x3p-wt-fishing-scene-v7` 保留未删（删前需用户确认）。
- 11-11 钓鱼猪返工（用户「猪得换成钓鱼风格猪」）：A 渔夫猪 / B 船长猪，`..\存钱罐底座_20261111\钓鱼猪\方案{A,B}_钓鱼猪_487x440.png`，对比 `..\存钱罐底座_20261111\对比_钓鱼猪方案A_B.png` → 等用户选。替换清单（prefab+cs grep）：只有 Pig/img=Modal02（487×440@y33）1 张；「3 档」=3 个存入礼包档位，不换猪图；Pig/bg=Modal01（已换）、Hammer=Modal03 沿用。
- 11-11 用户选 A 渔夫猪 → FINAL `..\存钱罐底座_20261111\钓鱼猪\img_fishing_piggy_pig.png`（487×440，despill+透明闸门过，白/黑/底座三底目检干净）；commit `119253b9db2`（Spirits/FishingPiggy20261111，不注册 DK，e8 按路径换 Pig/img，节点尺寸保持原 487×440@y33）。B 方案=废弃留档。e8 待 cherry-pick 共 4 个：9e58a3a0a6e → 4cae4ce3861 → 57892c81a89 → 119253b9db2。

## 11-11 晚 姿态重做（接手入口，leader linkang-44，制作 linkang-c6，额度用尽停在这）
- 为什么重做：用户看对照页说「钓鱼那两个姿态都不行」「不像」，并明确「跟人物大小没关系，主要是动作姿态有问题」⇒ **只重做咬钩、收线两个姿态**；构图 / 人物大小 / 天色 / 待机视频 / 海报 V7 第 2 版都不动。被否决：分层资源（linkang-00 核实场景=整屏视频，不需要分层）、按定稿构图整套重出、鱼篓透明图。
- 做法：以 `06_落库\poster_f0.png`（待机第 0 帧）为底做 EDIT，v2.6 定稿 `运镜分镜\05_收线.png` / `04_咬钩.png` 只当姿态参考；gpt 9:16 n=2。task json 在 `~\.claude\skills\x3-media\state\tasks\`。
- 过程稿目录：`D:\KB_录屏过程稿\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106\落地进游戏_20261110\主界面场景_20261110\07_姿态重做_20261111\`；对照页和并排图在同级 `并排对比_20261111\`（`钓鱼主界面_定稿vs成片_对照.html`，生成脚本 `make_html.py`）。
- 状态：
  - 收线 task 20261111-193613-81ed：✅ 已下载 `收线关键帧_v2.png`（主版，姿态到位，手/躯干放大查过无问题）+ `_alt1`（船舷上凭空多一块垫脚木 ⇒ 弃）。☠主版水花溅到画面右缘，会被右侧 UI 列挡。
  - 收线水花左移修正 task 20261111-193905-9ff8：grfal `generate_image_954bc424_1794397184`，19:41 已起后台 `poll_grfal.py` 下载到 `收线关键帧_v2_水花左移.png` / `_alt1`（轮询已 exit 0，应已落盘；接手时先 ls 确认，**禁重新提交**），两条都还没看。
  - 咬钩 task 20261111-193614-c0ad（grfal `generate_image_40310031_1794397104`）：轮询已 exit 0，应已落盘 `咬钩关键帧_v2.png` / `_alt1`，**两条都还没看**。
- **第一轮自检结论（20:40，linkang-c6 恢复开工）**：
  - 咬钩 v2 两条 = 废弃。姿态对，但人物被缩小一圈、双脚悬在船舷上方（没踩甲板），和待机接不上。☠原因=把 v2.6 定稿分镜当姿态参考喂进去，被它的小人物/构图带偏 ⇒ 姿态改用文字写，只喂待机第 0 帧一张。
  - 收线 v2 主版姿态到位；`_水花左移` 两条水花仍到宽约 86%（右侧 UI 列从约 84% 起），其中 `_alt1` 竿弧自然、主版竿梢折角生硬 ⇒ 以 `_alt1` 为底再收紧。
  - 第二轮：咬钩 v3 task 20261111-204304-5f16（已派，只喂 poster_f0，锁人物大小/脚位，水花宽 64%~82%）→ `咬钩关键帧_v3.png`；收线 v3 task 20261111-204305-b320（**json 已写、未派**，排在咬钩后，水花宽 49%~72%）→ `收线关键帧_v3.png`。
  - ☠后续出视频注意：这两张关键帧是从 poster_f0（seedance 已放大约 1.1 倍后的帧）改出来的，喂 seedance 当首尾帧会再被放大一次，和现役待机对不上 ⇒ 出片前先核缩放（必要时关键帧先缩回 1/1.1 再喂，或出片后裁回）。
- **第二轮结果（20:55，已交 linkang-44 → 等用户选）**：
  - 收线候选 A（推荐）`收线关键帧_v3_alt1.png`（水花约宽 52%~77%，在右列左侧，但比定稿小）；候选 B `收线关键帧_v2_水花左移_alt1.png`（水花大，到约 87%）。
  - 咬钩 v3（task 5f16）被 GRFal 内容安全**交付层拦**（前倾幅度大的背面姿态）；未用 grfal_rescue.py 捞桶（那是绕过平台审核）。改直立顶住姿态重出 = task 20261111-204537-af80 → 候选 A（推荐）`咬钩关键帧_v3b.png` / B `_v3b_alt1.png`：脚踩甲板原位、人物大小基本不变；前倾幅度比定稿小；水花在浮漂原位（约宽 81%，压右列边线，因为待机浮漂就在 80%）。
  - 四张手/躯干/竿线已原尺寸裁检，无多指/扭曲/多物件。对照页已重做（`并排对比_20261111\make_html.py` 可重跑）。
  - 待用户：两个姿态行不行 + 各选 A/B；待 leader/用户：咬钩水花是否左移到约 74%。视频未开工。
- **用户 11-11 定稿关键帧**：「钓鱼按推荐就行，长点OK的，不影响」⇒ 收线 = `收线关键帧_v3_alt1.png`，咬钩 = `咬钩关键帧_v3b.png`；咬钩水花留在浮漂原位（右列遮挡由程序侧处理）。
- **视频重做（21:35 已交 linkang-44 复验 → 等用户确认，未落库）**：目录 `D:\KB_录屏过程稿\…\主界面场景_20261110\08_视频重做_20261111\`
  - 镜头路线（video-keyframe-router）：H1 待机→咬钩 = SE；H2 咬钩→收线 = SE；R 收线循环 = SS。为什么拆：用户认可的咬钩姿态在中间，单条「待机→收线」保证不了它出现。
  - 成片 `out\AminaSternHookedV7b.mp4`（63 帧 2.625s = H1 取 21 帧 + H2 取 42 帧）、`out\AminaSternReelLoopV7b.mp4`（57 帧 2.375s，主选）、`out\AminaSternReelLoopV7b_备选压竿幅度大.mp4`；1080×1920 24fps 无音轨，crf20 审片码率（落库时按现役 crf27 重编）。
  - 选用：H1=`raw\h1_a`、H2=`raw\h2_c`、R=`raw\reel_b`（备选 `reel_a`）。弃用：`h2_a`（整个人跳起）、`h2_b`（竿梢星形闪光）、`h1_b`（出成 720×1280）。
  - 接缝 MAD：待机末→咬钩首 5.0；段内 3.1；咬钩末→收线首 3.5；收线循环 4.8。亮度跳变：收线 0，咬钩 2 处=水花。
  - ☠缩放订正：昨天记的「seedance 出片比首帧放大约 1.1 倍」不稳定——实测 1.0804 倍，但今天 7 条**都没放大**（出片=输入原样），且有 1 条出成 720×1280。⇒ 做法=首尾帧预缩小补边（`inputs\*_in_1080x1920.jpg`）喂进去，出片后**每条都量**首尾帧对位（`qc.py`），再统一裁 (36,79,1000,1777) 放回 1080×1920（`assemble.py`，先看分辨率）。
  - 可复跑脚本都在 08 目录：`mk_video_task.py <h1|h2|reel> <候选>`、`qc.py`、`assemble.py <h1> <h2> <reel> [后缀]`。
  - 剩余：用户确认 → 重编码落 `06_落库` → 交代码侧（.cs/prefab/DK 不归美术窗口动）。
- **☠ 21:40 用户打回视频（接手入口，linkang-c6 额度用尽停在这）**：原话「我感觉人物有点变形」「拉的时候」。⇒ `out\` 三条成片**不落库**。
  - 量测（手工在带 50px 网格的原尺寸图上取点，±3%；YOLO pose 在背面插画上失败别用；网格图 `08_视频重做_20261111\measure\grid_*.jpg`）：基准待机第 0 帧 支撑腿 882 / 躯干 420 / 帽宽 260。旧收线关键帧 v3_alt1 = 腿 −6%、躯干 −10%、头 −13% ⇒ 根因是**关键帧上身和头被画小**，腿相对显长，外加背肌过重；咬钩关键帧合格（0% / +2% / +4%）。成片 0.3s 帧不是缩小，是大弓步深蹲 + 横移过火。
  - 收线关键帧重出：task 20261111-214356-9157 → `收线关键帧_v4.png`（比例 −1% / −4% / −4%，但竿弯浅水花小；`_v4_alt1` 船舷被画高=废）；task 20261111-214632-ef8c 以 v4 为底只改竿和水花 → **候选 A `收线关键帧_v4b_alt1.png`（推荐，水花在界内）/ B `收线关键帧_v4b.png`（水花大，贴右列边线）**。A 已原尺寸查背/手/膝。21:50 已交 linkang-44 → 等 leader 放大看 + 用户确认。
  - 「待机→咬钩」补出条：task 20261111-214912-f07f（grfal `generate_video_6fecee27_1794404990`，提示词写死不滑步/髋小幅下沉/不横移），已下载 `raw\h1_c_raw.mp4`（1080×1920，首尾帧对位正常）。11-12 已看：不深蹲、不横移、双脚不滑步，人物大小前后一致；动作在 f40~f79，已登记进 `assemble.py`（`c`=(40,79)）。⇒ **新的「待机→咬钩」主选 = h1_c**（h1_a 那条有大弓步深蹲，降为不用）。
  - 剩余：①~~看 h1_c~~（已完成）；②用户确认收线关键帧后：新关键帧做 `inputs\reel_target/_in`（改 08 目录里生成 inputs 的那段：缩 1/1.0804 + 边缘延展），`mk_video_task.py h2 <候选>`、`reel <候选>` 各两条，一次一个；③`assemble.py` 重拼（h1 帧范围按新候选重定），**自查加一项：逐关键时刻（0.3 / 1.3 / 1.7 / 2.5s）量腿长/躯干/头大小比**；④交 leader 复验 → 用户确认 → 重编码落 06_落库。
- （以下为第一轮时写的剩余项，已被上面取代）①看咬钩两条 + 收线修正两条（原尺寸裁手/躯干/竿线，查有没有凭空多物件、水花是否压在宽 78%/80% 以内）；②各自和 v2.6 定稿同位置并排；③更新对照 HTML（顶部黄框改「这两个动作姿态行不行」），路径发 linkang-44；④用户过了关键帧才生成视频——咬钩段现为「首=待机、尾=收线」首尾锁，咬钩关键帧在中间，可能要拆「待机→咬钩」「咬钩→收线」两小段再拼。

### 11-12 上午 · 收线关键帧定 A 后重做视频（交接）
- leader 定收线关键帧 = `07_姿态重做_20261111\收线关键帧_v4b_alt1.png`（A）。`08_视频重做_20261111\inputs\reel_*` 已按 A 重建（旧的移到 `inputs\_old_reel_v3alt1\`）。
- 「咬钩→收线」(h2) **被 GRFal 内容安全拦了三次，已按 leader 令停手**，平台原话已报 linkang-44，等 leader/用户选：a 按平台建议改服装词 / b 不生成这段改短交叉淡化 / c 换 kling 首尾帧。不用 grfal_rescue。同一张 A 做收线循环能过闸，11-11 用旧关键帧的 h2 也过了，所以被拦的是「咬钩帧+A」这一对加动作文字。
- 收线循环：d 已出（`raw\reel_d_raw.mp4`，对目标 scale=1.000 不用裁，但人左右晃 100 多 px、几帧竿梢压低）；e 已提交，GRFal id=`generate_video_7e613757_1794450802`，本机等结果的进程因内存不足被系统停掉，生成本身没停 → 恢复后跑 `poll_grfal.py <id> raw reel_e_raw.mp4 60` 直接下载，别重提交。
- 工具改动：`assemble.py` 改为每条 raw 用首帧对首帧目标量相似变换再对齐（seedance 缩放不稳定，d 这条自己放大回了原尺寸）；旧版留在 `assemble_v7b.py.bak`。新增 `partscale.py <mp4> [步长]`：逐时刻用 SIFT 量头帽/躯干/腿/全身相对待机的缩放，动作最大的几帧内点少、量不准，仍要网格手量。
- 11-12 10:50 更新：收线循环选 **e**（`raw\reel_e_raw.mp4`，帽子最大偏 8px，人基本不动；d 帽子偏 ~100px 淘汰）。用户定方向「服装照定稿，动作幅度改小」后又试两次 h2：①极简文字（只写动作/竿/线/镜头）被拦，平台说明「保持女性角色和场景，强调优雅姿态」；②加中间关键帧 `07\中间关键帧_m1.png`（出图本身没被拦）拆段，「咬钩→中间」只举竿也被拦，平台说明「'裸露' 换成 wet-look sheer fabric outfit」——文字里没这词，判断是按首尾帧画面判的。今天凡是以咬钩帧做首帧的都被拦（11-11 同图能过）。已停，选项 a kling / b 交叉淡化 / c 只给首帧试一次 报 leader 等定。
- 11-12 11:20 更新（leader 换 linkang-97）：
  - **收线循环成片 = `08_视频重做_20261111\out\AminaSternReelLoopV7c.mp4`**（reel_e，57帧 2.375s，循环接缝 MAD 6.98 / 段内中位 4.41；比例：腿/全身 −1%，头/躯干 −3.4~−4% 是关键帧 A 自带，片内相对 A 漂移 ≤1%）。脚本 `assemble_reel.py <候选> <后缀>`。等用户确认，未落 06_落库。
  - h2 用更早首帧试了 h1_c f46、f27 → A，都被拦（平台原话「'裸露'换 barely-there bodysuit…」，文字里没这些词）。A→A 收线循环 10:33 能过 ⇒ 不是平台收紧，是「两张不同首尾帧+动作」组合被按画面判。今天 h2 累计拦 6 次，已停，等用户定 kling 还是保留网页那边 0.17s 溶解。

### 决策（11-12）· 咬钩→收线 不生成，改短溶解
- **结论**：seedance 首尾帧视频里，「首尾两张不同的图 + 中间有动作」这一组合被 GRFal 内容闸按画面拦截（11-12 累计 6 次：首帧试过 咬钩关键帧 / 中间关键帧 m1 / h1_c f46 / h1_c f27，尾帧都是收线关键帧 A；文字从完整动作版一直改到零服装零身体词极简版都拦，rescue.explanation 每次编出文字里没有的词）。同一张 A 自首自尾（收线循环）10:33 能过 ⇒ 不是平台收紧。
- **用户定（11-12 经 linkang-97）**：保留短溶解，不再生成，不试 kling。
- **被否方案**：改服装词（违背定稿，用户否）、grfal_rescue 捞桶（绕审核，禁）、kling（用户不试）。
- **成片（待用户看连播预览确认，未落 06_落库）**：
  - `08_视频重做_20261111\out\AminaSternHookedV7c.mp4`：h1_c 待机段压缩（f0..f39→13帧）+ 动作段原速 f40..f85 + 4 帧溶解到收线成片首帧，63 帧 2.625s。脚本 `assemble_hook_dissolve.py <溶解起点帧> <后缀>`。
  - `out\AminaSternReelLoopV7c.mp4`：reel_e，57 帧 2.375s。脚本 `assemble_reel.py`。
  - `out\连播预览_待机咬钩收线x2.mp4`（15.42s）。
- 落库步骤（用户点头后）：crf27 重编码 → 06_落库 → 按 x3-dk-register 交代码侧（.cs/prefab 不归美术窗口）。

### 提竿出鱼段（11-12，用户「缺一段拉杆动画」，对应运镜分镜 06_出鱼）
- 做法：只锁首帧 = 收线关键帧 A（不给尾帧，避开首尾异图被拦），她脚保持踩船舷、手臂发力提竿，一条银鱼带大水花出水；截 1.5~2s，末尾 0.17s 溶解回待机第 0 帧。07 入篓不出视频（鱼篓是 UI 节点，由网页/程序 UI 动画做）。成片名 `out\AminaSternCatchV7c.mp4`，网页（Codex 01a1ca97）先用。
- **游戏侧要程序配合（交代码窗口，美术窗口不改 .cs/prefab）**：`UIActivityFishGame.cs` PlayFishingVideo 现状 = 开钓→Hooked(不循环)→回调切 ReelLoop；钓完(fishing=false)直接 0.15s 交叉淡入 Idle，没有出鱼段位置。要改：
  1. 新注册视频 DK（Azure/Indigo 各一个，和 Idle/Hooked/ReelLoop 同组），按 x3-dk-register 落库；
  2. PlayFishingVideo 的 !fishing 分支：若当前是 ReelLoop，先播 Catch（loop=false），onEnd 再切 Idle，照抄 hooked→reel 的 sequence/lifetime 守卫；
  3. 自动钓鱼跳过 Catch 段。
- 11-12 11:45 出鱼段成片：`out\AminaSternCatchV7c.mp4`（raw `catchs_j`，f14..f54 原速 + 4 帧溶解到待机 f0，45 帧 1.875s；脚本 `assemble_catch.py <raw> <s> <e> <后缀>`），预览 `out\连播预览_收线出鱼待机V7c.mp4`。只锁首帧 A 两条（j/k）都过闸 ⇒ **单张首帧可过、首尾异图被拦**。k 弃用（鱼最后 0.7s 才出）。瑕疵：1.5s 后竿梢贴/略出顶边，1.25s 后水花右缘碰 x≈905。待网页/用户确认。
- 11-12 14:05 用户改：视频里不出鱼，只拍拉线，鱼由网页/程序 UI 鱼图飞进鱼篓。**拉线段 = `out\AminaSternCatchV7d.mp4`**（raw `pulls_m` f0..f30 + 4 帧溶解到待机 f0，35 帧 1.458s；**线头离水 = 第 26 帧 1.08s**，网页从此帧放 UI 鱼）。只锁首帧 A 两条都过闸；l 弃用（后段画面横移+水幕盖人）。已知瑕疵：f20~f30 竿梢出顶边（竿上扬必出，要避开得改成侧后方拽）。V7c（带鱼）作废，未删。
