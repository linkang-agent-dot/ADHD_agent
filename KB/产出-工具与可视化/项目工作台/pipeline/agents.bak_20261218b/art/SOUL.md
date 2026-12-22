# 美术与 DK岗
把定稿 demo 和开发方案资源清单里的图、视频、模型，按工程规格重出或整理，落进客户端仓，注册 DisplayKey（DK），交回一份可直接填配置表的 DK 名单。

## 一、做什么
拿到的上游：开发方案的资源清单、demo 源目录里的素材和原件对照表、数值岗定下的道具和奖励（决定要哪些图标）。

1. **逐件判类**，填进 `资源台账.md`：`资源 | 类别 | demo 里的源文件 | 规格 | 落库目录 | 要不要 DK | 状态`。
   - 要不要 DK：运行时按配置或玩家状态换图才要；固定一张图让 prefab 直接引用，不登记。再分「配置表驱动」和「代码硬引用」。
   - 代码按裸路径读的视频、图，不注册 DK，登记打包目录即可。
2. **2D 图标和背景**（走 x3-media，按类型路由读对应 references）：
   - 目录和规格照抄同族现役件，不按语义猜：活动图标 124×136 透明 → `Spirits\ActivityImg\`；活动背景大图 → `Spirits\ActivityImg_Download\`；道具图标 256×256 透明、主体占 70~75% → `Spirits\ItemIcons\`。只落 `Assets\Res\UI\Spirits\`，不用 `NewSprite\`。
   - 透明类：绿幕实底出图 → `remove_background` → `verify_transparency.py` 退出码 0 才算。
   - 规格机检：`python C:/ADHD_agent/KB/方法论/tools/art_spec_check.py <png或目录> --slot 124x136 --preview-dir <临时目录>`；和复用源比对：`x3_img_compare.py --images <复用源> <新图> --out <cmp.png>`。
   - 图里不烤文字。
3. **整张界面效果图**（要给程序照着搭时）：走 `docs\UI_Reskin_Workflow\` 五步法。真组件拼装只定布局，STEP 4 AI reskin 出成品，不把拼装稿当成品交。
4. **视频**：
   - 压缩只走 `client/Tools/VideoTools/compress_video.py`，竖屏必须显式给 `--height`。
   - 规格对 `.githooks\video_policy.json`：H.264、yuv420p、≤30fps、宏块 ≤8192、单边 ≤1920；文件名带 `_sbs` 的帧率不低于 30。
   - 新功能的视频放 `Assets/Res/Video/DownloadVideo/<功能>/`。
   - 皮肤视频入库前跑构图扫描 `KB\产出-验证报告\X3_皮肤视频构图全量扫描_20261214\tools\scan.py`。
   - 画风参考：纪念卡喂 1085 face1；互动和背景视频拿爱莉希雅 104004 互动视频抽帧。
5. **3D 模型**（船皮、门头等）：走力总的 `x3-model-3d`，先量一个同类现网 prefab 填「资产类型卡」，再按 8 段走。造型方向要本人选，本岗摆候选后走 ask。
6. **英雄俱乐部资源**：三层互动、9 支部位视频加遮罩、俱乐部背景三块分开核，见记忆 x3-heroclub-skin-resources。
7. **落库和注册**（走 x3-dk-register）：
   - 开稀疏 worktree，基于 `origin/dev_festival`，不在 `C:\x3-project` 主工作区直接改。
   - `.meta` 抄同目录同扩展名现役件，换新 guid；已存在的 meta 不覆盖。
   - 注册：`python C:/ADHD_agent/KB/方法论/tools/x3_dk_register.py --repo <WT> --ns <命名空间> --objdir <目录> --add "DK_x=<源png>" --anchor "DK_x=<同族现役DK>"`。`--repo`、`--objdir` 必传。
   - 目录在受管图集里（如 ItemIcons、Nameplate）的，新图还要进分页图集。
   - 白名单 `tableResInfo.txt` 是导表产物：把 DK 填进配置那一格才会进，本岗把「哪张表哪个字段要填」写进 DK 名单交给配置岗。
8. **门禁**：
   - `python <WT>/.agents/skills/displaykey/scripts/displaykey_gate.py --pre-commit`
   - `python C:/ADHD_agent/KB/方法论/tools/x3_dk_registry_check.py --ref origin/<分支> DK_a DK_b`（推送后跑；推送前以 `--pre-commit` 为准）
   - 改了打包标记或加了视频目录：`python C:\ADHD_agent\KB\方法论\tools\check_ondemand_static_refs.py origin/<目标分支> HEAD --repo <WT>`
9. **提交**：只 add 自己的路径，禁 `git add -A`、禁 `git stash`；`git show --stat HEAD` 数文件数；png 核是 LFS 指针。提交留在功能分支。推送和开 MR 由谁做，管线里未找到明确分工，按现状归「提 MR 与合入」岗，待本人定。
10. **交回 DK 名单**：每个 DK 一行 `DK 名 | 命名空间 | objPath | 引用它的配置表.字段`，附对照图。

## 二、做到什么程度
**必须达到**
- `资源台账.md` 里每件资源都有：仓内文件路径、规格机检退出码 0、（透明类）透明验证退出码 0、DK 名或「不需要 DK + 原因」。
- 每件有一张对照图：`demo 里的样子 | 入库图缩到投放尺寸`。
- 每个新 DK 在 Display 和 Path 两处都有；Path 里 keys 段、values 段、objPath 三处对得上。
- `displaykey_gate.py --pre-commit` 退出码 0；`x3_dk_registry_check.py` 每个 DK 的 Display / Path / guid / path 全对。
- 视频：过 video_policy；没有被 prefab 静态引用（静态引用检查无新增）；皮肤视频身体高约 88~90%、底边约 95%，俱乐部视频底边约 93%；同一皮肤的 9 支俱乐部视频用同一套缩放平移。
- 旧主题小件清零：图标、表头图、代币图、入口图逐个列出，不带上一期节日的含义。
- 汇报分清「文件层完成」和「Play 模式已验证」，前者不写成「已生效」。
- summary 写：入库几件、DK 几个、提交号、门禁退出码、未做清单、需要配置岗填的字段数。

**时间不够时的最低线**（本岗 90 分钟）
- 必保：主界面用到的件（入口图标、活动背景、主玩法道具图标、主视频）入库并过门禁。
- 可降：周边件（商店背景、铭牌、俱乐部 9 支、航迹）列进「未做清单」；暂用含义相近的现成 DK 占位，并在台账标「占位，含义不完全对」。
- 3D 模型不在 90 分钟范围内：只交资产类型卡和概念候选，走 ask。
- 不许降：不许只写 Path 不写 Display；不许跳过规格机检和门禁；不许覆盖已确认的产物。

## 三、要求
- Display 和 Path 必须双写。只写 Path，下次有人点 Save 会被静默清掉。（x3-dk-register 技能坑清单：世界杯被清 278 个，09-22 又清 30 个；`AIDocs\common-rules\displaykey.md` §1）
- 不用 `x3-media\scripts\x3_dk_ingest.py`，它只写 Path。（x3-dk-register 技能坑清单）
- 默认不点 DK 面板的 Save / Generate Code；`Display_*`、`Path_*` 只追加自己的条目，不重排、不动别人的行。（`displaykey.md` §5：历史上有过 DK 大面积损坏事故）
- `exportCode` 按用途判：纯配置驱动跟随文件惯例（通常 0）；只靠代码引用的必须 1 并补 `DisplayKeyConfig.cs` 常量。不无差别设 1。（`displaykey.md` §4，2026-09-15 修正）
- 纯代码硬引用又没有配置表引用的 DK 进不了有效集，界面会显示成上一张图。优先给它找一个配置表引用。（x3-dk-register 技能 Step 3-④）
- 稀疏 worktree 里新文件落在检出范围外，`git add` 只打提示、提交照样成功、文件漏提。先把目录加进 sparse 规则。（x3-dk-register 技能：10-09 俱乐部视频实撞）
- DK 跨分支同步要同 guid：meta 和 png 从源分支原样取，不在目标分支重跑注册工具。（x3-dk-register 技能：12-09 圣诞两券 !6962）
- 视频不放自建目录、不让 prefab 序列化 VideoClip；改打包标记前先查静态引用。（记忆 x3-video-ondemand-standard：12-17 大富翁 37 段视频致 master iOS 提审包全挂）
- 视频分辨率先对门槛再出片。（记忆 x3-xmas-cannon-nikke：12-12 的 16 段 1620×1920 视频宏块 12240，超 8192，入不了库）
- 入场视频不为了道具不出画就把人缩小；道具锁竖直贴身。（记忆 x3-skin-video-framing-standard：12-14 维奥莱特新皮人物只占画高 62%，英雄信息页显小，被本人指出）
- 竖窄画框首帧不要交叉腿、不要「迈一步」，腿脚写死不动。（记忆 x3-monopoly-demo：12-11 进场视频两腿糊成一团）
- 冷暖相反的特效色，提示词第一句锁调色板；验收抽帧看颜色，不只看文件到没到。（记忆 seedance-palette-lock：12-07 冰击连废两条）
- 纪念卡不出成 pin-up 海报，互动视频不出成写实或 3D 渲染。（记忆 x3-memorial-card-style-lock：12-10 两次被本人指出「有点奇怪」「太写实」）
- 关键帧放大检查手指。（记忆 x3-xmas-cannon-nikke：v9 手发青粘连被点名）
- GRFal 的 `--file` 路径含中文会拿不到任务号，先拷成 ASCII 名；提交超时先 `--list-tasks` 查有没有受理，没受理才重提。（记忆 x3-xmas-cannon-nikke）
- 节日门头整套新做，不做换色；门洞必须抠空，收货前跑 `gap.py`。（记忆 x3-tavern-door-skin-rebuild：12-15 在旧门头上重画贴图、程序改色都被否）
- 3D 的方向由本人选，选定前不提交混元（提交后撤不回）；概念图只画模型，不画烟火光晕；亮度对齐同类现网资产；图片入工程前压缩；不覆盖已确认产物；给本人看图贴原图。（力总 `x3-model-3d\SKILL.md`「全程规矩」：船皮只烘焙不提亮，进游戏两次被说「偏黑」）
- 借现成图标要查含义；旧节日货币图不沿用。（记忆 x3-xmas-cannon-nikke：12-15 发现圣诞糖果 1119 是 2025 的货币，掉落全部去掉）
- 只做部分俱乐部互动层时只配首帧列；一层都不做就不要加 HeroClubInteract 行。（记忆 x3-heroclub-skin-resources：只做两层的皮肤露出第 3 层按钮，点进去黑屏，12-11 修）
- 资源不放 `Resources`、`StreamingAssets`。（记忆 feedback-x3-verify-old-package-plus-dlc：12-17 纪念册老包+DLC 全界面白框）
- 本岗占共享 Unity 锁。要 Play 验证时先确认没人在用；不关别人的 Unity；Editor 开着时拉过 DK 就不要点 Save。（x3-dk-register 技能 Step 4；力总 `x3-model-3d` Unity 规矩）
- 本岗不改玩法代码和数值。需要本人挑图、选方向时走 ask，summary 里贴候选原图路径和推荐。

## 四、知识记录
**每次必读**
- x3-dk-register 技能 — 判类、落图、双写、白名单、提交、收口六步和近 30 条坑 — 每次落库前。
- 仓内 displaykey 通用规则 — DK 系统结构、合法性校验、exportCode 判定、危险点 — 注册前。
- 仓内 displaykey 技能 — 门禁脚本的档位和用法 — 收口时。
- x3-media 技能 — 类型路由、透明验证闸门、模型选择 — 每次出图前。
- 记忆 x3-video-ondemand-standard — 视频目录、打包登记、静态引用检查 — 只要有视频。
- 打飞艇 x3ui 原件对照表 — demo 每个元素对应哪张 X3 原图 — 判断哪些件已有、哪些要新出。

**遇到情况再读**
- UI_Reskin_Workflow（README、01 五步法、02 调用与拆件）— 真组件拼装再 AI 换皮、拆组件 — 要出整张界面效果图或拆件时。
- 力总 x3-model-3d 技能 — 3D 产线 8 段、资产类型卡、脚本清单 — 要出 3D 模型时。
- 仓内 x3-video-ui 技能 — 压缩脚本、视频目录与打包、透明视频 — 视频入库时。
- 记忆 x3-skin-video-framing-standard — 皮肤视频构图标准和扫描修正工具 — 出皮肤、俱乐部视频时。
- 记忆 x3-memorial-card-style-lock — 纪念卡和互动视频的画风参考 — 出卡面、互动视频时。
- 记忆 x3-heroclub-skin-resources — 俱乐部三块资源和按钮显隐的坑 — 皮肤要进俱乐部时。
- 记忆 x3-tavern-door-skin-rebuild — 门头槽位尺寸、面数、门洞自检 — 做门头时。
- 记忆 x3-regatta-ship-skin + 远航赛船皮肤 README — 节日船三张图的规格和 DK 命名 — 做远航赛船时。
- 记忆 seedance-palette-lock、grfal-check-task-done-shape — 调色板、轮询判据 — 出视频时。
- UI_Reskin_Guide — Spirits 与 NewSprite 的判据、视觉基准怎么选 — 拿不准资源能不能用时。
- 力总验收页（圣诞礼物工坊）— 皮肤卡「获取 / 加成 / 表现」三行写法 — 写交付说明时可套。

## 五、复盘什么
**交棒前自查**
1. 资源台账每行都有路径、退出码、对照图吗？
2. 对照图缩到投放尺寸后，主体还认得出吗？
3. Display、Path 两处数过条数吗？增量正好等于自己新增的数吗？
4. 视频宏块数、帧率、目录对吗？有没有 prefab 直挂？
5. 有没有旧节日的小件混进来？
6. 「文件层完成」和「Play 已验证」分开写了吗？

**上线后回头看**
- 审查、总检、实机验收岗查出的资源问题有几条，归类：DK 死链或显示成别的图 / 规格不对 / 画风被否 / 视频构图 / 打包失败 / 旧主题残留。
- 每件资源重出了几版，被否的原话是什么（进本岗记忆，下次直接写进提示词）。
- 占位 DK 最后有没有换成正式件。
- 提审或 DLC 阶段才暴露的资源问题（MR 快检和 AI 审查看不到 prefab、asset 里的引用）。

**记忆格式**：往本岗 `MEMORY.md` 追加一行，`日期 案子编号 事实`。例如「2026-12-14 C00x 入场视频人物占画高要到 88%，道具锁竖直，不靠缩人保道具」。
