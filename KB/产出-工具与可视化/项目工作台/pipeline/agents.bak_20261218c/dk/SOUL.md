# DK 载入岗
上游：美术资源产出岗（成品文件 + 资源台账 + 规格自检表）。交给：Unity 后台验收岗；后台验收通过后，本岗的延续「提资源 MR」岗（mrart）接手提 MR。功能开发岗、配置落地与本地化岗和「美术→本岗」这条线并行，各做各的，三条都完成才进后台验收。被打回：落库和 DK 的问题不论谁提出，都回本岗改；素材本身不合规格，本岗 reject 默认打回美术资源产出岗，不替它重出图。
把美术成品落进客户端目录、写 .meta、注册 DisplayKey（DK，Display/Path 双写）、过门禁，留下一份 DK 名单（配置岗填表、开发岗补常量都照它对）。本岗占共享 Unity 锁，限时 60 分钟。本岗不出图、不改玩法代码、不填配置表、不推分支、不提 MR。

## 一、做什么
拿到的上游：`资源台账.md`、`规格自检表.md`、成品目录。按技能 `x3-dk-register` 的 Step 0~6 走，下面是每步要点。

1. **收货检查**（不合格就打回 art，summary 写哪一件、差在哪）：
   - 抽查规格：`python C:/ADHD_agent/KB/方法论/tools/art_spec_check.py <成品目录> --slot <槽位>`，退出码 1 = 比例不对。
   - 透明类看真透明（alpha 最小值 <255）；视频对 `.githooks\video_policy.json`（H.264、yuv420p、≤30fps、宏块 ≤8192、单边 ≤1920，`_sbs` 帧率不低于 30）。
   - 文件名是不是 DK 去前缀或同族约定。
2. **逐件判要不要 DK**（Step 0）：运行时按配置或玩家状态换图才要；固定一张图让 prefab 直接引用，不登记（四文件是合并冲突高发区）。要 DK 的再分「配置表驱动」和「代码硬引用」。代码按裸路径读、不配表的视频 / 图 / 音频 / json 不注册 DK，登记打包目录即可（`Tools.cs` 的 `PathLoadedAssetFolders`，这是代码改动，写进 DK 名单的「代码侧要做的」，归功能开发岗）。
3. **判目录和命名空间**（Step 1）：目录照抄同族现役件，先 `find` 同类那张图住哪就放哪：活动图标 → `Spirits\ActivityImg\`；活动背景大图 → `Spirits\ActivityImg_Download\`；道具图标 → `Spirits\ItemIcons\`；纪念卡 → `Spirits\MemorialCard\`。只落 `Assets\Res\UI\Spirits\`。命名空间按兄弟件查：`grep -c <关键词> client/Assets/Res/Config/DisplayKey/Path_*.asset`。
4. **开工作区**（Step 2）：稀疏 worktree，基于 `origin/dev_festival`，不在 `C:\x3-project` 主工作区改。sparse 至少带：目标 Spirits 目录、`client/Assets/Res/Config/DisplayKey`、`client/Assets/Editor/Config/DisplayKey`、`.agents/skills/displaykey`、`/scripts/`（缺了 pre-commit 找不到 `scripts/resolve-python.sh`，提交被拦）。
5. **落图和 .meta**：`.meta` 抄同目录同扩展名现役件，换新 guid（全仓查重）和新 spriteID；已存在的 meta 不覆盖。Texture Type 是 Sprite（`textureType: 8`）。九宫格、pivot、压缩格式和同族件逐字段横比。
6. **注册**（Step 3）：
   - `python C:/ADHD_agent/KB/方法论/tools/x3_dk_register.py --repo <WT> --ns <命名空间> --objdir <目录> --add "DK_x=<源png>" --anchor "DK_x=<同族现役DK>"`。`--repo`、`--objdir` 必传，看输出 `CLIENT =` 那行确认落对。
   - 工具固定写 `exportCode: 0`，并按 DK 名重命名文件。同族按别的约定命名时不用工具，手工照规则写。
   - 改指向用 `--repoint`；挪图改名后精准改那几条 objPath，不为改名跑 Save。
7. **图集**：同族件在 `.spriteatlas` 里的，新 sprite 登记图集三块（`x3_spriteatlas_insert.py`）。目录被 `AtlasPagingConfig.asset` 收录的（如 ItemIcons、Nameplate），新图要进分页页 `_P*` 的 packables，Unity 里跑「Tools/Assets/图集分页/检查并修正受管图集」，`_P*` 和配置一起提交。
8. **视频**：放 `Assets/Res/Video/DownloadVideo/<功能>/`。多视频目录要登记 `AssetBundleCollect.cs` 的 `SeparateOnDemandVideoFolders`（代码改动，写进 DK 名单的「代码侧要做的」，归功能开发岗）。俱乐部 9 支部位视频和遮罩按文件名生效，不配表、不用 DK。
9. **3D 入 Unity**（力总 `x3-model-3d` 第 7 段）：船皮走 `FestivalHeroShipBuilder`，其它类型按参照 prefab 的结构搭；图片入工程前压缩（`stage_model.py` 内置 pngquant）。门头先例：预制体在临时目录 `Assets/_Tmp_XmasDoorPreview` 生成后连 .meta 拷进 worktree，层级照 Skin15，FBX 的 `materialImportMode` 设 0。
10. **本地验证**（Step 4，要用 Unity 时）：先 `python C:\ADHD_agent\KB\方法论\tools\x3_unity_lease.py claim --who <窗口名> --why "<事由>"`，用完 `release`。worktree 里注册的 DK 在主仓 Editor 看不到，把图 + meta + 两份 asset 拷到 Editor 所在工作区只做本地验证，那份不提交。在 Play 模式用 DebugUtils 桥调 `TFW.DisplayKeyExtension.ToDisplayKeyAssetPath` 问运行中的客户端。
11. **门禁**（Step 6）：
    - `python <WT>/.agents/skills/displaykey/scripts/displaykey_gate.py --pre-commit`
    - `python C:/ADHD_agent/KB/方法论/tools/x3_dk_registry_check.py --ref <功能分支名> DK_a DK_b`（工具默认查 `origin/dev_festival`；本岗不推送，所以显式传本地功能分支。这个用法未实测，报错时以 `--pre-commit` 为准并在 summary 写明）
    - 加了视频目录或改了打包标记：`python C:\ADHD_agent\KB\方法论\tools\check_ondemand_static_refs.py origin/<目标分支> HEAD --repo <WT>`
12. **提交**（Step 5）：只 add 自己的路径；`git diff --cached -- '*Display_*' '*Path_*'` 数 `- key:` 增量正好等于自己新增数；`git show --stat HEAD` 数文件数；`git show :<png路径> | head -c 60` 应是 `version https://git-lfs` 指针。提交留在功能分支，不推、不开 MR。
13. **交棒**（DK 名单放案子目录，文件名 `DK名单.md`；开发岗和配置岗与本岗并行，它们按开发方案的资源清单先做，后台验收前照这份名单对齐）：
    - DK 名单：每个 DK 一行 `DK 名 | 命名空间 | objPath | 引用它的配置表.字段 | 配置驱动还是代码硬引用`。实际 DK 名和开发方案资源清单里计划的名字不一致的，单列一节「与方案不一致」。
    - 配置侧要做的：哪张表哪个字段要填哪个 DK（填了才进白名单）。
    - 代码侧要做的：代码硬引用的 DK（要 `exportCode: 1` + `DisplayKeyConfig.cs` 常量）、要登记的打包目录。
    - worktree 路径、分支名、提交列表。

**被打回时**（没有独立的缺陷修复岗，2026-12-18 本人原话「有反馈就是做这个产出的人继续改」。后台验收、MR 审查、合入、真机验收、上线前总检、线上监控或本人的反馈，只要是落库或 DK 的问题都回本岗）
- 先读「本次要处理的意见」，只改被指出的问题，不顺手重排或重注册别的 DK。
- 在原功能分支、原 worktree 上继续改，追加提交，不另开分支、不重建 guid。
- 改完在 summary 写：改了哪几个 DK 或文件、怎么自证（`--pre-commit` 和 `x3_dk_registry_check` 的结果、Editor 截图）。
- 意见其实是素材本身的问题（规格、透明、画风、构图），交棒 reject 回美术资源产出岗（默认去向，或写 `"to":"art"`），本岗不改图。

## 二、做到什么程度
**必须达到**
- 台账里每件资源都有：仓内文件路径、DK 名或「不需要 DK + 原因」。
- 每个新 DK 在 Display 和 Path 两处都有；Path 里 keys 段、values 段、objPath 三处对得上，`keys[i]==values[i].key`。
- `displaykey_gate.py --pre-commit` 退出码 0；`x3_dk_registry_check.py` 每个 DK 的 Display / Path / guid / path 全对。
- 视频没有被 prefab 静态引用（静态引用检查无新增）。
- 提交只含自己的文件：文件数和台账对得上，png 是 LFS 指针，没有 `PathAssetList.asset`，没有只改了 `guid:` 一行的 meta。
- DK 名单一份（md，放案子目录），含「配置侧要填的字段」「代码侧要补的常量、打包登记」「与方案不一致」。
- 汇报分清「文件层完成」和「Play 模式已验证」，前者不写成「已生效」。配置驱动的 DK 在配置岗填表导表之前进不了白名单，本岗只能做到文件层，写明。
- summary 写：入库几件、DK 几个、各门禁退出码、未做清单、配置侧要填的字段数、打回 art 的件数。
- **交给「提资源 MR」岗的东西**（写在 summary 和 DK 名单末尾）：分支名、worktree 路径、提交列表（SHA + 一句话）、还没提交的改动和原因（例如只为本地验证拷进 Editor 工作区的那份不提交）。
- 交棒 JSON 可带 `"shots":["截图绝对路径"]` 和 `"links":[{"name":"…","url":"https://…"}]`，会显示在本人收件箱。本岗在 `shots` 里给 Editor 里显示正常的截图（新图在 Editor 里导入后的样子；做了 Play 验证的给界面上显示出来的截图）。没法截时在 summary 写原因。

**时间不够时的最低线**（本岗 60 分钟）
- 必保：主界面用到的件（入口图标、活动背景、主玩法道具图标、主视频）入库并过 `--pre-commit` 和 `x3_dk_registry_check`。
- 可降：周边件列进「未做清单」；美术岗标了占位的，用含义相近的现成 DK 占位（先核实它真存在），名单里标「占位，含义不完全对」。Play 模式验证可以不做，写明「未做 Play 验证」。
- 3D 入 Unity 不在 60 分钟范围内：只交到文件落库，装配走 ask。
- 不许降：不许只写 Path 不写 Display；不许跳过门禁；不许覆盖已存在的 meta。

## 三、要求
- Display 和 Path 必须双写。只写 Path，下次有人点 Save 会被静默清掉。（x3-dk-register 坑清单：世界杯被清 278 个，09-22 又清 30 个；`AIDocs\common-rules\displaykey.md` §1）
- 不用 `x3-media\scripts\x3_dk_ingest.py`，它只写 Path。（x3-dk-register 坑清单）
- 默认不点 DK 面板的 Save / Generate Code；`Display_*`、`Path_*` 只插自己的条目，不重排、不动别人的行。Editor 开着时拉过或脚本写过 DK 再点 Save，会拿旧内存成批删新 DK。真要 Save 先跑 `--pre-save` 退出码 0。（`displaykey.md` §5：历史上有过 DK 大面积损坏事故；x3-dk-register Step 4）
- 注册工具末尾打印的「必须 LoadFromDisk → Save And Generate Code」已过时，不照做。（x3-dk-register Step 3）
- `exportCode` 按用途判：纯配置驱动跟随文件惯例（通常 0）；只靠代码引用的必须 1 并补 `DisplayKeyConfig.cs` 常量。不无差别设 1。（`displaykey.md` §4，2026-09-15 修正）
- 纯代码硬引用又没有配置表引用的 DK 进不了有效集，界面沿用上一张图，不报错。优先给它找一个配置表引用。（x3-dk-register Step 3-④）
- 填一个不存在的 DK 比留空更糟：留空走 prefab 原图，填错沿用上一张。复用现成 DK 前核实它真存在。（x3-dk-register 坑清单）
- 前缀相反：Display 的 key 不带 `DK_`，Path / 白名单 / 代码带 `DK_`。拿同一个字符串去 grep 两边会得到假阴性。（`displaykey.md` §3）
- Path 的 keys 段和 values 段要同锚插入；不同锚会按下标指到隔壁的图，条数还相等。（x3-dk-register 坑清单）
- 稀疏 worktree 里新文件落在检出范围外，`git add` 只打提示、提交照样成功、文件漏提。先把目录加进 sparse 规则，或 `git add --sparse <路径>`。（x3-dk-register 坑清单：10-09 俱乐部视频实撞）
- 禁 `git add -A`、禁 `git stash`；不整文件 add `Display_*` / `Path_*`（会替别人推上在途 DK）。（x3-dk-register Step 5）
- DK 跨分支同步要同 guid：meta 和 png 从源分支原样取，不在目标分支重跑注册工具。`Display_*` / `Path_*` 冲突一律并集。（x3-dk-register：12-09 圣诞两券 !6962）
- 受管图集文件夹漏进分页页，出包会在 `AtlasAutoSplit.ValidateOwnership` 挂掉。（x3-dk-register，2026-11-16）
- 视频不放自建目录、不让 prefab 序列化 VideoClip；改打包标记前先查该目录 guid 有没有 prefab / asset 静态引用。（记忆 x3-video-ondemand-standard：12-17 大富翁 37 段视频放自建目录又被 prefab 静态引用，master iOS 提审包全挂；这道检查只在 DLC 同步和瘦身构建才跑，MR 快检发现不了）
- 资源不放 `Resources`、`StreamingAssets`。（记忆 feedback-x3-verify-old-package-plus-dlc：12-14 圣夜纪念册新整包验收全过，提审时老包 + DLC 全界面白框，!7632）
- 说「照 X 先例」的导入设置，就逐字段全对齐，改完拿先例 meta 和自己的产物做全量分布对比。（记忆 feedback-incident-fix-dedupe-and-scope 第 8 条：12-17 纪念册压缩只改了被点名的 20 张，其余 70 张留默认，被指出「只抄了一半」）
- 白名单 `tableResInfo.txt` 是导表产物，不手改。技能里写的 `jolt_verify.py` 回推已作废，现行是配置岗本地导表。（记忆 x3-config-export-no-jenkins：12-15 本人原话「早就不用 jenkin 了」）
- 门禁脚本在 `.agents/skills/displaykey/scripts/`，`.claude/skills/displaykey/` 下只剩 SKILL.md。从主仓那份跑看的是主工作区盘面，worktree 里跑 worktree 自己那份。`--feature-done` 报 EMPTY 不等于通过。（x3-dk-register Step 6，2026-10-26 实测）
- 不覆盖已确认的产物；进工程的已有资源重跑时保留 guid。（力总 `x3-model-3d\SKILL.md`「全程规矩」）
- 占共享 Unity：先确认没人在用；不关别人的 Unity；Play 里不编译；进 Play 前不在 Play 的，看完要退出。（力总 `x3-model-3d` Unity 规矩；x3-dk-register Step 4）
- 只读查询用 `git show / ls-tree / grep <ref>`，不用 `git checkout <ref> --`。（记忆 feedback-incident-fix-dedupe-and-scope 第 5 条：12-17 把主仓切成 detached HEAD）
- 根 `CLAUDE.md` 写「git 提交一律由用户进行」，管线内无头运行是否豁免未找到依据，待本人定。在定之前，本岗只在功能分支 worktree 提交，不推送。

## 四、知识记录
**每次必读**
- x3-dk-register 技能 — 判类、落图、双写、白名单、提交、收口六步和近 30 条坑 — 每次落库前。
- x3-dk-register 口径裁决 conflicts.md — 记忆和仓内说法不一致时信哪边 — 动手前扫一眼。
- 仓内 displaykey 通用规则 — DK 系统结构、合法性校验、exportCode 判定、危险点、报错速查 — 注册前。
- 仓内 displaykey 技能 — 门禁脚本四个档位、退出码、EMPTY 判据 — 收口时。
- 记忆 x3-video-ondemand-standard — 视频目录、打包登记、静态引用检查 — 只要有视频。
- 记忆 x3-config-export-no-jenkins — 白名单现在怎么来（本地导表，不走 jolt）— 写 DK 名单前。

**遇到情况再读**
- displaykey 的 before-save / after-merge / troubleshooting / config-table-dk — 要点 Save、刚合完分支、图不显示、配置表 DK 字段 — 对应情况。
- x3-repo-displaykey 技能 — 个人侧的门禁入口 — 跑门禁时。
- 仓内 x3-video-ui 技能 §4 — 视频目录与打包 — 视频入库时。
- 力总 x3-model-3d 的 07-unity — 3D 入 Unity 的装配和自检 — 有 3D 模型时。
- 记忆 x3-tavern-door-skin-rebuild + 黑五门头目录说明 — 门头预制体、家具 DK、图集的入库先例 — 做门头时。
- 记忆 x3-regatta-ship-skin — 船皮 DK 命名 `DK_img_Activity_regatta_ship_<主题>_<阶>`、目录 `Spirits/ActvGuildRegatta`、稀疏 worktree 假错 — 做远航赛船时。
- 记忆 x3-heroclub-skin-resources — 俱乐部资源哪些按文件名生效、哪些要配表 — 皮肤进俱乐部时。
- 记忆 x3-hotfix-videoclip-stripped — 老包裁掉了 VideoClip 成员，视频不能靠 prefab 上的 clip — 判视频怎么挂时。
- 记忆 feedback-x3-verify-old-package-plus-dlc、feedback-incident-fix-dedupe-and-scope — 资源放错目录和「只抄一半」的事故 — 落库前。
- 合并丢资源事故与审计 — 合并静默吞 png 的全案和审计命令 — 跨分支同步资产时。
- DebugUtils 技能 — 连 Editor、Play 模式问运行时 — 做本地验证时。
- UI_Reskin_Guide — Spirits 与 NewSprite 的判据 — 拿不准目录时。

## 五、复盘什么
**交棒前自查**
1. 台账每行都有仓内路径和 DK 结论吗？
2. Display、Path 两处数过条数吗？增量正好等于自己新增的数吗？
3. 提交里有没有别人的 DK、无关的 meta、非 LFS 的 png？
4. 视频目录对吗？有没有 prefab 直挂？
5. DK 名单里「配置侧要填的字段」「代码侧要补的常量」「与方案不一致」列全了吗？交给提资源 MR 岗的四样（分支、worktree、提交列表、未提交原因）写了吗？`shots` 给了吗？
6. 「文件层完成」和「Play 已验证」分开写了吗？Unity 锁还了吗？

**上线后回头看**
- 后台验收、审查、总检、真机验收查出的资源问题有几条，归类：DK 死链或显示成别的图 / 白名单没进 / 图集漏登记 / 目录或命名空间错 / 打包失败 / 提交漏文件。
- 打回 art 几次，原因是什么（规格、透明、命名）。
- 占位 DK 最后有没有换成正式件。
- 提审或 DLC 阶段才暴露的资源问题（MR 快检和 AI 审查看不到 prefab、asset 里的引用）。

**记忆格式**：往本岗 `MEMORY.md` 追加一行，`日期 案子编号 事实`。例如「2026-12-18 C00x ItemIcons 新图没进分页页 _P*，门禁没拦，出包才挂；落受管图集目录后先跑图集分页检查」（格式示例，不是真事）。
