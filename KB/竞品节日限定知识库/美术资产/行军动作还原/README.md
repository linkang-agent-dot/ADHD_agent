# 行军原动作诊断样板

用途：核对行军外观的真实模型、骨骼和源动作是否能连起来，为游戏内完整展示还原提供输入。**当前只交动作诊断候选，未发布，也不计作完整游戏展示验收。**

## 当前可看产物

版本：Dark War `1.250.670 / datatable 1627 / lua 1758`。模型和片段均从本包精确引用追出，不用泛用演员或 AI 动画替代。

|外观|源模型 / 片段|GIF|当前边界|
|---|---|---|---|
|猎天战鹰，40001|WorldTroopSkin_Dva02 / Dva02_walk|[打开诊断 GIF](D:/gamelab_cache/skin_catalog_8games_20261117/dark_war_survival/march_motion/diagnostic_gifs/WorldTroopSkin_Dva02_原始walk_诊断.gif)，18帧 / 600ms|9骨；源旋翼首尾相位未闭合，保留原曲线，不宣称无缝|
|正义执行者，40002|WorldTroopSkin_Jingche / jingche02_walk|[打开诊断 GIF](D:/gamelab_cache/skin_catalog_8games_20261117/dark_war_survival/march_motion/diagnostic_gifs/WorldTroopSkin_Jingche_原始walk_诊断.gif)，12帧 / 400ms|10骨；轮子保持连接，源首尾最大顶点差约0.000798|

两份 GIF 都是 `512×512`。原始模型、带动作 GLB、PNG 序列、Blender 场景和验证 JSON 全在 D 盘；[动作资源与验证 JSON](动作资源与验证.json)列出完整路径、版本、配置主键、CAB / PathID 和 SHA256。

64位 clip / prefab root PathID 在规范出口中均为十进制字符串，避免网页 JavaScript 丢精度；32位绑定 CRC32 仍保留数值。[JSON精度与一致性校验](JSON精度与一致性校验.json)已严格重载8份规范输出，逐字对照源 Python int64，并复核原 prefab / clip bundle 与 GIF 的 SHA。原始 Unity 类型树取证快照可能含 `Infinity` 曲线切线，保持原件与 SHA；不得把这类原始快照直接送入浏览器 JSON 解析。

查看全部渲染帧：[战鹰接触表](D:/gamelab_cache/skin_catalog_8games_20261117/dark_war_survival/march_motion/diagnostic_gifs/WorldTroopSkin_Dva02_全帧检查.png)、[警车接触表](D:/gamelab_cache/skin_catalog_8games_20261117/dark_war_survival/march_motion/diagnostic_gifs/WorldTroopSkin_Jingche_全帧检查.png)。本轮逐格查看了18 / 12帧，未见部件脱离或主体裁切。

## 已验证与未验证

已验证：原 World Prefab 的配置身份；Avatar 对应源包与骨路径；原贴图已加载；模型顶点随原片段变化；30fps源时序；完整画幅；GIF 每10ms解码时间轴与源量化帧完全一致；循环总时长与源相符。

未验证：游戏实际选用该 walk 片段的运行时链路、游戏内镜头/摆放、原专用 Shader、附带粒子、车辙、烟雾和灯光。因此不得把这些诊断 GIF 当成“游戏内就是这样展示”的已完成成果，也不得以当前模型图代替整套效果。

战鹰的源 `m_LoopTime=true`，但 `joint7_R / joint3_R / joint3_L` 首尾姿态存在约85° / 166° / 166°差异。没有自行加过渡、倒放或修改旋翼曲线；须结合游戏实际播放状态核对。警车首尾轻微位置差也保留源值。

## 决策与被否决做法

|问题|采用|原因 / 否决|
|---|---|---|
|骨骼枢轴|保留导出骨骼局部基准，应用原局部姿态增量|逐骨平移校正向下传播会让车轮绕错误枢轴飞出；不靠手工逐帧修部件遮盖|
|镜头范围|按真实蒙皮网格的全部帧几何范围固定取景|glTF 导入器新增的 Icosphere 骨骼显示网格位于原点，真模型位于 x=3.49；把辅助球算进去会拉大画幅。辅助网格不属于原 GLB，已排除渲染和估框|
|画幅复跑|像素包围框只用于验收|不将已取景过的图再次套入缩放，防止每次重跑越缩越偏|
|动作时间|导入 GLB 前设30fps，从 frame0 渲到 N-1|导入后才改帧率会把0.6s / 0.4s映成14.4 / 9.6帧；从 frame1 起渲会错过源0秒|
|GIF 编码|统一调色板、30/40/30ms近似30fps并保留总时长|连续相同保持帧可能被编码器合并；按解码后的完整时间轴验真，不用“帧数必须相等”误判|
|原游戏表现|保持“诊断候选”标签|中性灯光、固定轴与诊断镜头不能冒充原游戏 Shader / 粒子 / 镜头|

## 骨与皮 / 复用

骨：`sample_original_march_clips.py` 解 Unity generic Transform 的 streamed / dense / constant 曲线；`render_original_march_walk.py` 绑原骨路径并保持枢轴、全帧取景；`measure_march_visible_bounds.py` 验构图；`march_motion_build_gifs.py` 编码与核时间轴。

皮：换成另一个已明确绑定的 World Prefab、Avatar、源 AnimationClip、原贴图和配置主键。不能只按名字相似换演员；不能拿宠物 walk 或旋转静态模型冒充行军动作。新的类型/曲线编码或同名骨路径歧义须重新核实，不能默认为本配方兼容。

依次执行源采样、Blender headless 渲染、画幅检查、GIF 编码。Blender 路径为 `D:\tools\Blender\blender.exe`；不启动任何 Unity Editor，不占用真机。产出日志是 `D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\blender\motion_worker_render.log`。

## 产物状态

- `动作资源与验证.json`、D盘两份诊断 GIF / 原动作 GLB / 全帧接触表：当前候选。
- 旧的取景 JSON 和 `.blend1`：保留过程材料，不作最新交付；`frames/` 已按当前脚本重渲覆盖，旧日志不能证明当前结果。未执行文件删除。
- 主图库、主索引、`skin_images_resolved.json` 和发布地址：本子任务未修改。
- 下一步：以原游戏/真机画面核动作路由与摆放镜头，再补原 Shader 与配套特效，整套一致后由主对话整合网页。
