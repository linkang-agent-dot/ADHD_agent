---
name: project_x3_q_lobby_prototype
description: X3 Q版大厅（后宅式 2D 斜45° + 蔚蓝档案咖啡厅来访/冷却/点她加好感）游戏内原型：代码位置、决策、接服务端路径
metadata:
  node_type: memory
  type: project
  modified: 2026-10-20
---
# X3 Q版大厅原型（2026-10-20）
- **入口文档**：`C:\ADHD_agent\KB\产出-交互原型\X3_Q版家园_游戏内原型_20261020\方案.md`（摸底结论 / 架构 / 节点契约 / 风险 / 三层工期）
- **代码**：worktree `C:\x3-wt-qhome`，分支 `feature/q-homeland-poc`（基于 df ce4adc25ee2，**未提交、未 push**），`client/Assets/Scripts/UI/QLobby/` 9 个新文件，现有文件改动为 0；离线编译 0 新增（探针验证过有效）；**还没在 Editor 实跑**。
- 运行：`UI.QLobby.QLobbyDebug.Open([chibiDir])`，素材没到时用代码画的占位小人。
- **决策**：①不塞进 3D 酒馆（Home.unity 是透视相机、能绕 Y 转、走 NavMesh，2D 纸片会插模型），改成单独的 UGUI 2D 界面，界面由代码建（先例 PlayVideoGuide.cs:296）；②不用 BehaviorDesigner（只用于引导）也不用 Render.FSM（得有人在 Unity 里建 ScriptableObject 资产），写纯 C# 状态机；③遮挡 = 家具和人放同一层，按脚底屏幕 y 每帧重排；④来访名单 = 固定洗牌，种子 = 段号 × 玩家ID，服务端可用同一公式复算校验；⑤好感目前是客户端假数据，不写 HeroMeta。
- **接服务端**：照 HeroClubMeta.ReqInteract → ack → HeroMeta.UpdateHeroFavor 抄一套 `HeroClubLobbyInteractReq/Ack`，冷却存进 HeroClubData.lobbyInteractTimes（按英雄组归一），见方案 2.2。
- **素材契约**：3/4 面朝右下单朝向 + 镜像；每个动作一个子目录放单帧 PNG + chibi.json（displayHeightPx / 每个动作的 fps、loop、pivotPx 左上角原点、next）；样例在方案目录 `chibi.json.示例`。
- 工期：原型剩 0.5~1 天（实跑调参）；第一期正式版约 10~11 程序人日；付费点（家具摆放 / 主题）另算 3~5 天。
- 废弃：`_废弃_3D酒馆方案草稿代码/`（塞 3D 酒馆、借 HeroShow 挂点的旧方向）。
- **10-21 场景底图工具（3D 家具自动搭房间截图，给「AI 人物放进去违不违和」做底图）**：脚本 `C:\x3-wt-qhome\client\Assets\Editor\QLobby\QLobbySceneShot.cs`（单文件零依赖，PreviewScene 隔离，Edit 模式跑，入口 `X3.QLobby.EditorTools.QLobbySceneShot.RunDefault(outDir)` / `Run(outDir, json)`），离线编译 0 新增，**未实跑**；入口文档+一键 runner（拷入→编译→调用→删→核 git status）=`KB\产出-交互原型\X3_家园场景底图_20261021\README.md` / `run_sceneshot.py`。关键口径：家具格 0.5 m、房间单元 6.5 m、地砖 1.625 m、墙皮模型 +Z 朝房间内、墙纸挂点 = 墙中心+F·(-2.27+1.5k,0,-0.1)。☠ 仓库 Home.unity 现值就是 8 月被判「太红」的暖光 V2（未回滚），所以工具默认 orig/v2 两套光照都出。
- **10-21 下午 RunMovie（Q版序列帧人物在3D房间走动录 mp4）**：同文件新增 `RunMovie(outDir, chibiDirsJson, scriptJson)`（SpriteRenderer+Sprites/Default 广告牌、脚底 pivot、lean 绕脚底后仰防压扁、HeroShow 挂点=落座点、走路 walk_front/back+镜像、逐帧 PNG→ffmpeg），runner=`run_scenemovie.py`，离线编译 0 新增，**未实跑**；静帧 Run 13:47 已实跑成功。
- **10-21 傍晚 RunMovie v3**（坐下穿帮/走路打滑修正）：☠ 家具 `HeroShow` 挂点 = 3D 英雄**根节点站位**（绯梦沙发 y=0、坐垫前 0.29m），不是臀部位置；坐姿落座点要在挂点挂 Role_M_40 + 采 RoleAnima01 里 HeroShow 名对应控制器（Furniture_Sit→Furniture_SitLady.controller）后取骨盆。v3 加了身高/落座校准对照帧、坐的家具自动朝人物、走速=步长÷动画周期、45°折线+转弯停顿、walkFps 14、时长自动；未实跑。
- **10-21 晚 3D 方向（蔚蓝档案式）**：新增 `RunMovie3D(outDir, scriptJson)`（现役 3D 英雄按 RunMovie 脚本演，HeroShow 挂点坐，RoleAnima01 动作，follow 镜头）+ `RunHeroRef(outDir, heroesJson, optsJson)`（AI 换装参考帧：alpha 黑白差分抠图 + 场景版 + frames.json 像素坐标），runner=`run_qlobby3d.py movie3d|heroref`，未实跑。☠ 克里斯塔尔 1008 的 HeroSkin DK_Model=DK_Role_Gem→`OutsourcingRes/Gem/Role_Gem.prefab`（不是 Role_M_8）；点击逗弄动作=Interactive04/05/06（UnitInteractConfig.teaseAnimNames）。
- **10-21 晚 AI 3D 克里斯塔尔进房间**：RunMovie3D 加 AI 分支（actor.fbx/clipIdle/Walk/Sit/Greet/heightM/material），runner=`run_ai3d_movie.py`（拷 4 个 retarget FBX 到 `Assets/Editor/QLobbyTmp/`→Generic→录→整目录含 .fbm 删除→核 git status）；坐 = 现役 Role_M_40 挂 HeroShow 坐姿的骨盆点，AI 根节点按自己坐姿骨盆倒推；出 compare_sit_role_vs_ai.png；未实跑。
