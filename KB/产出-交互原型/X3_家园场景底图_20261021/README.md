# X3 家园场景底图（3D 家具自动搭房间 + 截图）— 2026-10-21

**这是什么**：一个 Unity 编辑器脚本。用 X3 现有的 3D 家具和房间皮（门/柱/墙 + 地板 + 墙纸），在一个隔离的临时场景里自动搭出一间敞开的小房间，按固定的斜 45° 俯视角截图。截出来的图用来回答「AI 做的人物放进家园会不会违和」。
**状态**：静帧 `Run` 已于 10-21 13:47 在主工程实跑成功（12/12 件家具，4 张图在 `out_20261021\`，场景没弄脏，git status 回到基线）。10-21 下午新增录像入口 `RunMovie`（Q 版人物在房间里走动，出 mp4），**离线编译通过，还没实跑**，见第七节。

| 东西 | 位置 |
|---|---|
| 脚本（唯一真源） | `C:\x3-wt-qhome\client\Assets\Editor\QLobby\QLobbySceneShot.cs`（worktree 分支 `feature/q-homeland-poc`，未提交） |
| 一键跑（拷入 → 编译 → 调用 → 删掉 → 核对） | 本目录 `run_sceneshot.py` |
| 布局示例（换皮 / 改摆放用） | 本目录 `layout_example.json` |

## 一、怎么跑

前提：主工程 Unity 开着、**不在 Play**、没有在编译，并且按 [[workflow_x3_shared_client_temp_record]] 第 1 步现场确认过没有别的会话在用（看 `isPlaying`、主工程最近几分钟有没有别人新写的文件）。

```bash
# 默认布局，两套光照各出一份（共 4 张图 + shot_meta.json）
python "C:\ADHD_agent\KB\产出-交互原型\X3_家园场景底图_20261021\run_sceneshot.py" "C:\ADHD_agent\KB\产出-交互原型\X3_家园场景底图_20261021\shots_v1"

# 自定义布局 / 房间皮 / 镜头
python run_sceneshot.py <输出目录> --layout layout_example.json
```

脚本自动做这几步：
1. 把 worktree 里的 `.cs` 拷到 `C:\x3-project\client\Assets\Editor\QLobbySceneShot.cs`。它会编进 Assembly-CSharp-Editor，不需要 asmdef。
2. 调 `AssetDatabase.ImportAsset` 和 `Refresh`，等编译和域重载完成。
3. 用直连桥调 `X3.QLobby.EditorTools.QLobbySceneShot.RunDefault(outDir)`，或者 `Run(outDir, json)`。
4. 删掉 `.cs` 和 `.cs.meta`，再 Refresh 一次，然后核对主工程 `git status` 条数回到跑之前的数。

**预计耗时**：编译加域重载 1～3 分钟（取决于工程大小）。出图本身估计 10～30 秒，第一次加载家具资源会慢一些。删文件后还要再编译一次，又是 1～3 分钟。合计约 5 分钟（估算，没实测）。

手动调桥（不用 runner 时）：
```python
from x3_unity_bridge import inv
inv({"type": "X3.QLobby.EditorTools.QLobbySceneShot", "member": "RunDefault", "kind": "call",
     "args": [r"D:\out"], "argTypes": ["System.String"]}, timeout=600)
```

**产出**：`room_orig.png` 和 `room_v2.png`（1920×1080 整间），`closeup_orig.png` 和 `closeup_v2.png`（1080×1080 近景），以及 `shot_meta.json`。meta 里记了每张图的相机参数、每件家具在图上的像素框和落脚点、画面中心「1 米有多少像素」，后面往图里放人物时可以直接用来定大小和站位。

## 二、默认布局

房间是 2×2 段墙，13 m 见方，也就是 26×26 格（1 格 = 0.5 m）。镜头在右前方，**拿掉了朝镜头的前墙和右墙**；门开在后墙第 2 段。房间皮全用基础款：普通横梁 1001001、普通地板 2001001、普通墙纸 3001001。

格子坐标以房间左前角为 (0,0)，x 向右，z 向后（离镜头越远 z 越大）。

| # | 家具 | ID | 占格 | 位置(x,z) | 朝向 | 英雄可坐/互动 |
|---|---|---|---|---|---|---|
| 1 | 壁炉 | 21001005 | 4×2 | 7,24（后墙正中） | 0 | |
| 2 | 钢琴 | 31001050 | 4×4 | 1,21（左后角） | 0 | |
| 3 | 绿植花盆 | 31001020 | 2×2 | 12,24 | 0 | |
| 4 | 吧台 | 11101001 | 5×3 | 19,15 | 0 | SalespersonShow |
| 5 | 实木床 | 31001048 | 4×5 | 1,9（靠左墙） | 270 | Sheep |
| 6 | 绯梦沙发 | 31001052 | 3×2 | 1,14（靠左墙） | 270 | Furniture_Sit |
| 7 | 客厅灯 | 31001064 | 2×2 | 1,18 | 0 | |
| 8 | 红色方毯 | 51001001 | 6×4 | 7,12（地毯层） | 0 | |
| 9 | 齿轮转椅 | 31001058 | 3×3 | 14,12 | 90 | Furniture_SitDrink |
| 10 | 永恒长椅 | 31001087 | 5×3 | 1,2（靠左墙前段） | 270 | Furniture_Sit |
| 11 | 风景画（墙饰） | 41001010 | — | 后墙挂点 2（壁炉上方） | — | |
| 12 | 猫咪画（墙饰） | 41001006 | — | 左墙挂点 1（长椅上方） | — | |

近景的中心在格子 (11,14)，大约是地毯、沙发和转椅这一块起居区，画面竖向覆盖 7 m。

**layoutJson 能改的东西**：
- 房间：`roomSegX/Z`（墙段数）、`frameSkin/floorSkin/wallpaperSkin`（任意 FurnitureSkin ID）、`doorWall`（back / left / none）、`doorSeg`。
- 光照：`lighting`（orig / v2 / both）。
- 镜头：`camPitch/camYaw/fov`（fov ≤ 0 时改用正交）、`closeupX/Z/Size`、`width/height/closeupPx`、`supersample`、`bg`。
- 家具：`items[]`，每件填 `id`（或直接给 `path` prefab 路径）、`x/z`、`rot`。墙饰改填 `wall` + `slot`。另外有 `scale`、`sizeX/sizeZ`。
- 给了 `items` 就整组替换默认布局，不给就沿用默认。
- 家具表（155 行）和皮肤表（48 行）已经写进脚本，是 dev_festival `ce4adc25ee2` 当时的快照。以后新加的家具不在快照里，直接写 `path` 就行。

## 三、摸到的参数和出处（都在 origin/dev_festival 上读的）

### 格子与房间结构
| 参数 | 值 | 出处 |
|---|---|---|
| 家具格子 | 0.5 m | `EasyBuildSystem/Core/Common/Constants.cs` `PerSize`；Home.unity `FurnitureArea` perSize 0.5、size 39×51 |
| 房间单元 | 6.5 m（13 格），酒馆 3×3 个单元 | Home.unity `RoomArea` perSize 6.5、size 3×3 |
| 地砖 | 1.625 m，砖的轴心在最小角 | Home.unity `FloorSkinArea` perSize 1.625、12×12；`FurnitureFloor_01.prefab` BoxCollider center 0.8125 |
| 墙 / 门 / 柱 | 墙段 6 m 长（碰撞盒 6×2×0.41）；柱 0.5 m，立在 6.5 m 网格点上；墙段间距 6.5 m | `BuildPfbs/Wall_Empty_Model.prefab`、`Pillar_Empty_Model.prefab`；Home.unity 里 23 段墙、16 根柱、1 个门的实例坐标（门在前墙第 2 段） |
| 墙皮朝向 | 墙皮模型挂在 Root/ModelRoot/Root 下（自带 180°），运行时 `WallBehaviour.LookAtUnlockRoom` 会把 Root 翻转，让 OutDirection(0,0,-1) 指向房间。结论：**墙皮模型的 +Z 朝房间里** | `WallBehaviour.cs` + Home.unity 里 `OutDirection.z = -1` 覆盖 |
| 墙纸 / 墙饰挂点 | 每段墙 4 个：墙中心 + F·(-2.27+1.5k, 0, -0.1)，F 的 -Z 朝房间里；门段只有 k=0 和 3，起点 -2.19。墙饰的位置和朝向 = 墙纸格的位置和朝向 | `Wall_Empty_Model.prefab` / `Door_Empty_Model.prefab` 层级；`WallFurnitureController.Transform.cs` GPosition |
| 家具落位 | 根节点转 `rot`；碰撞盒 = Size×0.5，中心取模型根 BoxCollider.center；把旋转后碰撞盒的最小角（y 置 0）对齐到格子坐标 | `PieceManager.InternalPlacePrefab` / `GetOccupySize`，`PieceBehaviour.Min` setter，`PieceBehaviour.Load.ResetCollider`，`BoundCalculator.GetBounds`，`BuildAreaBase.GetWorldPos` |
| 房间皮怎么生效 | 门、柱、墙在 Home.unity 里都是固定的「空壳」实例，换皮只换里面的模型（`ChangeFrameworkSkin` 用 Door/Pillar/WallDisplaykey）；墙纸用 FloorMaterial 列的 DK 换每个墙纸格；地板皮的 Size 全是 1\|1，不涉及跨砖贴图 | `BuildManager.API.cs`，`BindDataBase.GetMaterialTilingAndOffset` |
| 默认摆放参考 | 吧台 11101001 在格子 16,18，朝向 0（格子从 FurnitureArea 原点算，比房间原点往前多 11.6 格的室外地） | `FurnitureDefault__FurnitureDefault.tsv` |
| DK → prefab | 运行时直接读 `Assets/Res/Config/DisplayKey/Path_*.asset` 的 key/objPath（会处理 YAML 折行），找不到再按文件名兜底 | `Path_Furniture.asset`、`Path_FurnitureSkin.asset` |

### 灯光与后处理
| 参数 | 值 | 出处 |
|---|---|---|
| 管线 | URP，线性空间，HDR 关，阴影距离 50，硬阴影 | `ProjectSettings/GraphicsSettings.asset` → `Assets/Data/UniversalRP/BootUniversalRP_Asset.asset` |
| 主光 | 平行光，旋转四元数 (0.11067, 0.54305, -0.71524, 0.42576)，约等于 Euler(60.6, 38.2, 0)；颜色 (0.97, 0.9386, 0.7579)，强度 1.65，色温 7143K | `Res/Weather/Fish/Prefab/Home_WeatherSystem_Day.prefab` 的 Light；颜色和强度取 `WeatherUtils.UpdateByCfg` 在中午（`DayProcess=0.5`）时的值，配置在 `Home_WeatherSystem_Day.asset` |
| 地面 shader 的全局变量 | `_GlobalShadowCol`=(0, 0.179, 0.708)，`_GlobalShadowAlpha`=0.2，`_GlobalMainLightCol`=主光色。不设这几个，地板暗部会发黑 | `DayNightCycle.cs` → `WeatherUtils.cs`；shader `X3/Tavern/AddLight_Ground` |
| 家具 shader | `X3/Tavern/AddLight_Shadow(_GPUinstance)`：只用 URP 主光、环境光 SampleSH 和一个写死的补光，不读 `_Global*` | `Res/Shader/X3/Tavern/`，`Res/Shader/X3/Include/Light_Utils.hlsl` |
| **光照预设 orig**（默认会出） | 暖光 V2 之前的冷色三段环境光：天 (0.49, 0.66, 0.90)，中 (0.53, 0.60, 0.65)，地 (0.06, 0.10, 0.20)；不开后处理 | `Editor/TavernWarm/TavernWarmV2Tool.cs` 里的 `kOrig*` |
| **光照预设 v2**（默认也会出） | 仓库里 Home.unity 现在的值，也就是暖光 V2：天 (0.60, 0.56, 0.47)，中 (0.58, 0.55, 0.48)，地 (0.14, 0.11, 0.08)，后处理用 `VP_TavernWarm_V2`（对比 +15、滤色 (1, 0.98, 0.949)、白平衡 +6、暗角 0.28） | Home.unity RenderSettings + `TavernWarmVolume`；`Res/Furniture/TavernWarm/VP_TavernWarm_V2.asset` |

⚠ **注意**：8 月看实机时，暖光 V2 被判「太红」否掉了。但仓库里 dev_festival 的 Home.unity **现在用的仍然是 V2 的值**（`ac4660ffea8` 落地，至今没有回滚）。所以「酒馆现在长什么样」和「被认可的画风」不是同一套，脚本默认两套都出，让人对比着看。另外，218 个材质的暖乘（`_BaseColor`×(1, 0.95, 0.88)）已经烤进了材质本身，orig 预设也去不掉这一层，所以 orig 会比 V2 之前略微偏暖。

### 镜头
| 参数 | 值 | 出处 |
|---|---|---|
| 游戏家园相机 | 透视，FOV 65，俯角 48°、偏航 -29°，高度 5～17 m | `Res/Camera/HomeCameraCtroller.prefab` 的 `Normal` 虚拟相机 |
| 本脚本默认 | 透视 FOV 30（小视角，透视变形小，方便抠图合成），俯角 48°（和游戏一致），偏航 -45°（标准斜 45°，能同时看到两面墙），自动取景把整间房装进画面；近景是 1080 方图，竖向覆盖 7 m | — |
| 抗锯齿 | 先按 2 倍尺寸渲，再缩回目标尺寸（URP 资产里 MSAA=1，所以不靠它） | — |

## 四、风险（实跑时可能出问题的地方，按可能性排）

1. **家具朝向可能整体反了**：「rot=0 时家具正面朝镜头（-Z）」是推断的，依据是吧台默认朝向 0、而游戏相机从 -Z 方向看过来。如果截出来靠墙的家具都是背对着的，在 layoutJson 里把 rot 加 180。
2. **墙纸 / 墙饰可能偏半格或凹进墙里**：墙纸 prefab 的轴心在中点还是左边，是从挂点间距 1.5 m、墙长 6 m 推出来的（推断为中点），没看过模型本身。
3. **环境光**：预览场景的环境光靠 `Unsupported.SetOverrideLightingSettings` 生效（Unity 自己的 PreviewRenderUtility 也是这么做的，这里用反射调用）。如果这个方法不可用，摘要里会报警告，环境光就会沿用当前打开场景的设置。每张图的摘要都会打印「球谐 DC」，三个数全是 0 就说明环境光没算出来，家具暗部会发黑。
4. **URP 在编辑模式下 `Camera.Render()` 渲预览场景**：一般能用（模型 Inspector 预览走的就是这条路），但后处理 Volume 会不会作用到预览场景的相机没实测过。脚本把 Volume 放在一个没人用的 layer 上，并让相机只认这个 layer，避免吃到当前打开场景的全局 Volume。
5. **粒子和动画**：编辑模式下没有 Play，壁炉的火靠 `ParticleSystem.Simulate(2s)` 预跑；带 Animator 的家具只做 Rebind，可能停在初始姿势。
6. **墙看起来很矮**：墙皮碰撞盒只有 2 m 高。酒馆本来就是矮墙敞开式的话没问题；如果截出来墙特别矮，说明本来就长这样，不是脚本的 bug。
7. **编译环境**：拷进去之后，整个工程要能编过才会出类型。如果别的会话有没写完的代码编不过（10-19 猜酒杯出现过），runner 会在 10 分钟后报「类型不可用」。这时就停手，不要去修别人的文件。
8. **当前场景脏标记**：脚本只往预览场景里放东西，不碰当前打开的场景。摘要会打印跑之前和之后的脏标记。如果从「否」变成了「是」，不要保存，重开一下场景就行。
9. **全局 shader 变量**：跑的时候会临时改 3 个 `_Global*`，跑完在 finally 里还原。如果当前打开的是 Home 场景，`DayNightCycle` 每帧本来也会重写这几个值，所以不会有残留影响。

## 五、决策记录（为什么这么做）

- **为什么不实例化游戏里的 `Wall_Empty_Model` 空壳，而是直接摆皮肤 prefab**：空壳的模型要等运行时 DK 加载器异步加载，编辑模式里调不起来。直接按「空壳 Root 链的累计变换」摆皮肤 prefab，结果和游戏一样，也不依赖业务代码。
- **为什么家具表、皮肤表要写进脚本**：要求是单文件、零依赖。客户端运行时读的是 ProtoGen 二进制表，离线读太重；写成快照，加上可以直接填 `path` 兜底，就够用了。
- **为什么用 PreviewScene，不用 Additive 场景**：Additive 场景会被当前打开场景里的灯和 Volume 照到，而且会出现在 Hierarchy 里，可能干扰别的会话。PreviewScene 里的灯只照它自己，相机也只看它自己。
- **否决的方案**：在 Home.unity 里直接摆家具再截图。这要改场景，还要进 Play，和「别人占着 Unity、主工作区有在途改动」的约束冲突。

## 六、换皮清单（以后想换一套房间 / 家具出图）

- 骨架（不用动）：`QLobbySceneShot.cs` 和 `run_sceneshot.py`。
- 皮（换这里）：`layout.json` 里的 `frameSkin/floorSkin/wallpaperSkin`、`items`、`lighting`、`camYaw/camPitch`。
- 可选的房间皮 ID：门柱横梁 1001001～1001014，地板 2001001～2001019，墙纸 3001001～3001015。完整名字表在脚本里的 `SkinRows`。

## 七、录像：Q 版人物在房间里走动（RunMovie，10-21 新增，未实跑）

**入口**：`QLobbySceneShot.RunMovie(string outputDir, string chibiDirsJson, string scriptJson = null)`。
- `chibiDirsJson`：形象目录的 JSON 数组，比如 `["D:/a","D:/b"]`；只给一个目录字符串也行。每个目录里要有 `chibi.json` 和各动作的帧目录，格式和 `QChibiAnimData.cs` 顶部注释一致。
- `scriptJson`：行为脚本，不给就用默认脚本。示例见本目录 `movie_script_example.json`。脚本里还可以带 `"layout": {...}` 换房间布局，写法和静帧的 layoutJson 一样。

**跑法**：
```bash
# 用爱莉希雅小样帧（默认），两个人物都用这一套
python run_scenemovie.py "<输出目录>"
# 克里斯塔尔帧到了以后：A 用克里斯塔尔，B 用爱莉希雅
python run_scenemovie.py "<输出目录>" --chibi "<克里斯塔尔目录>" "C:\ADHD_agent\KB\产出-交互原型\X3_Q版家园小样_20261020\04_序列帧" --script movie_script_example.json
```
拷入、编译、删除、核对 git status 的流程和 `run_sceneshot.py` 一样。

**产出**：
- `frames_closeup/0000.png …`（默认 15 s × 30 fps = 450 帧，1080×1080）
- `movie_closeup.mp4`：Unity 里调 ffmpeg 合成；Unity 里找不到 ffmpeg 时，runner 会在外面补合成
- `camera:"both"` 时再加一套 `frames_room/` 和 `movie_room.mp4`（1920×1080）

**默认脚本**（坐标单位是格子，一格 0.5 m）：
- **A**：从后墙门口 (19.5, 24) 出发，走到地毯中间 (10, 14)（约 5.3 s），站 2 s，走到绯梦沙发正面（约 2.5 s），坐下 4 s，起身站着直到结束。
- **B**：在吧台前 (21.5, 13.5) 站 3 s；被「点」一下，播 react（没有 react 动作就原地小跳两下，约 1.2 s）；然后走到钢琴前 (4, 19.5)（约 7 s），站着直到结束。
- 总长 15 s。近景镜头会自动把两个人的全部活动范围框进画面（四周外扩 1.2 m）。如果想要固定机位，就在脚本里给 `closeupX/closeupZ/closeupSize`。

**做法和口径**：
- **人物怎么做成 3D 里的「纸片」**：
  - 用 `SpriteRenderer` 加内置 `Sprites/Default` 材质：不受光，开深度测试，前面的家具能挡住人。
  - 脚底锚点取 chibi.json 的 `pivotPx`（站立是两脚中点，坐姿是臀部）。
  - 纸片先绕 Y 轴转到和相机同一个偏航，再以脚底为轴向后仰 `lean`×相机俯角。默认 lean=1，正对相机，画面不会被压扁。lean=0 是严格竖直，人会被压成原来的约 0.67 倍高（cos48°）。往后仰的是上身，所以不会插进地板。
- **身高**：idle 第一帧里，「脚底锚点到最高的不透明像素」这段长度算作 `heightM` 米（默认 1.6）。所有动作都用同一个缩放比例。
- **脚下阴影**：一张程序生成的椭圆软阴影片，坐下时变小变淡。
- **走路用哪套帧**：
  - 屏幕上往下（朝镜头）走用 `walk_front`，原画朝右下，往左走时镜像。
  - 往上走用 `walk_back`，原画朝左上，往右走时镜像。
  - 缺 `walk_front` 就用 `walk`；缺 `walk_back` 就依次用 `walk_front`、`walk`；都没有就用 `idle`。爱莉希雅小样帧只有 idle/walk/sit/sleep，所以往上走时也用正面的 walk。
- **坐在哪**：
  - `walk` 带 `furniture` 时，人走到家具正面的站位（占地中心沿家具正面外推「半个深度 + 0.35 m」）。
  - `sit` 时用 0.3 s 挪到落座点。落座点优先取家具 prefab 里名叫 `HeroShow` 的挂点，游戏里英雄模型就挂在这个点上；绯梦沙发、齿轮转椅、永恒长椅、实木床的 prefab 都有它。挂点贴着地面时，高度改用 `sitHeight`（默认 0.42 m）。也可以在步骤里用 `sitX/sitZ/sitY` 覆盖。
- **逐帧推进**：固定步长 1/fps。家具上的粒子（壁炉的火）每帧 `Simulate(dt)` 往前推一步；渲染用 2 倍超采样。

**步骤（steps）写法**：

| op | 怎么写 |
|---|---|
| walk | 填 `x/z`，或者填 `furniture` 走到那件家具的正面；可加 `speed`（米/秒） |
| idle | `t` 秒；t≤0 表示一直站到结束 |
| sit | 填 `furniture`，`t` 秒（默认 4）；下一步不是 sit 时自动起身 |
| react | 播 react 动作一遍 |
| play | 用 `clip` 指定任意动作名，播 `t` 秒 |

顶层参数：`duration`、`fps`、`camera`（closeup / room / both）、`lighting`（orig / v2）、`heightM`、`lean`、`walkSpeed`、`sitHeight`、`closeupX/Z/Size`、`closeupMargin`、`width/height/closeupPx`、`supersample`、`shadow`、`makeMp4`、`ffmpeg`（ffmpeg 路径）。

**风险**（录像部分，按可能性排）：
1. **sit 帧的锚点**：如果 HeroShow 挂点在座面上方，或者在模型里的偏移和预想的不一样，坐下后人会浮空或陷进沙发。看片后用 `sitY`/`sitX/sitZ` 调。
2. **纸片往后仰，上半身可能被身后的家具切掉**：比如坐沙发时沙发靠背在人身后。被切的话，把 lean 调小（比如 0.5），或者把坐姿位置往镜头方向挪一点（`sitX/sitZ`）。
3. **走路不绕障碍**：直线穿过去。默认路线已经避开了家具，改脚本时自己留意。
4. **SpriteRenderer + Sprites/Default 在 URP 编辑模式预览场景里**一般能正常渲（没有 LightMode 标签的 pass，URP 按 SRPDefaultUnlit 来画），但没实测。如果人物不出现，先看摘要里有没有报错。
5. **耗时**：450 帧，每帧渲染加 PNG 编码估计 60～120 ms，单机位约 0.5～1 分钟，`both` 翻倍。runner 给桥设的超时是 30 分钟。
6. **爱莉希雅小样只有 idle/walk/sit/sleep**：没有 walk_back 和 react，所以往上走也是正面，「被点」用小跳代替。克里斯塔尔的帧到了以后用 `--chibi` 换上就行。

### 7.1 v3 修正（10-21 傍晚，针对 v1 片子「坐下穿帮、走路不自然」；离线编译通过，未实跑）

**问题出在哪**：绯梦沙发的 `HeroShow` 挂点在 y=0、坐垫正前方 0.29 m。游戏里 3D 英雄的根节点站在这个点上，靠坐姿动画把屁股挪到坐垫上。v1 直接把挂点当成落座点，所以人坐在了沙发「旁边偏前」的地方。

**改了什么**
1. **比例校准**
   - 在预览场景里实例化 `Role_M_40.prefab`，量渲染包围盒高度，以它作为 2D 人物身高（`heightM` 不填时自动用它）。
   - 对每件要坐的家具，把英雄挂到 `HeroShow` 节点（位置和朝向都用节点的）。动作按家具表 HeroShow 列的名字在 `RoleAnima01.asset` 里找到对应控制器，比如 Furniture_Sit → `Furniture_SitLady.controller`，取第一个 clip。
   - 用 PlayableGraph 手动采样第 0 帧；失败就退回 `AnimationClip.SampleAnimation`。
   - 取骨盆（`Bip001 Pelvis` 或人形 Hips）的世界坐标，往下沉 `hipDrop`×身高，作为臀部落座点。
   - 出对照帧 `calib_<家具ID>_3d英雄.png` 和 `calib_<家具ID>_2d人物.png`：同一机位，分别是 3D 英雄坐着、2D 坐姿首帧放在校准落座点。默认对绯梦沙发和永恒长椅各出一组，脚本里坐过的家具也会出。
2. **坐**
   - 坐的家具自动转成正面朝人物朝向：默认朝右下；sit 步骤写 `flip:-1` 就朝左下。偏航 -45° 时右下就是世界 +X，所以这两件靠左墙的家具本来就朝 +X，不用转。
   - 坐着时广告牌后仰比例用 `sitLean`（默认 0.25），竖向放大 1/cos(剩余夹角)，保证屏幕上的身高不突然变矮。
   - 落座点再沿家具正面往外挪 `sitForward`（默认 0.08 m）躲开靠背。扶手在人前面时，靠深度测试挡住人。
   - 步骤里可以用 `sitOffsetX/Y/Z`（米）微调；坐着时不画脚底阴影。
3. **走路**
   - 速度自动按「步长 ÷ 动画一圈时长」算：步长 = `strideRatio`(0.65) × 身高 × `cyclesPerClip`(1)，按当前用的动作逐帧算，所以脚底不打滑。每个 walk 动作算出来的走速会打印在摘要里。
   - 路线拆成沿屏幕 45° 对角线的折线（右下 / 左上 / 右上 / 左下；偏航 -45° 时就是世界 ±X / ±Z），先走长的那段。步骤里写 `direct:true` 可以改回直线。
   - 转弯处停 `turnPause`(0.12 s)，停的时候放 idle，并先转身。
   - 所有 walk* 动作的帧率统一用 `walkFps`（默认 14，覆盖 chibi.json 里的值）。
4. **时长自动**：`duration` 默认 0，先空跑一遍脚本，等所有人演完再加 `tail`(1 s)。脚本给的时长不够时也会自动加长，摘要里会写明。

**新的默认脚本**（坐下后一直坐到结束）：
- **A**：从 (14, 17.5) 往左上走到 (10, 17.5)，停 1 s；往左下走到 (10, 4.5)；再往左上走到永恒长椅正面，坐 4 s。
- **B**：在 (8, 19) 站 2 s；播 react；往左下走到 (8, 15.5)；再往左上走到绯梦沙发正面，坐 4 s。

**跑法**（和之前一样；不要再在脚本里写死 `heightM`、`walkSpeed`、`duration`，否则会盖掉校准和自动计算）：
```bash
python run_scenemovie.py "<输出目录>" --chibi "<克里斯塔尔 frames 目录>" "<爱莉希雅 04_序列帧 目录>"
```

**实跑后先看什么**：
1. 对照帧 `calib_*_3d英雄.png` 和 `calib_*_2d人物.png`：臀部位置、身高是否对得上。
2. 摘要里的「身高校准」「校准 xxx：骨盆…→ 落座点…」「自动走速」三行。

**风险**：
- 坐姿 clip 是 Lady 版控制器（Furniture_SitLady）。如果 Role_M_40 的骨骼和它对不上，采样后骨盆不会动，落座点就会退化到挂点高度附近，对照帧一看就知道。
- 克里斯塔尔的 walk_front 有 24 帧。如果这 24 帧里其实是两个走路循环，自动算出的走速会慢一半，把 `cyclesPerClip` 设成 2。
- 走速自动算之后，片子可能比原来长（路线 + 慢速），实际时长看摘要。

## 八、3D 英雄入口（10-21 晚；离线编译通过，未实跑）

方向调整：用户想走蔚蓝档案路线，房间是 3D，人物也是 3D，两者走同一套渲染。所以新增两个入口，都在同一个 `QLobbySceneShot.cs` 里，`Version` 为 `2026-10-21d-movie-calib-3d`。一键脚本是 `run_qlobby3d.py`。

**克里斯塔尔用哪个模型**：Hero 1008 和它的几款皮肤，在 HeroSkin 表里 `DK_Model` 都是 `DK_Role_Gem`，对应 `Assets/Res/Unit/Role/OutsourcingRes/Gem/Role_Gem.prefab`，**不是 Role_M_8**。爱莉希雅 1040 是 `Role_M_40.prefab`。两个模型都是 Bip001 骨骼，材质的 shader 是 `X3/Tavern/Role`：不读雾，也不读 `_Global*` 变量。

### 8.1 RunMovie3D（优先用这个）—— 3D 英雄在房间里演脚本
```bash
python run_qlobby3d.py movie3d "<输出目录>" [--script xxx.json]
```
- **脚本**：格式和 RunMovie 一样（actors[].steps 里写 walk / idle / sit / react / play），房间、默认镜头角度、自动时长也一样。每个 actor 可以多写一项 `"prefab"`；更多参数放在 `"extra3d": {...}` 里，比如 `prefabs`、`stride3D`、`reactClip`、`turnRate`、`followFill`、`groupFill`、`heroShadow`、`compareChibi`。不给脚本就用默认脚本：A 是克里斯塔尔（Role_Gem），坐永恒长椅；B 是爱莉希雅（Role_M_40），先被点一下播 Interactive04，再坐绯梦沙发。
- **动作**：都在 `RoleAnima01.asset` 里按名字解析。
  - 待机用 `idle`，走路用 `walk`。
  - 坐的动作取家具表 HeroShow 列的名字，比如 Furniture_Sit 对应 Furniture_SitLady。
  - react 默认用 `Interactive04`，就是游戏里的点击逗弄（`UnitInteractConfig.teaseAnimNames`）。play 可以填任意动作名，比如 SitDrink01、BunnyDance、Visit01。
- **逐帧推进**：每帧用 PlayableGraph 采样一次；失败就退回 `AnimationClip.SampleAnimation`。
- **走速**：walk 动画自带根位移时，走速按动画位移算，渲染时把动画自己的位移扣掉，改由脚本移动。是原地动画时，走速 = 0.8×身高 ÷ 一圈时长。路线照旧拆成 45° 折线。人物朝向平滑转到移动方向，转身速度 540°/s；转弯超过 30° 时先原地转身再走。
- **坐**：英雄根节点放到家具的 `HeroShow` 挂点上（位置和朝向都用挂点的），和游戏里 `PieceBehaviour.AddExtraModel` 的挂法一样；从站位滑过去用 0.35 s。
- **镜头**：`camera` 默认是 `follow`，每帧框住所有人并平滑跟随：单人时人物占画面 55% 高，多人时整组占画面长边的 80%。另有两种：`static` 是整段活动范围用一个固定机位；`room` 是整间房间。`both` 等于 follow + room。
- **产出**：`frames3d_<机位>/`、`movie3d_<机位>.mp4`。另外出 `compare_3d.png`、`compare_2d.png`、`compare_3d_vs_2d.png`：在同一位置、同一机位下，左边是克里斯塔尔 3D 模型 idle，右边是 2D 克里斯塔尔帧，2D 的身高按 3D 实测缩放。

### 8.2 RunHeroRef —— 给 AI 换装用的参考帧（备用）
```bash
python run_qlobby3d.py heroref "<输出目录>" [--heroes heroes.json] [--opts opts.json]
```
- **姿势**：每个英雄出这几组，`fps`=30：
  - idle_rd（站立朝右下，默认只出第 0 帧，`idleLoop:true` 时出整个循环）
  - sit_31001052（挂到绯梦沙发的 HeroShow 上，用 Furniture_SitLady）
  - walk_rd、walk_lu（原地走一个循环，分别朝右下、朝左上）
  - react_Interactive04（`reactClips` 里可以写多个）
- **两版**：
  - `alpha/`：家具全部关掉，保留光照和人物自阴影。分别用黑底、白底各渲一次，在线性空间里做差，抠出精确的透明度，不依赖 shader 有没有写 alpha。
  - `scene/`：带场景的全图。
- **画面**：1024²。同一个英雄所有姿势用同一个镜头距离，站立时人物约占画面 70% 高。每个姿势的镜头固定在它第 0 帧的人物中心，整段不动，方便帧间对齐。
- **frames.json**：每帧记录 `footPx`（两脚中点贴地）、`hipPx`（骨盆）、`headPx`、`bboxPx`（左上角为原点），以及相机距离和角度。

**风险**：
1. **动作对不上骨骼**：RoleAnima01 的动作是给 Role_M_* 系列（顾客、HeroShow）用的。Role_Gem 的骨骼如果和这些动作对不上，克里斯塔尔会摆不出姿势或动作走样。对照帧和 movie 第一帧一看就知道。
2. **采样回退时可能报错或姿势错**：PlayableGraph 采样失败时，`SampleAnimation` 遇到 Humanoid avatar 可能报错，或者摆出错误姿势。
3. **镜头取景可能过大**：人物包围盒是按「所有子节点」的位置算的。如果模型下面挂着离身体很远的特效或辅助节点，取景框会被撑大。
4. **透明版没有地面接触阴影**：因为地板被关掉了。需要接触阴影的话，用 scene 版。

## 九、AI 生成的 3D 克里斯塔尔进房间（10-21 晚；离线编译通过，未实跑）

素材取 `X3_AI三维人物试做_20261021\20_干净首帧_自然下垂\retarget\kr_natural_{idle,walk,sit,greet}_rt.fbx`，是那边定稿的 4 个动作。
每个 FBX 里都同时带着模型、Mixamo 骨骼（23 根，`mixamorig:*`）、动作和内嵌贴图（Color、Normal），4 个文件的骨骼层级完全一样。

```bash
python run_ai3d_movie.py "<输出目录>" [--script 模板.json（里面写 {TMP} 代替临时目录）] [--keep]
```

**runner 做什么**：
1. 把 `.cs` 拷进 `Assets/Editor/`，把 4 个 FBX 拷到 `Assets/Editor/QLobbyTmp/kr_*.fbx`。
2. Refresh，等编译完成。
3. 调 `RunMovie3D`。
4. 清理：删掉整个 QLobbyTmp 目录（包括 Unity 抽出来的 `.fbm` 贴图目录）、`QLobbyTmp.meta` 和 `.cs/.meta`，Refresh，再核对 git status 回到跑之前的条数。

用到的那份脚本会存成 `<输出目录>/script_used.json`。

**C# 这边**：
- **导入设置**：actor 写了 `fbx` 就走 AI 分支。临时目录里的 FBX 统一设成 **Generic**、导入动画；idle、walk、sit 循环播放，greet 只播一次。安全限制：只改 `Assets/Editor/QLobbyTmp/` 下的导入设置，别的路径一律只读。动作直接用 FBX 自带的 clip，4 个文件骨骼层级相同，Generic 按路径就能绑上。
- **朝向**：按左右脚到脚尖的方向自动把模型正面转到 +Z。不准的话设 `noAutoFace:true`，再用 `yawOffset` 手动修。
- **身高**：按蒙皮包围盒缩放到 `heightM`（默认 1.54 m，和现役英雄一样），脚底贴地。没带蒙皮的 MeshRenderer（Tripo 有时会带一个 2 m 的球体骨骼显示体）直接关掉。
- **走路**：walk 动画自带根位移时，走速 = 动画位移 ÷ 时长，渲染时把动画自己的位移扣掉，改由脚本移动，所以不会滑步；是原地动画就按步长算。
- **坐**：先让现役 Role_M_40 挂到 HeroShow 上、播 Furniture_SitLady，量出它坐下时的骨盆位置；再倒推 AI 模型根节点该放哪，让 AI 自己坐姿的骨盆落在同一点。也就是沿用校准过的座位，只是换成按骨盆对齐。
- **材质**（`material`）：
  - 默认 `lit`：新建 URP Lit，金属度 0、光滑度 0.15，贴回 basecolor。贴图先从导入出来的材质上取，取不到就到同目录或 `.fbm` 目录里按名字找 Color。
  - `unlit`：不受光。
  - `role`：复制 Role_M_40 的材质，再把贴图换上去。
  - `keep`：保留导入出来的材质；如果它在 URP 下显示粉红，自动退回 lit。
- **默认脚本**：从后墙门口 (19.5, 25.5) 进来，沿 45° 折线走到地毯中间 (10, 14)；停 1 s；播 greet 挥手；走到绯梦沙发正面坐下 5 s。镜头单人近景跟随。
- **坐姿对照**：同机位出 `compare_sit_role.png`、`compare_sit_ai.png`，左右拼成 `compare_sit_role_vs_ai.png`（左边现役 Role_M_40，右边 AI）。

**风险**：
1. **项目里可能有全局模型后处理器**：如果项目里有针对所有 FBX 的 AssetPostprocessor，它可能会改掉临时 FBX 的导入设置。脚本在导入后会再把设置覆盖回来，但要看实跑结果。
2. **朝向判断依赖脚尖骨骼**：脚尖骨骼朝向不规整的话会判错，表现为人横着走或倒着走。
3. **骨盆对齐不保证不穿模**：AI 坐姿的大腿长度、弯曲角度和现役不一样，骨盆对上了，腿也可能穿进坐垫或悬空。看对照帧，必要时用 `sitOffsetX/Y/Z` 微调。
4. **FBX 单位换算后缩放倍数可能很怪**：Blender 导出的 FBX 换算成 Unity 单位后，缩放倍数可能很大或很小。摘要里会打印原始高度和缩放倍数。
