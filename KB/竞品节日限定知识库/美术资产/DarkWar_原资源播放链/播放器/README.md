# DW 原模型、walk 与随行粒子播放器源码

**目标**：在 Android 原 GLES3 / Linear 条件下，播放战鹰、警车各自原 world 根、原 run 绑定 walk、原粒子和原 legacy 警灯。当前已交独立源码与完整请求，**尚未 Unity 编译、尚未安装或真机验证**。不得把本目录解释为完整原客户端还原。

## 主对话最短接管

复制 `scripts/dw_android_original_preview/` 到主对话控制的独立 D 盘 Unity 工程 Assets 下，保留 `Editor/` 层级。Runtime 只用原生 Unity Animation / Playables / PS，无 Timeline 包依赖。不要把本目录 Builder 复制覆盖 LA Builder；本次不修改任何共享工程或现有脚本。

入口 `DwAndroidOriginalBuild.Build`，环境变量：

| 变量 | 用途 |
|---|---|
| `DW_PREVIEW_CONFIG` | 完整构建配置；默认本目录 `default_probe.json` |
| `DW_PREVIEW_APK` | APK 的 D 盘输出路径，默认工程 `Builds/DwOriginalPreview.apk` |
| `ORIGINAL_PREVIEW_NDK` | 已验证 portable NDK 的 D 盘路径；沿用现有 NDK 临时覆盖与 finally 恢复偏好逻辑 |

Builder 限定工程和 APK 不落 C，空闲 >=4GiB；要求已是 Android build target。包名 `com.tap4fun.competitorpreview`、0.6.0/code6、Development、Mono ARMv7、OpenGLES3、**Linear**、禁 stripping；build JSON 写在 `<apk>.build.json`。Linear 来自正确 1.250.670 APK 的原 `globalgamemanagers`，不是沿用 LA。具体原证据在上级 `原Player色彩空间与精确加载契约.json/md`。

主对话负责审源、单 batch 构建及真实 BuildReport；设备组独占安装/回收。本子任务没有启动 Unity、没有安装设备，也没有写 D 工程。

## 两个精确入口

| 外观 | world 根 | 原 walk 容器中的精确 AnimationClip | 原周期 | 原 PS / 已知原自定义缺失 |
|---|---|---|---:|---:|
| 战鹰40001 | WorldTroopSkin_Dva02，PathID `2813151279503323017` | `Assets/_Art/Models/Vehicle/A_vehicle_Dve_02/animation/A_vehicle@Dva02_walk.fbx` → Dva02_walk，PathID `-7962572130319407108` | 原0.6000000238418579s | 14 / 7 |
| 警车40002 | WorldTroopSkin_Jingche，PathID `2539691841510850880` | `Assets/_Art/Models/Vehicle/A_vehicle_JingChe_02/animation/A_vehicle@jingche02_walk.fbx` → jingche02_walk，PathID `-8258636591781645625` | 原0.40000003576278687s | 5 / 7 |

根路径、各自 clip bundle、完整原层级计数、源自定义脚本节点/组件 slot、legacy 默认 clip 清单见 [精确两根与已知缺失.json](精确两根与已知缺失.json)。这些从上级原清单和 D 原组件缓存生成；所有大 PathID 保持字符串。

`LoadAssetWithSubAssets<AnimationClip>(原FBX容器路径)` 后必须唯一命中已核原 PPtr 对应的精确名称，核原时长和 loop 标志，再用 `AnimationClipPlayable` 输出到原 Animator。保留原 Avatar / Animator 属性和原骨骼；不使用泛用演员、GLB 替身或自造动作。动画 source PPtr 的数值无法由普通运行时 API 再读取，因此源 PPtr→容器/type/名称的映射来自独立原包核查，运行时核 bundle、容器、唯一名称和周期，不冒称运行时重新读取了 int64 PPtr。

## 完整 request 协议

- [default_probe.json](default_probe.json)：战鹰、完整18包、`captureRequested=false`。
- [40001_原walk与特效.json](40001_原walk与特效.json) / [40002_原walk与特效.json](40002_原walk与特效.json)：完整18包、请求采帧。

JSON 必须完整复制到新 viewer 的 `Application.persistentDataPath/request.json`，不是部分字段补丁。以 `rootKey + prefabPath + 字符串rootPathId` 精确选择两款之一，不能加载任意原根。包表每项有 `bundle/relativePath/sha256/sourcePath`；sourcePath 只供本机 Builder 读取，Android 不使用本机路径。

`captureMode=single` 取一帧；`cycle` 在 `captureSeconds` 指定的观察区间重复播放**原本已 loop 的 walk**，随行 PS 和 legacy 按连续原时间推进。默认 2.4 秒 /30fps/2048 为72帧。这是原 walk + FX 的观察区间，**不是原客户端完整周期或已保证无缝循环**。每帧写真实时刻与末帧 hold，不能把轻微原 clip 浮点周期差异伪装成完美闭环。

## 原播放与当前用槽

18包复制原字节，Builder/Runtime 都核 SHA。仅原头确为 `UnityRawUnityFS` 时，Runtime 在独立设备缓存内去前8字节，再交 Unity 加载；正常 UnityFS 不处理，原源文件不改。18包都加载后才取根。Unity 若拒绝 bundle 或出现依赖缺口，报真实结果；267包保守闭包仅有上级计划，不宣称已加载，不猜补件。

原 legacy `Animation` 核节点、enabled、默认 clip、autoplay；仅原 autoplay 开启者播放自身默认 clip，并按当前原时间 Sample。警车 Deng 的原 `Eff_JingChe_Deng` 及 CarImg 均保留，不用 walk 代替警灯。

原 PS 保留 active、Renderer 开关、Emission、材质、顶点流和所有原参数；随机 seed 在本观察段固定一次，逐帧只增量 Simulate 自己，不递归重复推进子层级。源两根没有 enabled sub-emitter，实际若不同会明确 fail，等待核 ownership；不猜着重复模拟。不为了“更多烟”强开 inactive 子节点。原 playOnAwake 关闭者不强制 Emit。

材质门禁沿用 LA v5：粒子当前 active&&Renderer enabled；主槽在非None且Emission开启或粒子数>0时需有效原材质，Trail启用时需原Trail材质；非粒子仍严格检查全部原槽。每帧原推进后、Render/PNG之前复查，缺件立即终止并不报完整成功，不填替换材质。

## 输出与验收边界

输出根仍是 viewer 的 persistentDataPath：`probe.json`、最终原子 `completion.json`；逐run保留 `runs/<run_id>/frames/<原world根名>/frame_*.png`、`runs/<run_id>/frames.jsonl`。以 completion 的 `frames_relative_dir` 回收，不硬编码 LA 路径。

completion 保留布尔 `done/ok/capture_requested/capture_complete/game_presentation_accepted=false`。模式为 `probe_only`、`single_original_walk_fx_frame`、`original_walk_fx_interval`；零帧 capture 不成功。记录实际帧数、期望帧数、fps、原walk长度、观察区间时长及末帧时刻/hold。

probe 记录 GLES设备/Linear/maxTextureSize、原根TRS、clip、Avatar/controller/culling、实际14/5PS、原legacy状态、源7个已知缺失、各 Renderer Shader/有效槽/世界及投影bounds、原PS当前粒子数/固定seed。JSONL 每帧额外记录实际骨骼位置/旋转，供核真实原动作及部件枢轴，不把简单位置平移当作行走。

原类 `SimpleAnimation/TouchObjectEventTrigger/AutoAdjustLod/AutoAdjustScale` 没有实现。只允许源精确节点+组件 slot 的7个已知 null，并逐条报告源类与 PathID；未知额外 missing、意外附加自定义 Mono 或被未知实现占用的原槽均失败。没有创建同名假脚本。

固定相机按原 body bounds 的观察角构建，保留源根 x=3.49 等 TRS；不是游戏世界镜头。诊断白环境光和方向光明确不称原游戏设置，原 shader globals 仍未核。当前 LOD、Model2D/3D/Trail 运行时切换、scale逻辑未还原，原可见状态保持。原资源 Unity2021.3.58f1 在本地 player 的兼容性必须由实际 Android probe 和帧判断。即使 probe ok，仍不能称完整客户端展示验收。

## 产物与换皮接管

- Runtime/精确表/独立 Builder：`scripts/dw_android_original_preview/`。
- [静态核验.json](静态核验.json)：本轮最小静态检查，不等于编译/实机。
- `prepare_sources.py` 重建源精确表与完整请求，`prepare_builder.py` 从已核 NDK finally 结构派生独立 Builder，`verify_sources.py` 只读核查后写本目录报告。
- [handoff.md](handoff.md)：父任务接管。

保留原播放骨架，只通过两份完整 request 选择外观。新增款式必须先核精确根、原run PPtr/容器、依赖和已知脚本边界，不能仅放宽路径或把其他动作套入。
