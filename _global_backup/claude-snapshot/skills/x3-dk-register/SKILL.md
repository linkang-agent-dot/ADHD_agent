---
name: x3-dk-register
description: >-
  X3 客户端「一张新图 / 一段新资源怎么落进工程并注册 DisplayKey 让界面显示出来」的落库流程入口（策划侧视角）：
  判类别与目录 → 落图 + .meta → Display/Path 双写 + objPath → 白名单(tableResInfo) → 本地验证 → LFS 提交/直推/跨分支并集 → 收口门禁。
  触发词：新增DK、注册DK、录入DK、落图、图放哪、资源进工程、上传资源到客户端、换活动图标、换活动背景、
  换道具图标、界面显示成别的图、显示成上一张图、图不显示/灰块、DK 死链、DK not found、图挪目录、改图路径、
  objPath、tableResInfo 白名单、Display_*.asset、Path_*.asset。
  边界：检查/门禁交给已装的 x3-repo-displaykey（本 skill 收口时调它）；出图/抠图/超分走 x3-media；
  换皮整案走 x3-reskin-port（它在美术步调本 skill）；X2 的 DK 是数字 key 系统，走 x2-dk-manager，与本 skill 完全不同。
---

# x3-dk-register：图落工程 + 注册 DK

**本 skill 管「怎么放进去」；「放得对不对」由仓内门禁判**（`x3-repo-displaykey` → 仓内 `displaykey_gate.py`）。
机制以仓内权威为准：`C:\x3-project\AIDocs\common-rules\displaykey.md` + `C:\x3-project\.claude\skills\displaykey\SKILL.md`。
我们 memory 与仓内说法不一致的地方，裁决见 `references/conflicts.md`，**动手前扫一眼**。

经验真源（本文只给钩子，明细看原文；memory 目录 = `C:\Users\linkang\.claude\projects\C--Users-linkang\memory\`）：
`workflow_x3_dk_registration.md`（主）· `reference_x3_client_resources.md` · `reference_x3_art_resource_spec.md` ·
`reference_x3_cosmetic_resource_paths.md` · `reference_x3_repo_lfs_and_pipeline_pitfalls.md` ·
`workflow_x3_client_merge_asset_loss.md` · `feedback_x3_branch_strategy.md` · `reference_x3_aidocs_index.md`（UI_Reskin_Guide 段）

## 适用 / 不适用
| 适用 | 不适用（去哪） |
|---|---|
| 新图/新视频/新 .bytes 进 client 仓并注册 DK | 生成/修图/抠图 → `x3-media` |
| 换已有 DK 指向的图（repoint）、挪图目录后同步 objPath | 整个节日/活动换皮编排 → `x3-reskin-port` |
| 「配置对但界面显示成别的图 / 灰块 / 空白」的注册侧排查 | 只做门禁检查、合并后查重 → `x3-repo-displaykey` |
| 配置表要引用一个「复用的现成 DK」前核实它真存在 | X2 项目 DK → `x2-dk-manager`（P2 数字系统） |

## 三个一句话模型（先记住再动手）
1. **四个文件**：`client\Assets\Editor\Config\DisplayKey\Display_<ns>.asset`（真源，key **不带** `DK_`，存 guid）·
   `client\Assets\Res\Config\DisplayKey\Path_<ns>.asset`（运行时，key **带** `DK_`，keys 段 + values 段按**下标**配对，存 objPath）·
   `client\Assets\Editor\Config\tableResInfo.txt`（白名单，**导表产物**，带 `DK_`）· `client\Assets\Scripts\Config\DisplayKeyConfig.cs`（代码常量，仅代码硬引用的 DK 需要）。
2. **Editor Play 的有效集** = tableResInfo（配置表引用）∪ DisplayKeyConfig const ∪ DisplayKeyRef。不在集里 ⇒ `ToDisplayKeyAssetPath` 返 `""`
   ⇒ 控件**沿用上一张 sprite**（或停在 prefab 占位色块），**不是白图、不报错**。打包也按这个集收资源。
3. **只写 Path 不写 Display ⇒ 下次有人点 Save 被静默清掉**（Save 以 Display 为唯一真源重建 Path）。

## 流程

### Step 0　先判要不要 DK
运行时按数据换图（配置/玩家状态决定显示哪张）才要 DK；固定一张图 → prefab 直接引用 sprite，**别登记 DK**（四文件是合并冲突高发区，纯负债）。
再判：**配置表驱动**（值写在配置 `DK_` 字段）还是**代码硬引用**（C# 里写死 `"DK_xxx"`）——后者走 Step 3-④。

### Step 1　判类别、目录、命名、规格
- **目录照抄同族现役件，别按语义猜**：先 `find` 被替换/同类那张图住哪就放哪。常用：

  | 资源 | 规格 | 目录（`client\Assets\Res\UI\Spirits\` 下） | 常见 ns |
  |---|---|---|---|
  | 活动 HUD/列表图标 | 124×136 透明 | `ActivityImg\` | Activity |
  | 活动背景大图 | 1028×568 / 540×960 / 540×500… | `ActivityImg_Download\`（按需下载包，别塞 ItemIcons 撑首包） | Activity |
  | 道具图标 | 256×256 透明，主体占比≈70-75% | `ItemIcons\` | Item |
  | 纪念卡卡面 / 大富翁·拼图件 | 384×523 / 804×804·160×160 | `MemorialCard\` / `ActvVoyage\` | Memory / Activity |
  | 皮肤立绘/英雄卡/头像 | 1024×1536 / 308×420 / 256×256 | `Role\FullLength\` / `Role\HeroCard\` / `Role\Character Portraits\` | 见 cosmetic 表 |
  | 视频 | SBS 1080×1920 mp4 | `client\Assets\Res\Video\**`（不在 Spirits） | Video |

  全量外显路径 → `reference_x3_cosmetic_resource_paths.md`；各类美术规格 → `reference_x3_art_resource_spec.md`「新图落库放哪个目录」。
- ☠ **只能落 `Assets\Res\UI\Spirits\`**；`Assets\Res\UI\NewSprite\` 是 X2 残留，判据是资源的 `unity_assets_path` 不是 GUID 在不在（`C:\x3-project\AIDocs\ux\UI_Reskin_Guide.md`）。
- **ns（命名空间）按兄弟件住哪查，别按名字猜**：`grep -c <关键词> client/Assets/Res/Config/DisplayKey/Path_*.asset` 一把看分布（挖孔格子/铲子在 `Path_Other`，HUD 在 `Path_Activity`）。
- **命名** = 文件名去扩展名加 `DK_` 前缀；沿用本节日前缀惯例（`VD_`/`summer_`/`halloween_`…，表在 `reference_x3_client_resources.md`「节日 DK 命名约定」）。
- **规格机检（落盘前必跑）**：
  ```bash
  python C:/ADHD_agent/KB/方法论/tools/art_spec_check.py <png或目录> --slot 124x136 --preview-dir <scratchpad>
  # exit 1 = 比例不对 ⇒ 重出或按槽位裁，禁拉伸；preview 图看缩到投放尺寸后主体还认不认得出
  python C:/ADHD_agent/KB/方法论/tools/x3_img_compare.py --images <复用源.png> <新图.png> --out <scratchpad>/cmp.png
  ```
  出图后四项对齐复用源：尺寸 / 真透明（alpha 最小值 <255）/ 四边边距 / 主体 bbox 占比。白底假透明 → `python C:/ADHD_agent/scripts/flood_remove_white_bg.py <src> --out <dst> --fit 124x136`；圆框头像类 → `avatar_circle_fit.py check|apply`。

### Step 2　开工作区 + 落图 + .meta
- **一律稀疏 worktree，别在 `C:\x3-project` 主工作区动**（常年落后 + 有别人在途改动）：
  ```bash
  git -C C:/x3-project fetch origin
  git -C C:/x3-project worktree add --no-checkout <WT> -b <分支> origin/dev_festival
  git -C <WT> sparse-checkout init --cone
  git -C <WT> sparse-checkout set client/Assets/Res/UI/Spirits/<目录> client/Assets/Res/Config/DisplayKey \
      client/Assets/Editor/Config/DisplayKey .claude/skills/displaykey
  git -C <WT> checkout
  ```
- **.meta 规则**：抄**同目录、同扩展名**的现役件 meta（png=TextureImporter / .bytes=TextAsset），换新 `guid`（全仓查重）+ 新 `spriteID`；
  **已存在的 meta 绝不覆盖**（换 guid = 引用它的 prefab 全断链）。`x3_dk_register.py` 已内置这套（`ensure_meta`）。
- **导入类型**：Inspector 里 Texture Type 必须是 **Sprite (2D and UI)**（meta `textureType: 8`）；Default = 没按图标导入。
- **九宫格**：`spriteBorder: {x: 左, y: 下, z: 右, w: 上}`，跟同族件横比；替换旧图时 `textureType/spriteMode/spritePivot/spritePixelsToUnits/spriteBorder` 全部横比。
- **图集**：该目录若打进 `.spriteatlas`（`grep -rl <sprite名> client/Assets --include=*.spriteatlas` 看同族件在不在图集），新 sprite 还要登记图集三块，漏了零报错空白 →
  `python C:/ADHD_agent/KB/方法论/tools/x3_spriteatlas_insert.py <in> <out> <spec.json>`（位置参数，spec 格式见脚本头注释）。

### Step 3　注册
**① 用工具双写（常规）**：
```bash
python C:/ADHD_agent/KB/方法论/tools/x3_dk_register.py --repo <WT> --ns Activity \
    --objdir Assets/Res/UI/Spirits/ActivityImg \
    --add "DK_img_Activity_xxx_icon=<源png绝对路径>" --anchor "DK_img_Activity_xxx_icon=<同族现役DK>"
python C:/ADHD_agent/KB/方法论/tools/x3_dk_register.py --repo <WT> --ns Item --objdir <原目录> --repoint "DK_xxx=<新png>"   # 改指向
python C:/ADHD_agent/KB/方法论/tools/x3_dk_register.py --repo <WT> --ns Item --verify-only                                  # 只体检
```
- `--repo` 必传（不传落主工作区），看输出 `CLIENT =` 那行确认落对；`--objdir` 必传（默认 `ItemIcons`，不看 `--ns`）。
- `--add` 必配 `--anchor`（插在同族上一批件之后，keys/values 同锚）；链式锚点按 key 升序逐个跑。
- ⚠️ 工具会把文件**重命名成 DK 去前缀**（`tiamat_t2_face1.png` → `img_memorial_card_92_face1.png`）。同族按角色名等别的约定命名时**别用工具**，手工照它的规则写（Display 末尾追加 / Path 同下标插两段 / guid 不复用）。
- ⚠️ 工具末尾打印「必须 LoadFromDisk → Save And Generate Code」**已过时**，别照做，见 Step 4。
- 工具固定写 `exportCode: 0`；代码硬引用的 DK 要改成 1（见 ④）。

**② 手写时的自查**：Display 条目 `key(无DK_)/type/desc/guid/exportCode`；Path 里每个 DK 出现 **3 处**（keys 段 `- DK_x`、values 段 `- key: DK_x`、紧随 `objPath:`），`keys[i]==values[i].key` 逐下标成立；
objPath 指向的文件 `git cat-file -e` 得到、guid 能在 `.meta` 里反查到。`Display_*`/`Path_*` 是全项目共用单文件——**只插自己的条目，不重排、不改别人的行**。

**③ 白名单（tableResInfo.txt）——不是手改的**：导表按「配置表 `DK_` 列（xlsx 第 4 行中文注释含 `DK_`）里**有值**的格子」整文件重生成。
- 配置驱动 DK：把 DK 填进配置那一格 → push → `python C:/Users/linkang/.claude/skills/x3-config-export/scripts/jolt_verify.py <分支>`，jolt 会把新白名单回推 client 仓。**字段标了 DK_ 但那一格空 ⇒ 进不了白名单**。
- 本地想立刻验：本地 `ExportTable.py` 后白名单只在 `gdconfig\Tools\table_exporter\tableResInfo.txt`，要手搬：
  `cd C:/x3-project/gdconfig/Tools/table_exporter && CLIENT_PATH=<client目录> python copy_numeric_files.py`（不传 `CLIENT_PATH` 静默什么都不做）；只提 `tableResInfo.txt`，别带只变了行尾的 8 个 .cs。手插一行只能本地验，下次导表即被覆盖。
- 纪念卡等表导表会校验 DK 存在：跑导表显式 `X3_CLIENT_ROOT=<你的client>`，否则拿主工作区旧注册报假失败。

**④ 代码硬引用的 DK（只写在 C# 里、没有配置表引用）**：光注册进不了有效集 ⇒ 显示成上一张图。两条路：
给它找一个配置表引用（策划自己能做，推荐；例：配成对应道具的 `Item.DK_Icon`），或让客户端程序按仓内 displaykey.md §4-B 补齐（Display `exportCode: 1` + `DisplayKeyConfig.cs` 加 `public const string DK_x = "DK_x";`）。

**⑤ 挪图/改名**：guid 不变但 objPath 失效（编辑器正常、真机丢图）⇒ **精准改那几条 objPath**（`--repoint` 或手改），别为改名跑 Save；复核 `grep -rn "<旧路径>" client/Assets/Res/Config/DisplayKey/` 应 0。

### Step 4　本地验证（Unity 里看到它）
- **默认不点 DK 面板 Save**：Display+Path 两处手写一致即已生效，Save 零收益且会清孤儿；Editor 开着时 pull/脚本写过 DK，Save 会拿旧内存**成批删新 DK**。
  真要 Save（例如要生成 `exportCode:1` 的 const）：关 Editor 重开 → `displaykey_gate.py --pre-save` exit 0 → 面板先 `LoadFromDisk` 再 `Save` →
  `git diff --numstat` + 按 key 集合对账（`git show HEAD:<Path>` vs 工作区的 `DK_` 集合差），有丢立刻 `git checkout --` 回滚。
- **让 Editor 认到新文件**：Refresh（Ctrl+R）→ 右键目录 Reimport →（`EditorSettings.spritePackerMode=4` 时）重打图集 → **退出 Play 再进**；改了 DK 文件或白名单，最稳是**重启 Editor**（静态缓存）。
- **在 Play 模式问运行中的客户端**（Edit 模式闸门不开，是假绿灯）：
  ```bash
  cd C:/x3-project/client && python ../.claude/skills/DebugUtils/scripts/client.py invoke --type TFW.DisplayKeyExtension \
    --member ToDisplayKeyAssetPath --kind call --args "DK_xxx" --arg-types "System.String"
  ```
  新 DK 返 `""`、同族老 DK 返路径 ⇒ 白名单/缓存问题，**与排序/下标无关**。`Has=True` 但路径空 ⇒ 运行时字典旧，退 Play 重进或 `--member Clear` 后多查一次。
- **「显示成别的图 / 灰块」按序排**（前四层命令行即可，别先翻配置、别先重打 AB）：
  ① `grep -c -x "DK_xxx" client/Assets/Editor/Config/tableResInfo.txt`，拿同族能显示的老 DK 做对照（最常见）
  ② Display/Path 两处 + keys/values 三处（`x3_dk_registry_check.py`，见 Step 6）
  ③ 图是不是 LFS 指针（`stat -c%s` <500 字节）、guid 与 objPath 是否同一文件
  ④ 配置那格填的 DK 名、该字段客户端到底读不读（如 `ActvOnline.ActvImg` 只在界面显式传 bgImage 时生效）
  ⑤ 前四层全绿 ⇒ 桥问运行时；DK 也解析对 ⇒ `git grep` 那张**错误资源名**看它配在哪一行，不是你那行 = 代码取值串了。
  一次体检三层（图/注册/白名单）：`X3_CLIENT=<client> X3_TSV=C:/x3-project/gdconfig/tsv python C:/ADHD_agent/KB/方法论/tools/x3_dk_audit.py --keys DK_a DK_b --only-bad`
  （☠ 不设 `X3_TSV` 默认读已禁用的老仓路径）。
- worktree 里注册的 DK 在主仓 Editor 里看不到——要么合过去再看，要么把图+meta+两份 asset 一起拷到 Editor 所在工作区只做本地验证（那份别提交）。

### Step 5　提交
- **只 add 自己的路径**（新 png/meta 先 `git add` 再路径限定 commit）；检出会顺带改 `.githooks/*`，禁 `git add -A`、禁 `git stash`。
- `git diff --cached -- '*Display_*' '*Path_*'` 数 `- key:` 增量**正好 = 自己新增数**，多出来的是别人的在途 DK。
- **不提** `PathAssetList.asset`（`displayKeyTotal` 全局字段，只是字典初始容量）；不提只改了 `guid:` 一行的 `.meta` churn（`git checkout --` 还原）。
- **LFS 自检**：`git show :<png路径> | head -c 60` 应是 `version https://git-lfs` 指针；判远端同不同比 oid，不比字节；禁 `update-index --cacheinfo` 提 png。
- **推送**：client 仓 `dev_festival` 可直推（non-ff 是常态，rebase 后再推，远端禁 force）；`dev` 受保护走 MR；commit message 用 `X3-<单号>` 或 `X3NEW-`。
- **每个目标分支都要「先资产、后配置」**：df 与 qa 的 client 资产**各一份**。加图+改配置 = 4 个 MR（client→df、gdconfig→df、client→qa、gdconfig→qa）。
  提完 df 立刻问「qa 上这个 DK 存在吗」：`git -C C:/x3-project cat-file -e origin/qa:<png路径>` + `x3_dk_registry_check.py --ref origin/qa DK_x`。client 资产可 cherry-pick 到 qa，之后复验四要素。
- **判「推上去了没」只跟 `origin/<分支>` 比**，别信 push 输出、别信本地 HEAD（会被同账号别的会话覆盖）。
- **合并/解冲突**：`Display_*`/`Path_*` 冲突一律**并集**（以目标分支为底 + 追加我方独有块），剔掉目标分支没有资源文件的 DK；合完对两个父都查：
  `[ "$(git rev-parse M^{tree})" = "$(git rev-parse M^1^{tree})" ] && echo 零内容合并`；
  `git diff --name-status --diff-filter=D M^N M | grep -vE '\.(cs|asset|txt|md|json|proto|def)$'` 看实体资源有没有被吃。

### Step 6　收口（调 x3-repo-displaykey；档位说明看它，不在此重复）

> ☠ 2026-10-26 实测：仓内脚本已于 10-19（c659e78d823）迁到 `.agents/skills/displaykey/scripts/displaykey_gate.py`，`.claude/skills/displaykey/` 下只剩 SKILL.md；下文旧路径一律换成 `.agents/...`，稀疏 worktree 记得 `git sparse-checkout add .agents/skills/displaykey`。
```bash
python <WT>/.claude/skills/displaykey/scripts/displaykey_gate.py --pre-commit                                  # 提交前：查重/下标错位
python C:/x3-project/.claude/skills/displaykey/scripts/displaykey_gate.py --pre-build --ref origin/<分支>     # push 后：objPath 存活（CI 口径）
python C:/x3-project/.claude/skills/displaykey/scripts/displaykey_gate.py --feature-done --files <改过的.cs ...>
python C:/ADHD_agent/KB/方法论/tools/x3_dk_registry_check.py --ref origin/<分支> DK_a DK_b                    # 逐 DK：Display/Path/guid✓/path✓
```
- 仓内脚本按自身位置定仓根：从 `C:\x3-project` 那份跑，看的是**主工作区**盘面；worktree 里要跑 worktree 自己那份（sparse 已含 `.claude/skills/displaykey`）。guid 维度要全量 `.meta`，稀疏 worktree 跑不准，`--pre-save` 只在完整工程里跑。
- `--feature-done` 没传 `.cs` / 纯配置驱动时会报 **EMPTY（空跑·无证据）**，≠ 通过——证据以 `--pre-commit` + `--pre-build --ref` + `x3_dk_registry_check` 为准。
- 配置侧同批改动 → 回 `x3-config-export` 走 jolt；节日封包前 → `x3-festival-precheck`。

## ☠ 坑清单（一行一条 → 明细出处；W:=workflow_ R:=reference_ F:=feedback_）
- 只写 Path 不写 Display，下次 Save 被清（世界杯 278 个 / 09-22 又清 30 个）→ W:x3_dk_registration「补 5」· R:x3_client_resources「只写 Path、不写 Display」
- 同一字符串 grep Display 和 Path → Display 恒 0 假阴性（前缀相反；tableResInfo 带 `DK_`）→ W:x3_dk_registration §1 · R:x3_client_resources「tableResInfo.txt 里的 DK 带 DK_ 前缀」
- keys/values 两段不同锚插入 ⇒ 按下标指到隔壁的图，条数还相等骗过粗检 → R:x3_client_resources「索引平行铁律」
- 判乱序不 `.lower()` ⇒ 51 处假阳性 → R:x3_client_resources「判 Path_*.asset key 乱序必须忽略大小写」
- ns 填错（Item/Activity/Other…）整个不显示 → R:x3_client_resources「命名空间别按它是什么猜」
- objPath 指错目录 / 挪图只改 guid 不改 objPath ⇒ 编辑器正常、真机丢图 → W:x3_dk_registration「第三个坑」「坑六」
- guid 手编或死链：当下不坏，下次 Save 被清 → W:x3_dk_registration「两类死链的后果不一样」
- 填一个不存在的 DK 比留空更糟（留空走 prefab 原图，填错沿用上一张）→ R:x3_client_resources「填一个不存在的 DK 比留空更糟」
- 纯代码 DK 没配置引用 ⇒ 进不了有效集，显示成上一张图 → W:x3_dk_registration「第五个坑」+ 仓内 displaykey.md §2/§4-B
- 配置那格为空 ⇒ 字段标了 DK_ 也进不了白名单 → W:x3_dk_registration「根因判据：导表收录 DK 的条件是两个都要成立」
- 本地导表不搬白名单 ⇒ 本地新 DK 一律加载不出 → W:x3_dk_registration「第四个坑」· R:x3_client_resources「白名单不是导表跑完就有」
- Editor 开着 pull 过 DK 就点 Save ⇒ 成批删新 DK；`orphans: 0` 不是安全许可 → W:x3_dk_registration「Editor 开着时 pull/手工写盘的 DK」
- 「配置需要重新保存」模态框冻住 Unity 桥（像卡死）→ W:x3_dk_registration「这个弹窗会把 Unity 桥一起冻住」
- `x3_dk_register.py` 不传 `--objdir` 全落 ItemIcons；会按 DK 名重命名文件 → R:x3_client_resources「落地目录默认写死 ItemIcons」· W:x3_dk_registration「★2026-09-20」③
- 别用 `x3-media\scripts\x3_dk_ingest.py`（只写 Path）→ W:x3_dk_registration §3
- 目录按语义猜（背景放 ActivityImg、拼图格放 ActivityImg）→ R:x3_art_resource_spec「新图落库放哪个目录」
- 用 NewSprite 下 X2 残留图 → R:x3_aidocs_index「UI_Reskin_Guide」
- 图集漏登记 ⇒ 零报错空白 → R:x3_client_resources「sprite 要出图必须三处注册」
- PNG / ProtoGen bytes 走 LFS：`git show` 只给指针，grep 永远 0 → R:x3_repo_lfs_and_pipeline_pitfalls ①「假信号④」
- ☠ **稀疏 worktree 里新文件落在检出范围外 ⇒ `git add` 只打 hint 不入暂存，后面的 commit 照样成功、文件静默漏提**（10-09 俱乐部视频实撞）：先把目录写进 `info/sparse-checkout`，或 `git add --sparse <路径>`；提交后 `git show --stat HEAD` 数文件数。另：想把文件移出检出范围别用 `git rm --cached`（那是暂存删除），改 sparse 规则即可 → 本 skill Step 5
- 整文件 `git add` Display/Path ⇒ 替别人推上在途 DK → W:x3_dk_registration「全项目共用单文件」
- 只合 qa 配置没合 qa 资产 ⇒ 比改前更糟 → W:x3_dk_registration「client 侧资产同步 qa 是独立一步」
- 合并静默吞 png（零内容合并 / 一侧删）⇒ DK 回来了图没回来 → W:x3_client_merge_asset_loss
- DK 跨分支冲突选边 ⇒ 丢一侧 DK → F:x3_branch_strategy「④ DisplayKey 资产跨分支冲突一律并集」
- 合并后同名 DK 出现两次不报冲突 ⇒ 整段 Path 失效 → 仓内 displaykey.md §1「重复 key」（`--pre-commit` 拦）
- 借号建 DK 后 ID 还原没还原 DK 名 ⇒ 串卡面 → W:x3_dk_registration「借号建 DK 的后患」
- 代码**按裸路径**读、不配表的资源（视频 / 图 / 音频 / json）**不用注册 DK**：登记进打包代码 `GameMainLogicEditor/Build/AssetBundleCollect/Tools/Tools.cs` 的 `PathLoadedAssetFolders`（整目录）即可进包；☠ json 等 TextAsset 还要配收集器，否则整包失败（范例 `AssetBundleCollect.HeroClubQte.cs`）。先查 `TFWConfig/BuildConfig/BundleConfig.asset`：`HeroClubVideo` 只收视频且不递归子目录 → R:x3_repo_lfs_and_pipeline_pitfalls「2026-11-12」

## 收工汇报（给用户的最小集）
每个 DK 一行：`DK 名 | ns | objPath | 引用它的配置表.字段`；再附
client commit（分支@sha，已与 `origin/<分支>` 核对）、qa 是否同步、门禁输出摘要（`--pre-commit` / `--pre-build --ref` 退出码 + `x3_dk_registry_check` 结果行）、
白名单状态（jolt 已回推 / 仅本地搬运）、是否 Play 模式实测。**只说「文件层完成」还是「Play 已验证」，别把前者说成「已生效」。**

## 关联
- 门禁：`x3-repo-displaykey`（`C:\Users\linkang\.claude\skills\x3-repo-displaykey\SKILL.md`）→ 仓内 `displaykey` skill
- 出图：`x3-media` · 换皮整案：`x3-reskin-port`· 配置/导表：`x3-config-export` · 封包总检：`x3-festival-precheck` · X2：`x2-dk-manager`
- 口径裁决：`references/conflicts.md` · 合并丢资源全案：`C:\ADHD_agent\KB\方法论\X3客户端仓_合并丢资源事故与审计_20260827.md`

## ☠ 图放进受管图集文件夹以后（2026-11-16）
先看 `client/Assets/TFWConfig/BuildConfig/AtlasPagingConfig.asset` 有没有收录这个文件夹，比如 Nameplate、ItemIcons。收录了的话，新图要进**分页页（_P*）的 packables**，不能只手工追加到主图集。Unity 里跑「Tools/Assets/图集分页/检查并修正受管图集」，再把 _P* 和配置一起提交。漏了这一步，出包会在 `AtlasAutoSplit.ValidateOwnership` 挂掉。收口跑 precheck 的 ATLAS-01。

## ☠ DK 跨分支同步（df → dev）要同 guid（2026-12-09 圣诞两券 !6962）
- 别在目标分支重跑 `x3_dk_register.py`：它会新造 guid，之后 df 合回 dev 时，同一张图会有两份 meta 冲突。
- 正确做法：meta 原样取 `git show origin/<源>:<png>.meta`；png 实体取 `git cat-file -p origin/<源>:<png> | git lfs smudge`。Display 块整段复制源分支的 key、type、desc、guid、exportCode；Path 的 keys 和 values 两段同锚插入。插完跑 `--pre-commit`。
- `x3_row_sync_baseline_check.py` 对 Display_*.asset 会报「冲突 3」，内容是 `desc:` / `type:` / `exportCode:` 这类重复通用行，属于误报。
