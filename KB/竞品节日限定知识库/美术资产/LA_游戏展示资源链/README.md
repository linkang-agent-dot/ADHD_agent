# LA 四款主城：游戏展示资源链

目标：为“游戏内怎么展示，网页就怎么展示”提供真实装配依据。当前完成原件、参数与控制轨静态核实；尚未取得完整运行时组合 GIF，不能标为展示完成。

补核入口：[Shader与Timeline平台核查](Shader与Timeline平台核查.md)。已独立核到标准 `Unity.Timeline` 程序集、原 Shader 仅 GLES3 / Vulkan、普通根无 GPU 自定义组件、原108 APK 为 Gamma，以及世界场景全局参数；Android实际播放仍由主线验收。

入口：[机器装配清单](LA_四款_游戏展示装配.json)、[静态核验](静态核验.json)。全量节点、原始 Timeline 图和场景 YAML 留在 `D:\gamelab_cache\la_display_chain_20261117\`，没有改共享图库、主索引或原包。

## 已核到的完整根与动画

|主城|MapSkinInfo → ModelConfigLv1|选定 UI / 世界根内粒子数（各）|Timeline 完整周期|主要控制轨|
|---|---|---:|---:|---|
|黑鸦堡垒|1002 → 202 → build_pifu_shuishanghuati|5|10.6667 秒|stand、2 条效果控制轨|
|诡奇小屋|1005 → 205 → build_pifu_guiyixiaowu|19|13.3333 秒|idle、8 条效果控制轨，含扫帚分时表现|
|幻想之城|1013 → 213 → build_pifu_huanxiangzhicheng|36|10 秒|idle、5 条效果控制轨，含蓄力/炮火节点|
|惊魂号|1017 → 217 → build_pifu_haidaochuan|26|17.26385 秒|born → 多段 idle / stand → die；保留速度与重叠混合|

这里按指定 `_ui` / `_world` 根的 Transform 子树计数，每个场景合计 86 个 ParticleSystem；不是包内总数，不表示 86 个效果同时出现。整个 bundle 还含其他 Prefab，包级聚合数已在 JSON 单独保存，不能代替单款统计。八根的根 pathId、全部子树 GO / Transform ID、粒子挂点、局部姿态、层和绑定均保留，可机械复核；没有外部子节点遗漏。

四款 `_ui` 和 `_world` 根都是 position 0、identity rotation、scale 1；内部骨架有 Y=135°及模型本身的局部旋转，必须连同层级一起保留。Animator 的 controller / avatar 空引用不自动等于缺件：这些根由 PlayableDirector 的 Animation Track / sceneBindings 驱动。不能给它们随便补通用 Controller。

## UI 与世界的摆放不同

真实界面加载链为 `MapSkinInfo.model → ModelConfigLv1.assetPath → UI/UIModules/Appearance/eyu/CastleSkins_F/{asset}/{asset}_ui.prefab`，不是此前只取 `ModelConfigBase.cityModel` 的旧城内几何链。

`CastleSkinMainPanel` 的 `m_model` 挂点 localScale=700，rotation identity；它在 `model_root` 下，序列化父链里有 y=175 / y=155 等偏移。但 `UIAppearCommonCell.SetPosition/Update` 会把 `m_model`、`m_floor`、`m_node_fx` 的**世界位置**置为 defaultPos 或 Vector3.zero，所以不能把父链 Y 简单相加当最终位置。上层 UI Root 还可能按屏幕缩放；localScale 700 不能直接当最终世界缩放。

加载后原代码将完整根置于 `UIModelPreview`（层 25），令 Director `time=0 → Evaluate → Play`。要保留原控制轨的暴露引用、粒子随机 seed、激活与回放策略。UI 的“城内 / 世界背景”按钮只切 `m_floor_tex` 与 `m_floor_tex_world`，不等于旋转模型。独立 Aura 则由另一条配置挂到 `m_node_fx`，不能按相似题材随意拼到城装上。

世界路径使用 `*_world.prefab`；GPU 支路另读 `Action_TL.raw.bytes + Build_Skin_mesh.mesh + Build_Skin_Body.mat`，并同步 Timeline 与模型显隐。原二进制均已在主对话的 22 包依赖闭包中，不能只保留 baked Mesh。

## 相机有源证据，UI 专用镜头仍待核

- 世界场景 YAML：`WorldScene.unity / WorldMapCamera` 为透视、FOV=10、near=0.3 / far=3000，序列化姿态为 X=45°。
- 实际世界 Lua 固定 FOV=10，但按距离调整俯角：`angle=35+15*clamp((dist-50)/(130-50),0,1)`；默认 dist=100 得 **44.375°**。位置为 `(focusX, sin(angle)*dist, focusZ-cos(angle)*dist)`，并同步全局 `_worldCamAngle`。不要固定一个自选“好看角度”。
- 城内场景 `CitySceneM.unity` 是另一台正交相机，size=12.7、identity rotation、z=-100，不能冒认成 UI 外观预览相机。
- `lookAtFor3D=(1,-1,45)` 是配置中的物体 Euler 字段。已核 helper 函数含义，但新 GPU 分支是否调用它仍待运行验证，不直接强加给 `_world` 根。
- 三个场景共五个 Camera 中尚未核出专用 UIModelPreview25 层相机。完整 UI 预览还需实机或运行时补证；JSON 明示 `ui_preview_camera.verified=false`。

原始相机字段与父链在 `D:\gamelab_cache\la_display_chain_20261117\scene_camera_evidence.json`；对应 YAML 在同目录 `export/Assets/...` 下。无需启动 Editor 即可复查。

## 两类现成导出的限制

`unity_project_scenes_v1.0.108/ExportedProject` 的场景、灯光、相机导出可用于核参数；其 `Assets/resourcesdata` 没有 UI 目录，CityScene/prefabs 当前只有 Day_Light / Night_Light，WorldScene 只有场景及 LightingData，未在原路径找到这四款完整动态 Prefab。不能把“已导出场景”理解为所有动态城装均有 YAML。

另找到四款 3D 成品自带 `Unity/Prefab/*.prefab`，但逐份 `unity_source.json` 明示 `staticDisplay=true / rigEvaluatedToStatic=true / animationVerified=false`；源 Shader 只有编译归档，展示材质采用基础颜色 / alpha adapter。四个这类 YAML 均为 **0 ParticleSystem / 0 PlayableDirector**。虽然保留了许多烟雾、骨骼节点名，空节点不等于特效已还原。这些导出只可作静态诊断备用，不作为用户要求的正式展示。

## 版本与验收边界

场景导出 README 自称基于 1.0.108（引擎 2022.3.62f1），来源是安装包加热更缓存。主对话真机组发现项目根 base.apk 其实是 1.0.104，随后已装正确 split，实机 App Version 为 1.0.108.108、资源 Version 为 1.0.789。**场景 / 22 包混合导出与该热更版本尚未逐件同版绑定**，不能只凭目录名说两边同版。

静态核验六项通过：4 款、8 根、子树引用闭合、Timeline 图解析成功、每个展示场景 86 粒子组件、strict JSON 可重读。未运行 Editor、未占设备、未改主仓；没有 GIF / 完整材质 / 运行时视觉通过声明。

## 下一步与复用

主对话先用完整 `_ui` 原根验证 Timeline 与粒子是否按原轨播放，再用已核世界镜头或实机取得 UI 专用镜头。每款保留完整周期，比较造型、落地位置、阴影、粒子出现时点和完整构图；不是只验“多帧 / 顶点有变化”。正式网页采用通过的组合效果，静态拆件另作资源下载参考。

复用骨架是 `la_display_hierarchy.py → la_display_timeline_graph.py → la_display_build_assembly.py`；换下一款时只替换 config ID、真实根引用与源资源，重新追依赖并核计数。全部脚本在知识库 `scripts/la_display_*`，不修改源文件。当前产物状态为候选 / 静态已核，未定稿 FINAL。
