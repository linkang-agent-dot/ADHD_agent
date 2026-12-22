# 阶段 4：低模重拓扑（面数按资产类型卡；船皮 ≤ 1.5 万三角面）

工具：`scripts/model3d/remesh.py <记录目录> <大文件目录> <前缀 ...> [-v h3d12k,auto,tri12k,h3d<N>k] [--dry-run]`
（GRFal `remesh_3d_model`，`bake=true` 把高精贴图烘到低模；各前缀 × 各档并发；产物 `<大文件目录>/<前缀>/RM_<档>.*`）。

**默认只跑 Hyper3D Low Poly 一档**（2026-12-04 用户：「后面都用 hyper3d，不浪费额度了」）。另两档只在用户点名要对照时用 `-v` 加上。

**面数预算不是 1.5 万的类型**按类型卡点档：`-v h3d<N>k`（Hyper3D，face_limit = N × 1000；`tri<N>k` 同理是 tripo 三角面）。
船皮实测 face_limit 12000 实出 0.9~1.0 万（下表），预算按这个比例留余量；提交前先 `--dry-run` 看参数——GRFal 任务提交后撤不回。

## 各档实测（船皮，输入约 95~99 万面）

| 档 | 参数 | 结果 | 结论 |
|---|---|---|---|
| **h3d12k（默认）** | Hyper3D Low Poly、face_limit 12000 | 0.9~1.0 万纯三角；连通块少更封闭；只出 GLB（导出尺寸归一不同，长约 1.9，`prep_rig.py` 统一缩放）；三张 2048 贴图 | 细件、细长独立件、成片薄羽都保得最好；四艘里没出过丢件 |
| auto | tripo、四边面、自适应 | 1.28~1.48 万三角；底色 4096；GLB + FBX | 鮟鱇 / 海象最好；但发条船**丢了整段钥匙轴**、天鹅**翅膀羽毛切碎贴图撕裂**（`AIDocs/Christmas2026-ShipSkin-C/3d/remesh_zoom_*.jpg`） |
| tri12k | tripo、三角面、face_limit 12000 | 1.6~1.8 万 | 超标——`face_limit` 不是硬上限 |

纯三角对绑骨的影响：刚体件（钥匙、明轮、城堡）和轻度摆动（颈、翼、鳍）都没问题；只有大幅张合的部位（鮟鱇下颌）四边面更顺，必要时再点名跑 auto 对照。

## 检查

```
blender -b -P scripts/model3d/remesh_check.py -- <glb/fbx> <输出目录(绝对路径)> [nowire]
python scripts/model3d/remesh_sheet.py <输出 jpg> <标题> "<行标签>=<检查目录>" ...
blender -b -P scripts/model3d/edge_probe.py -- <glb>
blender -b -P scripts/model3d/cull_check.py -- <定版 fbx> <输出目录(绝对路径)>
```

- `remesh_check.py` 打印 `CHECK game_tris / quads / tris / border_edges / islands / size_xyz / images`，渲 3/4 前、3/4 前线框、3/4 后、大地图俯 50°。
  环境变量：`NORENDER=1` 只统计；`RES` 分辨率；`ONLY=q34_front,q34_wire` 只渲指定几张；`MERGE` 合并距离。
- `remesh_sheet.py` 每行一个档：原版 / auto / h3d… 并排给用户看。细件（胡须、尖顶小屋顶）要再放大渲 1600 看。
- 线框图里出现穿出画面的长斜线：先跑 `edge_probe.py`——最长边只占包围盒对角线 9%、无细长三角时，是 Wireframe 修改器在退化顶点上的伪影，不是几何。
- **定版 FBX 必须过单面渲染检查** `cull_check.py`（船皮材质单面、背面剔除；其它类型参照材质也单面时同样要过）：脚本开背面剔除、品红底、6 机位渲；
  破洞能直接看穿到品红，法线朝内的面整块消失。把「被模型包围、不连外背景」的品红块逐个放大看：落在本该透空处（鳍棘之间、牙缝、铁链围出的空当）就没问题。
  重拓扑结果有几百条边界边很正常（壳与壳相嵌处，被遮住）；别用射线奇偶法估法线朝内——上百个互相穿插的壳会让它失真。

交付：定版模型路径写进 README（Hyper3D 档是 `RM_h3d12k.glb`；auto 档是 `RM_auto_1.fbx`），进入绑骨（`prep_rig.py` 两种都认）。
