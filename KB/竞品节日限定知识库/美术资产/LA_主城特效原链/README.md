# LA 六款主城特效：原链与当前缺口

## 当前展示结果（2026-11-19）

六款2004/05/06/07/08/09均已通过原LA108访客的正常特效页取得约20秒连续实拍，已接[公司登录图库](https://demo.tap4fun.com/gamelab-skin-library_c201/)，本地与线上--check-copy复验PASS。原默认教堂宿主、地形与UI均在画面内；[10款实拍入口及六特效凭据](../LA_真机展示/原客户端续取证/原客户端实拍_方法与结果_20261119.md)。

这解决“看原客户端实际表现”的目标；独立播放器下方所列Wwise、SubEmitter、Spine4.2 runtime缺口仍未解决。旧不完整GIF原件不删、网页不再用它冒充完整效果，记录存prior_resource_preview。两台设备曾在首批实拍后归还，OnePlus后续重新登记扩展；实时设备状态以[原客户端handoff](../LA_真机展示/原客户端续取证/handoff.md)为准。

## 原链研究与独立播放器缺口（保留原证）


**结论：原特效没有因旧导出 Playable null 而“消失”。** 2004/2005 有真正标准 Timeline；2007 是纯粒子；2006/2008/2009 有原 Spine Timeline 和 **4.2.43** 骨骼数据。现成本机 Spine 4.1 系列不能顶替匹配的4.2实现。本轮只做原证，**没有启动 Editor/设备、没有新渲染、没有补 GIF**；原客户端及四城市主线优先。

| ID / 名称 | 原 world 子树 | 原真实轨道 | 当前可复用方向 / 确切缺口 |
|---|---|---|---|
| 2004 奇思妙想 | 29节点、18PS、1Director | Unity.Timeline：ControlTrack / ControlPlayableAsset；TimelineAsset `timelienTimeline` | 真正 Timeline + 原 PS / 原 Android Shader 模板；尚未渲染 |
| 2005 天降美食 | 34节点、27PS、1Director | Unity.Timeline：3条 ControlTrack、原 ControlPlayableAsset；TimelineAsset `shijie_tianjiangmeishi` | 同上；尚未渲染 |
| 2006 扬帆起航 | 27节点、19PS、1Director；2个SkeletonAnimation | 标准 Control / Activation / Animation / Marker 轨 + `Spine.Unity.Playables.SpineAnimationStateTrack/Clip`（程序集 `spine-timeline`） | 原 `EF_haidaokulutou.skel` 4.2.43；缺匹配的完整 Spine4.2 C#、Unity、Timeline runtime；尚未渲染 |
| 2007 烈焰之息 | 19节点、17PS；无Director/Mono | 无 Timeline / Spine | 可走纯原 PS / 原 Android Shader 模板；旧无图不等于缺源，尚未渲染 |
| 2008 月映霜华 | 23节点、18PS、1Director；SkeletonAnimation、BoneFollower | 标准 Control / Marker + 原 SpineAnimationStateTrack/Clip | `EF_zhongqiudeng.skel` 4.2.43；缺匹配runtime；原 NGUI Spine Shader已定位，粉色不能直接推断源材质不存在；尚未渲染 |
| 2009 鬼影重重 | 21节点、17PS、1Director；SkeletonAnimation | 标准 Activation / Control + 原 SpineAnimationStateTrack/Clip | `tx.skel` 4.2.43；缺匹配runtime，尚未渲染 |

上述节点/PS计数均从**各自原 GameObject 根的完整本地子树**得出，六款均无未解析的外部 transform 子节点、无原组件 typetree 解析错误，不能拿整 bundle 计数替代。源：[六款原根_原生组件与引用.json](六款原根_原生组件与引用.json) 的 `selected_nodes/selected_component_counts`。

## 为什么现图库不完整

1. 5份已观察导出 manifest 的 `recovery.scripts` 均明确声明 AssetRipper/Cpp2IL DLL **只有类型和序列化字段，方法体为空**；旧 `PlayableAsset returned a null Playable` 与这条导出限制相符，不能据此说原 Timeline 为空。`recovery.shader` 也声明是原 GLES程序转写 HLSL，非原源码。出处：`D:\gamelab_cache\la_aura_20261118\*_files_manifest.json`；旧预览记录 `D:\gamelab_cache\skin_catalog_8games_20261117\effects_resolved.json` 与 `last_asylum/vfx/*_files.json`。
2. 海盗/中秋/万圣原本需要 Spine 行为，不是补一个同名 SkeletonAnimation 空类能显示。三份原 skel 的二进制4.0+格式版本字符串均为 **4.2.43**（原头hex及字节SHA已记录）。本机现成 `spine-csharp` package=4.1.2，`spine-unity` package=4.1.40；在已检查的 X3 Assets/PackageCache 未找到 SpineAnimationStateTrack/Clip 源。需要独立匹配runtime及其原序列化契约，不能修改共享X3或用4.1顶上。出处：[Timeline_Spine_Shader依赖核查.json](Timeline_Spine_Shader依赖核查.json) 的 `spine_binary_data/local_spine_packages/local_spine_timeline_source_matches`；版本读取方法对照本地 `SkeletonBinary.cs:1221`（8字节hash后读版本string），不是从文件名猜测。
3. 旧导出统一录6秒；源各轨 clip 的静态最大结束分别为2004=5秒、2005=7.033333333333333秒、2006=7秒、2008≈7.000000477秒、2009=7秒。**这是静态clip末端，不是已实测的 Director.duration**；6秒只构成另外一个可能截短因素，不能代替真实播放验证。出处同上 `root_summaries[].tracks/computed_max_clip_end_seconds`。

## 精确根、Shader与依赖入口

- [六款原根_原生组件与引用.json](六款原根_原生组件与引用.json)：每款完整原 AssetPath、native root PathID（字符串）、CAB、原bundle/已观察URL/字节/SHA、每个原轨道类型/程序集与数据、Director绑定、Spine源PPtr、材质Shader PPtr、原立即依赖列表。
- [Timeline_Spine_Shader依赖核查.json](Timeline_Spine_Shader依赖核查.json)：三份骨骼二进制版本/头/SHA；逐款原Material→Shader映射；10种实际Shader与原平台；实际已持有文件位置/SHA；静态轨道末端。
- 10种实际Shader都含原平台 `[9,18]`（GLES3Plus/Vulkan），包括 `IH/IH_trail`、IH dissolve系列、WeaponFX系列、`Custom/Particles/AlphaBlended_uvflow`、`NGUI/Spine/Skeleton`。所有本轮原根Material的Shader PPtr均在已选原件中解析，`unresolved_shader_references=[]`；**这不是运行时 Shader.isSupported / 材质表现通过的声明**。13MB `shader_a.assetbundles` 复用旧缓存；NGUI原Shader为已观察23,022字节的小包，不新造Shader。
- 海盗Spine原额外包 `ABAsset/spines_ui_f_ef_haidaokulutou.assetbundles` 含原 Data/Atlas/AnimationReference、skel/atlas与贴图。两处原SkeletonAnimation中，一处有该数据引用、另一处源引用本来为null；不能为了“补齐”任意填另一处。原Timeline绑定指向有数据的那个组件，见2006原Director `m_SceneBindings`。

**根必须按原 `AssetBundle.m_Container` 列表 + GameObject type 唯一选择。** 原容器同一路径含多个类型子资产，缓存 `containers.json` 只留最后一项：2006/2008/2009恰好指到Mesh。报告保留 `index_path_id/index_target_type` 与真正GameObject `path_id`，不能把索引Mesh当根加载。

## UI / 游戏展示边界

本轮证明的是 mapskininfo 所配置的六个 **world** FX根；在已缓存原 containers 中未找到这些名称的独立 `/ui/` prefab。没有因此断言游戏UI不复用该world根；UI挂载、缩放/角度、播放入口仍未核。完整游戏组合还需原城市宿主、原镜头和对应入口证据，不能把这份源链直接当成UI效果图。

原件引擎为 `SerializedFile.unity_version=2022.3.62f1`；bundle format version另记，不能把format数字8当Unity版本。导出manifest同时注明原资源快照混有1.0.104/1.0.108/CDN来源，本轮未证明与设备当前热更版本逐包同版。

## 后续最短模板

先复用真正 Timeline / PS 路线处理标准2004/2005及纯PS2007，再在独立环境补匹配4.2的Spine三件套与原程序集/字段契约后处理2006/08/09；保留原AnimationReference、轨道混合、loop、timeScale、原材质/Shader，不用假空类或伪造动效。实际运行先probe原Shader/绑定/粒子，再取原周期，不把静态末端当最终周期。**当前不新排Editor任务或大下载，不抢原客户端主线。**

本轮新增只在D盘，合计 **7,127,970字节**（含小JSON/回执）；无unitypackage/大包/新媒体下载。复跑 `scripts/la_aura_probe.py` → `la_aura_native_probe.py` → `la_aura_dependencies.py`；全部只读源并写本独占目录/D缓存，已落盘小文件复用。原数值Infinity转明确字符串、二进制头不可编码字节作转义，保留原件SHA，不改变原资源语义。
