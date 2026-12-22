# 圣夜号船皮 + 配套航迹（2026-12-17 起）

## 用户原话
- 「极光驯鹿和航迹应该是记错了，当时说根据圣夜号建一个新模型和对应的航迹」「这个得重出」（12-17）
- 用途：圣夜截击日榜奖励（Reward 5130006 前10 永久船+永久航迹 / 5130021 11-20 永久航迹+7d船 / 5130022 21-50 7d航迹）。
  现配的是旧船 15025/15022（ShipSkin 10 极光驯鹿号，2025 圣诞旧船）+ 星海极光航迹 15783/15780（Skin 3049，第2包已在 98222522 另用，不能挪）。

## 方向
- 概念 = 游戏内打击目标原图 `client/Assets/Res/UI/Spirits/XmasCannon/XmasCannon_Ship.png`（圣诞海盗帆船：红帆圣诞帽骷髅、积雪、红绿船身金边、船首大炮），不另出概念图。
- 新 ID 预留：ShipSkin 51、航迹 Skin 3050，道具号待查四支空号。

## 资产类型卡（参照 Ship_Xmas26Penguin，数取自 x3-model-3d SKILL 12-10 样例；本机各工作区未检出该 prefab，未复量）
| 项 | 值 |
|---|---|
| shader | X3/World/PixelPhong_SRP_FestivalFx（3103） |
| 面数 | 9024 三角 |
| 贴图 | 图集 2048 + 发光遮罩 1024 |
| 动作 | idle 60 循环 / walk 40 循环 / attack 36（30fps） |
| 主贴图亮度中位 | 0.338 |
| DK ← 表 | DK_Ship_*（Path_Model）← UnitTroop__UnitConfigTroop.tsv；船皮 ShipSkin 表 |

## 流水
- 12-17 第3段：run3d.py 提交混元 3.6（前缀 SYH，大文件 D:/X3/tmp/XmasCannonShipSkin/SYH，cut.png 直接用原图透明底未再抠）。日志 run3d.log。
- 12-17 更正：圣夜号已有 12-10 的混元高模 **HY_PA**（游戏内 XmasCannon_Ship.png 就是它的渲染图），用户定稿过 e1c 方向。本地大文件曾被清，已从 GRFal 原地址重新下载到 D:/X3/tmp/XmasCannonShipSkin/HY_PA/HY_PA.glb（43MB）。
  上面那次 SYH（拿渲染图再跑混元）是重复提交，作废留档，不用。
- 12-17 第4段：remesh.py h3d12k（记录目录 船3D/3d，产物 D:/X3/tmp/XmasCannonShipSkin/HY_PA/RM_h3d12k.glb），日志 remesh.log。
- 12-17 第4段结果：RM_h3d12k.glb 10642 三角（企鹅 9024，船皮上限 1.5 万），7433 顶点，3 个连通块，贴图 3×2048（底色/金属粗糙/法线），包围盒 1.898×0.777×1.590；非流形边 406。对比图 remesh_对比.jpg（上高模 / 下低模）：帆、骷髅印、旗、船头炮、积雪都保住，外观和高模几乎一致。待用户看后进 4.5 绑骨。
- 12-17 4.5~6 段（前几轮已做，补记）：绑骨 + 动作（动作审阅_v1、动作审阅_v2_开炮），航迹预览 v1~v3，6.3astra 验收（验收_6.3astra/验收结论.md：🔴 浪花是光球不是连续 V 形、🔴 中心金线要细、红雾收窄约 30%）。
- 12-17 第5段 烘焙：bake_light 2048，烘焙结果中位 0.256 偏暗 → 先只给绿色像素加饱和/亮度（占 9.6%，对 🟡3 船身绿不够显），再按铜羽目标分位提亮，中位到 0.36。对比图 烘焙_v1/（bake_cmp.jpg = 烘焙前后上船效果，atlas_提亮前后.jpg）。
- 12-17 第6段 航迹 v4（航迹预览_v4/）：两侧改成连续 V 形白浪带、原来的光球从 10 个减到 5 个且变小变暗；中间换成细暖金核心，红雾收窄约 30%，远端降饱和；金星芒 + 3 个六角雪晶。cmp_v3_v4.jpg 上 v3 下 v4，cmp_128px.jpg 是地图实际尺寸模拟，walk_hero/walk_map.mp4 是两个机位。
- 12-17 第7段 入工程（不碰 C:\x3-project 和共享 Unity）：新建稀疏 worktree **E:/X3Worktrees/xmas-syh-ship-1217**，分支 **feature/xmas-syh-ship-1217**（基于 origin/dev_festival 542852e441e），本地提交 **3e052b3f0319**，没推送、没开 MR。LFS 对象写在 D:/X3/tmp/lfs-syh。
  - ID：ShipSkin 51 圣夜号 / UnitConfigTroop 401051 / 航迹 Skin 3050 圣夜航迹 / 道具 15794 圣夜号（7d）、15795 圣夜号（永久）、15796 圣夜航迹（7d）、15797 圣夜航迹（永久）。这些号在 df / dev / qa / master、近 20 天的 150 个远端分支和本机其它 worktree 里都没被占用。
  - 日榜奖励：5130006 前 10 名 = 永久船 15795 + 永久航迹 15797；5130021 第 11-20 名 = 永久航迹 15797 + 7 天船 15794；5130022 第 21-50 名 = 7 天航迹 15796（原来发的是极光驯鹿号 + 星海极光航迹）。
  - 资源：船 FBX + 7 张贴图、Builder partial（FestivalHeroShipBuilder.XmasHolyNight.cs）、fx/particles 参数表；航迹 prefab 照 3049 克隆（XmasHolyNightFx）；两张道具图标（船用烘焙图集渲染，航迹图标是程序化占位）进 AtlasItmeIcons_P11；DK 双写 3 条 + tableResInfo 4 条；Text 8 行 AI 16 语种。本地 ExportTable exit 0，ProtoGen 改动 5 张表 + 16 语 i18n + md5。图标预览、遮罩自查图、航迹贴图在 入工程_v1/。
  - 剩余 Unity 步骤见 worktree 里的 AIDocs/Christmas2026-ShipSkin-HolyNight/README.md：编译 → BuildXmasHolyNightShip → 登记 DK_Ship_Xmas26HolyNight（Path_Model，prefab 装配出来后才能登记）→ 航迹进 Play 对形态 → 自检渲染/世界地图亮度。
  - 没做：Unity 编译 / 装配 / Play / 真机；验收 🟡4~7（积雪、帆面精度、动作差异、后坐）。
