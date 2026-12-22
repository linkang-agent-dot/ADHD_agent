# Android 原资源播放器：最小源码候选

用途：在 Android OpenGLES3 上验证 LA 黑鸦堡垒的原 `_world` 根、材质、CPU 蒙皮、Timeline 和粒子，避开原 Android Shader 不支持 Windows DX11 的限制。当前交源码供主对话审阅，**尚未编译、安装或运行；没有 APK 成功声明，也没有游戏展示验收通过声明。**

## 第一轮范围

- 读取已核 22 个原包，逐个 SHA256 核对后缓存到本 Viewer 私有目录，再 `AssetBundle.LoadFromFile`。
- 只选择 `build_pifu_shuishanghuati_world.prefab` 普通根；不是 `_world_gpu`，不补自造 GPU 驱动、不用静态导出。
- 先写 `probe.json`：真机 GraphicsDeviceType/GPU/Gamma、Shader 支持、TimelineAsset/动画绑定/控制引用、5个原粒子、Animator、原生 Renderer world bounds 与相机 viewport bounds、maxTextureSize。
- 缺原包、材质/Shader 不支持、Timeline/绑定/控制引用不全、组件数量不符时明确失败，不硬渲。
- 第一闭环只在主对话审过完整配置并令 `captureRequested=true` 后取 **t=0一张2048原镜头帧**。完整10.6667秒序列是下一步，当前没有伪称已实现完整周期。

源码：[AndroidOriginalBuild.cs](../../scripts/android_original_preview/AndroidOriginalBuild.cs)、[OriginalBundlePlayer.cs](../../scripts/android_original_preview/OriginalBundlePlayer.cs)。

## 由主对话复制到隔离 D 盘工程

1. 把 `OriginalBundlePlayer.cs` 放到 `Assets/` 普通目录；`AndroidOriginalBuild.cs` 放到 `Assets/Editor/`。
2. 把 `C:\x3-project\client\Library\PackageCache\com.unity.timeline@1.7.7\Runtime` **只读复制**到新工程 `Assets/SourceTimelineRuntime`，保留目录、`.cs/.meta/asmdef`。不能把 Editor 编译的 `Unity.Timeline.dll` 塞给 Android；构建入口发现该 DLL 会拒绝。
3. 主对话负责设置 D 盘 `TEMP/TMP/GRADLE_USER_HOME`、确认 free>=4GiB、只启动一个 batch。子任务没有启动任何 Unity。入口再次检查4GiB余量；不会安装/下载 NDK。
4. 执行参数包含 `-batchmode -quit -noUpm -buildTarget Android -executeMethod AndroidOriginalBuild.Build`，Unity 可执行文件使用主对话已核路径。

默认源清单：`D:\gamelab_cache\la_display_awm_20261117\manifest.json`。可用进程环境变量 `ORIGINAL_PREVIEW_SOURCE_MANIFEST` 指定同格式清单，`ORIGINAL_PREVIEW_APK` 指定 D 盘 APK 路径；默认在当前隔离工程 `Builds/CompetitorOriginalPreview.apk`，旁边输出 `.build.json`。

构建设置为包名 `com.tap4fun.competitorpreview`、Mono2x、ARMv7、Development/debuggable、仅 OpenGLES3、Gamma、禁 managed stripping/engine stripping；`link.xml` 保留 Timeline 与相关引擎模块。已有 SDK35 和 Mono库不等于本次免 NDK 构建已成功，必须以实际 BuildReport 判断，失败原文保留。

**Editor 端不检查 Android-only Shader 的 `isSupported` 来拦出包。该检查只在 Android Runtime 做。**

## 原参数与粒子所有权

使用 WorldScene 已核参数：FOV10、near0.3/far3000；default dist100时俯角44.375°；距离可改成源允许的50得到35°，保留 `35+15*clamp((dist-50)/80,0,1)` 公式。代码不按 bounds 自选角度，不给根额外加 `(1,-1,45)`。根和所有子节点原TRS、层、材质、粒子顶点流保留。

原 globals：`_GVolumeStrengthOffset=1`；`_GpuShadowColor=RGBA(0,0,0,90/255)`；`_GpuLightColor=白`；`_GpuShadowLightDir=normalize(1.3,2,-0.5)`；`_GpuShadowPlaneNormal≈(0,1,0,0)`；`_worldCamAngle` 为**度**，`_worldCamDist` 为实际配置距离。环境是原 WorldScene 的 Flat 白 ambient、强度1、fog关闭、无skybox/无新DirectionalLight。

原108 APK `globalgamemanagers` 已核 Gamma；证据在 `D:\gamelab_cache\la_display_chain_20261117\apk108_colorspace_evidence.json`。世界参数源文件与版本边界见[LA游戏展示资源链](../LA_游戏展示资源链/README.md)；不把混合导出资源与真机资源789视作已逐件同版。

原 ControlPlayableAsset 管理的4个烟雾子系统只由原 Timeline 驱动；Viewer不再次 Simulate。剩余环境粒子用 `withChildren=false` 单独处理；如果它出现未核的 sub-emitter 关系则明确失败。Animator 的 controller/avatar 为空并不自动当缺件，因为原 Animation Track 才是驱动者。Unity 原生 `_Time` 保留，不造 IH dissolve/trail 参数、不冻结 timeScale。

## 真机组回收协议

均在 **`Application.persistentDataPath` 根**，没有额外前缀目录：

- `probe.json`：启动立即更新，含 `run_id/phase/persistent_data_path/capture_requested/errors` 及原资源诊断。
- `completion.json`：仅最终原子写入，含布尔 `done/ok/capture_requested/capture_complete/game_presentation_accepted` 和 `run_id/run_dir/frames_relative_dir/frames_written/mode/reason`。
- 每次新 `runs/<run_id>/`：原包缓存、`frame_metadata.json`、`frames/black_crow_world_default/frame_000000.png`。原状态文件更新，旧 run 目录不清理。
- `request.json`：可选**完整配置**，从 APK `assets/original-preview/config.json` 提取后改 `captureRequested`；不能仅推一个 partial 字段。

只接受本次新 probe.run_id 对应的 completion，不能把旧 completion 当本次结束。probe-only 的 `ok=true` 是资源预检通过、0帧；不是动态展示通过。单帧 capture 的 `capture_complete=true` 只指本次请求的一帧完成，`mode=single_original_camera_frame`，`game_presentation_accepted` 永远为 false。

PNG 输出RGB，保留实际原镜头成像RGB，不新增材质/灯光来美化。2048 viewport 是方形诊断输出，`frame_metadata.json` 记录方形相机 projected bounds；probe中的 viewport bounds 是手机当前屏幕 aspect，两者不可混算。原地形、完整世界UI和相机后处理未加载，不把诊断当游戏实机最终展示。

## 待主对话完成

审源码 → 单batch构建 → 看真实 BuildReport → 真机组独占设备跑probe → 检查真实GLES3/原Shader/Timeline/粒子/bounds → 单帧看图 → 再在此基础上补完整周期及全周期裁框。当前阶段不由本子任务启动 Editor 或占手机。
