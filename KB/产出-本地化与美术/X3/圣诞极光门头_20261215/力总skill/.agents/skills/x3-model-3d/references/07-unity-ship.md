# 阶段 7 · 船皮：入 Unity（FestivalHeroShipBuilder 装配）

类型无关的步骤（工作区与 Editor 状态、落工程、DK、自检原则）见 [07-unity.md](07-unity.md)；本文是船皮的完整装配路线，章节号沿用改名前的 07。

走铜羽战扇 / 金树星辉号 / 圣诞生物船共用的「复刻 Blender 发光」产线：`client/Assets/Editor/BlackFridayMarchSkin/FestivalHeroShipBuilder*.cs`。
完整范例：`AIDocs/Christmas2026-ShipSkin-B/unity/README.md`（2026-12-03 两艘生物船）+ `client/Assets/Editor/BlackFridayMarchSkin/FestivalHeroShipBuilder.XmasCreature.cs`；
`AIDocs/Christmas2026-ShipSkin-C/unity/README.md`（2026-12-04 发条舰 / 天鹅，导出直接读特效预览的 `<K>_fx.blend` 与遮罩、不重算；行进时方向不同的粒子拆两组互相开关）+ `FestivalHeroShipBuilder.XmasToy.cs`。

## 0. 先确认在哪装、Editor 什么状态

见 [07-unity.md](07-unity.md) §1（只在 Unity 打开的工作区装配、每次发命令前查 `isPlaying`、`client.py` 是什么、编译只编一次、域重载后找端口）。

## 1. Blender 导出 + 参数表（每艘船一份，按模板改）

- 导出：模板 `AIDocs/Christmas2026-ShipSkin-B/unity/creature_unity_export.py`（生物船：`blender -b <K_rig.blend> -P creature_unity_export.py -- <K> <大文件导出目录> <AIDocs/<功能>/unity 绝对路径>`）
  / `AIDocs/December-NoReplace-Raffle/ship_concept/unity/hero_unity_export.py`（船 + 部件：`blender -b <ship_fx.blend> -P hero_unity_export.py -- <config.json>`，按 config 走 xmas 等分支）。产出：
  - 大文件：`<Prefix>.fbx`（顶点色 = 槽 0~3 顶点因子、UV2 `fx` = 扫光坐标、UV3 `fx2` = 槽 4~5 顶点因子；根骨上 4 个参考空节点 `FXR_o/x/y/z`）、
    `<Prefix>_tex.png`（烘焙图集 2048）、`<Prefix>_fxmask0/1.png`（1024 线性遮罩）；
  - 入库 json：`<Prefix>/<Prefix>_fxpoints.json`（发射点）、`export_info.json`。
- 参数表：模板 `creature_fx_data.py`（生物船）/ `xmas_fx_data.py`（金树星辉号）。逐行照抄 Blender 特效预览的公式，产出 `<Prefix>_fx.json`（6 槽系数 + 三个动作逐帧参数）、
  `<Prefix>_particles.json`（粒子系统表）、面片贴图 `<Prefix>_fxdisc / _fxring / _fxflake / _fxstar4.png`。

### 发光 shader 的槽（`X3/World/PixelPhong_SRP_FestivalFx`）

`e_i = mask_i × P[K.x] × ( C.rgb × lerp(1, 贴图色, C.a) × (1 + K.y × 呼吸) + B.rgb × lerp(1, 贴图色, B.a) × 光带 )`
- mask_i = 遮罩贴图（`_FxMask0/1` 的 rgb）× 顶点因子（槽 0~3 = 顶点色 rgba，槽 4~5 = UV3）；
- P：0 `_FxGain` / 1 `_FxFlick` / 2 `_FxSailG` / 3 `_FxEye` / 4 `_FxMouth` / 5 常量 1，由动作 clip 的材质曲线逐帧驱动；
- 光带 = `exp(-((uv2.x − _FxPhase)/w)²)`，`_FxPhase` 曲线让金饰从头扫到尾。

### 粒子表的两种触发

- 常驻：按 clip 写发射率 / 寿命（`rate_by_clip` / `life_by_clip`）。
- 只在某个动作里定时爆发（行进水花、鼻息白雾）：`attack=true` + `clip=<动作>` + `duration=<动作时长>` + `bursts`。Builder 按 `clip`
  只在该动作里用激活曲线打开、其余动作恒关；不写 `clip` 时等同旧的攻击粒子（属于 attack）。
  **节点名前缀要在参数表里自己写**：定时粒子的 `name` 以 `FXP_trg_` 开头、攻击粒子以 `FXP_atk_` 开头——Builder 不会加前缀，
  只有离线渲染按这两个前缀认出它们（`FestivalHeroShipBuilder.Particles.cs` 的 `TRIGGER_PREFIX` / `ATTACK_PREFIX`）；
  前缀不对时游戏里照常，离线渲染里的特效时刻会对不上。

## 2. 落工程

```
python scripts/unity/stage_model.py --src <大文件导出目录> --prefix <Prefix> --root <Ship_Xxx> --repo <Unity 所在工作区根> [--dry-run]
```
图集 / 遮罩 pngquant 后落 `client/Assets/Res/Unit/WorldMap/Ship/<Ship_Xxx>/Texture/`，.meta 克隆铜羽同类贴图、新 guid（已有 .meta 保留 guid），面片不量化。
压缩后对照工程现有船皮大贴图的 KB/MP（2026-12 中位约 863 KB/MP），明显偏大就说明没压够。
`AIDocs/<功能>/unity/`（json 参数表）也要在 Unity 所在工作区存在——Builder 的 `DataDir` 从那里读。

## 3. 写本船的 ShipDef（Builder 的 partial 文件）

照 `FestivalHeroShipBuilder.XmasCreature.cs` 新建 `FestivalHeroShipBuilder.<本船>.cs`：

| 字段 | 含义 / 取值 |
|---|---|
| `Dir` / `Prefix` / `RootName` | `SHIP_DIR + "/Ship_Xxx"` / 资源前缀 / prefab 与根节点名 |
| `Scale` | 1.1（同天马 / 铜羽，船长 7 → 7.7）；体量对齐既有节庆船用 `MeasureBounds("<prefab,…>")` 量 |
| `Draft` | 吃水下沉量；Blender 水线 z=0.5 × 1.1 = 0.55。**鼓肚船身（玩具舰、天鹅这类最宽处在水线以上）要再沉**：俯视镜头下设计水线被船肚挡住，浪花带（世界 y 0 ~ −0.45）整圈看不见，用户会说「没有吃水线 / 没有波纹」；发条舰 1.05、天鹅 1.45 才出浪花（2026-12-07）。改吃水要同步改 `FireRoot` 的 y，预览落点同步减 增量 × 预览缩放 |
| `PreviewRadius` / `PreviewDrop` | 装扮页预览胶囊半径（缩放 = 3 / r）与落点（预览模型 `localPosition.y` = drop，`InternalModelManager`）；先给 1.6 / −0.3，配表后进装扮页截图再调。**高船按高度对齐铜羽的预览，别只按船长估**（11-20 金树星辉号按船长给 r 1.23，进游戏桅顶金星、船首金树出框，改 r 1.8）；
r 调大时碰撞胶囊中心 y 也会变、把船往下带（12-07 企鹅 r 2.8 时中心 y 0.30 → −0.08，定稿 r 2.5）。**落点 = 船在预览里的水线世界高度，必须留在水面附近（0 ~ −1.5，看哪段船身进浪花带）**——别为了居中把落点抬高（2026-12-04 发条舰 / 天鹅抬到 +2.0，整条船浮出水面、浪花没了，12-07 返工）。居中用胶囊 center.x / z 沿装扮页镜头水平朝向往远处推（镜头 forward (−0.53, −0.72, −0.45)；推 d 米 = x −0.766d、z +0.643d），共享 `CopyCollidersFromReference` 写死星辰紫的 x / z，在本船装配入口里补写（范例 `XmasToyPreviewXZ` / `ApplyXmasToyPreviewXZ`）。只改胶囊用各船的 `Apply…Preview(…)`，Play 中读预览高度用 `DescribeXmasToyPreview()`，见 §8 |
| `MountName` / `MountBone` / `MountAt` | Idle 特效挂点：在 `MountBone` 下新建节点，位置取 `MountAt` 这些 `FX_*` 的平均 |
| `FireRoot` | 开火点（船根坐标，不随骨骼动）= Blender `(x, z, y) × Scale − (0, Draft, 0)` |
| `FxName` / `CandidateDir` | 特效名前缀 / 候选目录（复刻发光版基本用不到） |
| `FxShader = true`、`AtlasPrefix = null` | 走发光 shader 产线、用本船自己的图集 |
| `DataDir` | `"AIDocs/<功能>/unity"`（相对仓库根） |

再加一键入口 `Build<本船>()`（`AssetDatabase.Refresh()` 后对每个 ShipDef 调 `Build`）、离线渲染入口、Play 投放入口、观感调参入口
（照抄范例的 `SetXmasCreatureLook`）。

**观感参数必须登记**：`FestivalHeroShipBuilder.Particles.cs` 的 `FxLook` 表按 Prefix 给船体材质写底色倍数 / 高光色 / 高光强度 / 光泽，
装配时由 `EnsureFxMaterial` 写进材质。**不登记就沿用模板船（深渊蟹盗）的弱高光 0.2 / 0.19 / 0.17、底色 ×1**，进游戏偏黑。
起步值用铜羽那组：底色 ×1.4、高光 (0.55, 0.48, 0.35) × 1.2、光泽 0.9（现网参照：感恩节高光 0.52 / 0.65 / 0.76、周年庆 0.77 / 0.68 / 0.39 × 1.5）；
在 Play 大地图里用调参入口对着天马试，定下来回填表。图集本身要先按 [05](05-light-bake.md)「亮度对齐同类现网资产」提亮，落工程时 `stage_model.py --tex <提亮版> --only tex`。
共享 Builder 文件（`FestivalHeroShipBuilder.cs` / `.Particles.cs`）只在确有新能力时改，新字段一律做成可选、旧船参数表不受影响，并在汇报里点明回归面。

## 4. 编译 + 装配

```
client.py --port <端口> recompile
client.py --port <端口> eval --code "UnityEditor.EditorUtility.scriptCompilationFailed"
client.py --port <端口> invoke --type "X3.EditorTools.BlackFriday.FestivalHeroShipBuilder, Assembly-CSharp-Editor" --member Build<本船> --kind call
```
`Build` 依次：导入 FBX 并写导入设置 → 抽 clip、建 Animator 控制器与动画配置资产 → 建发光材质（换 shader 后重新写回星辰紫的渲染队列 3103 与水线参数，
否则水线浪花被海面盖住）→ 首次复制深渊蟹盗船壳为 prefab → 换内嵌模型（下沉 `Draft`、转 180°：Blender 船头 +Y 经 FBX 落在 −Z、缩放 `Scale`）→
从星辰紫复制预览碰撞体 → 关阴影、外扩蒙皮包围盒 → 指 Animancer → 写发光曲线 → 建挂点 → 建粒子。
看返回行：`fx curves N`、`particles N (attack M)`、`anchor residual=0.00cm`（参考点映射残差，应接近 0）、开火点坐标。
`client.py` 默认单次请求 30 s 超时，首次装配（含 FBX 导入）会超——`invoke` / 离线渲染一律带 `--timeout 900`；已超时的不代表失败，Editor 照样装完，
等它能响应后再执行一次（可重复执行、保留 guid）取回返回行。
装完 `git status` 确认只新增了本船目录与 `Res/Unit/Animation/<Prefix>_anim.asset`，没有改到别的资源。

## 5. 离线渲染自检

`Render<本船>Preview(outDir)`（主视角 + 与天马 / 其它节庆船同框）、`Render<本船>Frames(outDir, "idle:12,walk:8,walk:20,idle:0:E")`（按动作帧渲，`E` = 只看自发光）。
逐项和 Blender 特效预览同一帧对：光晕 / 雾团大小、水花时刻、发光槽范围。图贴给用户。

## 6. DK 登记

```
python scripts/unity/register_dk.py --repo <Unity 所在工作区根> --entry "Model|Ship_Xxx|Assets/Res/Unit/WorldMap/Ship/Ship_Xxx/Ship_Xxx.prefab|行军皮肤-<节日> <船名>"
```
船模型是 Model 类 exportCode 0（由 `UnitTroop__UnitConfigTroop.tsv` 的 `DK_Prefab` 列引用，不加常量）。过闸命令、并发写入与历史欠账的处理见 [07-unity.md](07-unity.md) §3。
航迹 / 命中这类独立特效 prefab 另登记 Effect 并 `--duration` 写 EffectDurationConfig。

## 7. Play 大地图自检

本地服在跑才做（`tasklist` 看 GameServer / MapServer）；进来前不在 Play 的，看完要退出 Play 恢复原状。
1. 查 `isPlaying` = false → 记时刻 T0 → `invoke --type "UnityEditor.EditorApplication, UnityEditor.CoreModule" --member isPlaying --kind set --args true`；
2. 等服务端日志（`server/GameServer/bin/Debug/net8.0/logs/game-<sid>.<日期>.log`）里 `LoginAck` 的时间戳晚于 T0，再等 `UIMain` 显示
   （`invoke --type GameMainLogicEditor.SirenTracking.SirenTrackingE2E --member DumpWindows --kind call` 里出现 `UIMain [state: Shown`）；
3. 进大地图：`invoke-chain --type Logic.G --steps "Player:get" "GetMeta:call:scene" "TryEnterWorldMap:call"`；
4. 进图后屏幕中心是自己的主城，直接投放船会压在主城模型和玩家名牌上：先 `FocusWorldOffset(0, -60, 0)`（`FestivalHeroShipBuilder.Christmas.cs`，沿镜头前方挪 60 m 到空海），
   再 `Spawn<本船>OnWorld(yaw, spacing, state)`（与天马启航号并排，spacing 10；yaw 200 朝镜头、110 侧向行进）；
5. 截图：`python scripts/unity/play_shot.py --port <端口> --out <png> --hide-ui`（临时关 UI 相机，截完自动恢复）；
6. 看：船头朝向与天马一致、吃水（下半没入海面、水线浪花）、发光与粒子都在、体量相当；
   **亮度要量**：截图里去掉海面蓝色像素，比船身像素亮度的中位 / p90（0~255）。2026-12-03 提亮前天马 135 / 190、鮟鱇 69 / 186、海象 58 / 194——
   亮部差不多、中间调只有一半就是「偏黑」；铜羽当时调到 105 / 194（同屏感恩节 114 / 235）被认可；
   12-04 鮟鱇 / 海象按 05 提亮 + `FxLook` 铜羽那组之后：同屏天马 137，鮟鱇 126（0.92）、海象 105（0.77），一次到位；
   黑白分明的造型例外：12-07 企鹅中位只有天马的 0.39，但大半是黑背（造型本身），亮部 p90 反而比天马高——这种别按「中位低 = 偏黑」硬提，
   把数据摆给用户定；要提只动 `FxLook` 底色倍率（Play 里用本船的 `Set…Look` 即时试，不用重烘）；
7. `DespawnFromWorld` → `isPlaying=false` → 再查一次确认已退出。

## 8. 收尾

- `AIDocs/<功能>/unity/README.md`：产物表、重建步骤、对共享 Builder 的改动、自检截图（压成 jpg 放 `shots/`）、没做 / 没验证项；主 README 加「进 Unity」一节指过去。
- 配表上架后的游戏内验证（范例 `AIDocs/Christmas2026-ShipSkin-C/config/README.md`）：
  - 本地服不用重启：只把导表改动的 bytes 拷进 GameServer / MapServer 的 `bin/.../ProtoGen`、`AllTableDataMd5.txt` 只改这几行，telnet `!gm gmreloadgameserver`（23220）/ `!gm gmreloadmapserver`（23221）；
    服务进程读的是 `bin` 里那份，不是客户端目录，导完表不拷进去就热重载不到。
  - 解锁 `SirenTrackingE2E.Gm("gmadditem <永久道具> 1")`；换装 `invoke-chain --type Logic.G --steps "Player:get" "GetMeta:call:ship" "OnShipChangeSkin:call:1,<皮肤>"`；
    装扮页按界面 ID 打开（`WndMgr.Show(int id, …)`，`UIShipPersonalization` = 1223640481），默认显示当前穿的皮肤——**别点列表格子**：循环列表回收复用，按节点点击会落到别的格子。
  - 调预览参数后要关掉装扮页、清对象池（`Singleton`1[[Services.Pool.UObjectPool.GameObjectPool, GameMainLogic]], TFW.Common` 的 `Instance.Clear()`）再开，池里旧实例带旧胶囊。
  - **水线要进游戏看，离线渲染看不出**：装扮页和大地图各截一张，放大船底跟同屏的天马 / 金树星辉号比，船底接水处要有一圈白浪花和海色；装扮页开页默认显示「上次打开的船槽」那条船当前的皮肤，新登录时槽记录为 0 会落到第一格，先 `invoke-chain --type UI.PanelTabRecord --steps "TabIndex:get" "ShipTab:set:1"`。
    同一船槽关页再开时 `SwitchTab` 不触发、默认选中第一格，要对装扮页实例调 `OnClickSlot(1)`（12-07 企鹅验证时踩到）。
  - `client.py invoke-chain` 的步骤里写不了 `argTypes`，碰到重载方法（`WndMgr.Get(int)`、`Hide(int, bool)`）就直接 POST `http://127.0.0.1:<端口>/invoke` 带 `argTypes`；
    「关页 → 清池 → 开页 → 选中当前船 → 截图」的写法见 `AIDocs/Christmas2026-ShipSkin-C/config/README.md` 末尾。
  - 测试前记下测试号的船皮 / 套装 / 航迹，测完还原；套装部件皮肤不能 `OnShipChangeSkin` 直接换回（1037070），用 `ReqWearWholeSkinSuit`，
    且客户端缓存的船体不会跟着变（现存问题），以服务端为准（telnet REPL 读 `ShipMeta.GetShipData`）。
- 不在本技能内、要另起的下游：配表上架（`ShipSkin` / `Skin` / `Item` / `UnitConfigTroop`、道具图标、多语言 → `x3-config-edit`，参考 `AIDocs/BlackFriday-MarchSkin/unity_hero/edit_hero_tables.py`）；
  航迹 / 命中特效（金树星辉号做法见 `AIDocs/December-NoReplace-Raffle/ship_concept/README.md`）；装扮页预览大小（配表后截图调）；真机。
- 提交由用户来；汇报里列清楚改动文件与回归面。

## 9. 整船重做、替换已上架的船（12-07 发条玩具舰 → 企鹅玩具舰）

用户对已上架的船说「整个重新出」时，新船从第 1 段重走；新船进 Unity、用户说「切换然后删掉老的」之后再做下面这些
（记录见 `AIDocs/Christmas2026-ShipSkin-C/config/README.md` §发条玩具舰 → 企鹅玩具舰 切换 + 删旧）：
- **ID 不变**：`ShipSkin` / `UnitConfigTroop` / `Item` 号和投放位都不动，只换模型 DK、图标、名字、描述和 16 语种文本
  （范例 `AIDocs/Christmas2026-ShipSkin-C/config/switch_to_penguin.py`，行级编辑、可重复执行；`Pack` / `Reward` 等表备注列里的旧船名一并改）。
- **图标**：`AIDocs/BlackFriday-MarchSkin/blender/bf_render_icon.py` 渲新船的 rig blend → `AIDocs/Christmas2026-ShipSkin-C/config/stage_icons.py`
  落 `ItemIcons/New/icon_global_ship_skin_<key>.png` → `scripts/unity/register_dk.py` 登记 Item 类 DK。
- **导表与本地服验证**：导表三步（ExportTable → GenCSharp → copy_numeric_files）后按 §8 拷 bytes、gmreload，进游戏看换装、装扮页、多语言，测完还原测试号。
- **删旧船**（先按 guid 和名字全仓核对外部引用；删文件用 `rm`，不用 `git rm`）：
  - 资源连 .meta：`Res/Unit/WorldMap/Ship/<旧船>/` 整个目录、`Res/Unit/Animation/<旧前缀>_anim.asset`、旧图标；
  - DK：`Display_Model` / `Path_Model` 与 `Display_Item` / `Path_Item` 各删一条（Path 的 keys / values 删同一下标）；
  - 图集 `.spriteatlas`：旧图标在 packables、哈希表、`m_PackedSprites`、`m_PackedSpriteNamesToIndex` 四处各一行（后两者同下标）；
  - Builder：旧船的 ShipDef 与预览偏移、对比渲染 / Play 投放里对它的引用、`FxLook` 里那一条；
  - AIDocs 里旧船的记录和仓库外大文件留档不删。
- **检查**：`py .agents/skills/displaykey/scripts/displaykey_gate.py --pre-commit`、`.agents/skills/displaykey/scripts/check_objpath_alive.py`（悬空 DK 应为 0）。
