# Shader 与 Timeline 平台核查

目标：明确原 Android 资源能否在 GLES / Vulkan 路径恢复，以及是否另缺自定义运行脚本。结论支持先跑**普通 `_ui` / `_world` 根 + 真正 Timeline Runtime + Android 原 Shader**；这仍是可行性依据，不是完整效果已经验收。

机器证据：[Shader与Timeline平台核查.json](Shader与Timeline平台核查.json)。所有源文件 SHA256、精确路径、原脚本和材质参数在 JSON 中；原 GLES 编译文本在 `D:\gamelab_cache\la_display_chain_20261117\original_gles\`。

## Timeline 不是缺原资源

四款 Timeline 图使用的 MonoScript 只有以下标准类型，namespace 全为 `UnityEngine.Timeline`，assembly 全为 **`Unity.Timeline`**：

- TimelineAsset
- AnimationTrack / AnimationPlayableAsset
- ControlTrack / ControlPlayableAsset

不是 `Assembly-CSharp` 中的同名替身。父任务 DX11 探针虽已加载22包、8根，但其项目缺少真正编译出的 `Unity.Timeline.dll`，因此 Director.playableAsset 全为 null；不能把这解释成原包没有 Timeline。

所选8个普通根子树未引用 AOTMain 自定义 MonoBehaviour。原包另有 `GpuInstancingSyncBonePos`（assembly `AOTMain`），但四个实例均挂在**另一组 `_world_gpu` 根**，不在普通根内。Wwise / ExtendAssetMono 也不在本次选定子树 / Timeline 图中。首样板可先避开 GPU 优化支路，不必重写这些运行类。

## Shader 是原平台不匹配

读取22包中全部 **144个 Shader 对象**的真实序列化平台数组，全部仅有：

|平台 ID|原编译平台|GPU 程序证据|
|---|---|---|
|9|GLES3Plus|GLES3 / 部分 GLES31|
|18|Vulkan|SPIRV|

没有 D3D11(4)、Metal(14) 或 OpenGLCore(15) 编译码。Windows DX11 探针的 unsupported 结果与此一致；切成桌面 OpenGL Core 或 iOS Metal并不能直接使用这批编译码。Android GLES3 / Vulkan 有原平台代码，但还需实际播放器验证。53个目标材质引用已精确解析，未解析材质为0；不要通过新造 Shader 或替换颜色材质掩盖平台差异。

### 普通蒙皮与 GPU 优化材质要分开

`Unlit/Texture-Shadow-Outline-GPUInstancing` 是四款普通 SkinnedMesh 材质使用的原 Shader。直接从其 GLES 平台压缩段抽出的编译代码中，**没有 `_tex_ani` 采样**；不能仅因名字含 GPU 就认为必须先实现动画纹理驱动。普通根由原 SkinnedMeshRenderer / Timeline 提供顶点动画。

`Custom/Unlit-Shadow-Outline-GPUInstancing` 才实际读取 `_tex_ani`、`_tex_ani_side_length`、`in_BLENDINDICES0.x*4` 和实例化 SSBO `_ani_matrix_index`。其原材质存档中的 `_tex_ani` 为空，运行时要绑定纹理与帧索引。编译代码说明此处读取每个仿射矩阵的前三个 vec4；矩阵步长是四个像素。完整原始 GLSL 文本是编译输出证据，不是可直接导入 Unity 的新 ShaderLab。

四份 Action_TL.raw 以 little-endian half float 解出 metadata `(boneCount, frameCount, fps,0)`：63/800/60、51/640/60、20/600/60、46/518/30，骨骼数与 bone.txt 一致，周期与 Timeline 一致到采样取整精度。后续共118,868个声明矩阵的第4行均为 `(0,0,0,1)`，是 float16 4×4 仿射矩阵数据。纹理 header / 上传偏移 / 实例化帧索引的原运行合约仍未核完整；普通根样板不读它，暂不深挖或猜实现。

## 原世界场景参数

`worldscene.lua` 第11、23–27行及 ReEnter 43–47行明确设置：

```csharp
Shader.SetGlobalFloat("_GVolumeStrengthOffset", 1f);
Shader.SetGlobalColor("_GpuShadowColor", new Color(0, 0, 0, 90f / 255f)); // 0000005A
Shader.SetGlobalColor("_GpuLightColor", Color.white);
Vector3 lightDir = new Vector3(1.3f, 2f, -0.5f).normalized;
Shader.SetGlobalVector("_GpuShadowLightDir", new Vector4(lightDir.x, lightDir.y, lightDir.z, 0));
Shader.SetGlobalVector("_GpuShadowPlaneNormal", new Vector4(0, Mathf.Sin(90 * Mathf.Deg2Rad), Mathf.Cos(90 * Mathf.Deg2Rad), 0));
```

`Mathf.NormalizeVector4Dir` 的源实现是 xyz 归一化、w=0；`ColorUtil.HexStringToColor` 按 RGBA 每通道除255，无额外 gamma 转换。

`MapCameraController` 第1139行 `_worldCamAngle=angle` 使用的是**度**，同一数值直接赋给 Camera.eulerAngles.x；只有算位置的 sin/cos 时才另乘 Deg2Rad。第641 / 667行 `_worldCamDist=self.currCameraDist`。默认 dist100、angle44.375°。不要混用 CityScene 的另一套阴影色 `221B0F6E`、光向 `(-0.98,-0.96,1.48)` 与 -62° 平面。

原 `WorldScene.unity` RenderSettings：fog=false，AmbientMode原值3（Flat），AmbientSkyColor白、Intensity1，Skybox / Sun 均为空。不要让新工程默认灰蓝天空或额外方向灯改变表现。

## IH dissolve / trail 不添加猜测全局量

`IH/IH_dissolve_RGB` 与 `IH/IH_trail` 原 GLES 代码中，业务 uniform 均可对应原 Shader Properties 和材质：Tint、UV_speed、Strength、Dissolvew、Mask等。未发现额外游戏自定义 global；不在 Properties 中的自定义命名项只有 Unity 自动的 `_Time` 与纹理 `_ST`。保留原材质值、原 Particle 顶点流；Android 正常运行时由 Unity 更新时间，不新造 dissolve 参数。

## 原108包色彩空间已独立核实

正确文件是 `D:\gamelab_cache\la_device_presentation_20261117\apk108\base.apk`，不是项目根旧104包。直接读取其 `assets/bin/Data/globalgamemanagers`：PlayerSettings对象1，bundleVersion=`1.0.108`，`m_ActiveColorSpace=0`，即 **Gamma**；BuildSettings引擎 `2022.3.62f1`，graphics API原值 `[21,11]`。

成员 SHA256：`0c61ddf6b85133818b1e8c2c732c23cc13b35ab145693f099fa49172b641e769`。完整 APK 和源 Lua / GLSL 的 SHA见 JSON。当前实机热更资源1.0.789与这批导出资源仍未逐件绑定，边界保留。

下一步：由主对话 / Android播放器组编译真正 Timeline Runtime，在原平台加载普通根，使用上述原场景值和原材质播放完整周期。尚未核过的动态 MaterialPropertyBlock、Android Shader执行和最终画面继续如实列缺口。本子任务没有启动 Editor、占设备或改图库。
