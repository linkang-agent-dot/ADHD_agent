# LA 2004 / 2005 / 2007 标准原FX备用模板

**仅源码准备，未编译、未运行、未渲染。当前不安排运行。** 入口为 `scripts/android_original_preview/aura_standard_v1/` 的独立 Runtime、精确源表及 `Editor/AuraStandardBuild.cs`。没有修改冻结 LA/DW 播放器、D工程、图库、共享X3或设备，没有新下载。原客户端与四城市优先。

| 原FX | 源子树：节点 / PS / PSRenderer / Animator / Director | 原Mono情况 | sourceReady | packageReady |
|---|---|---|---|---|
| 2004 奇思妙想 | 29 / 18 / 18 / 1 / 1 | 附着0；标准Timeline资产5（2轨+2clip+Timeline） | **false：4个原enabled SubEmitter ownership未核** | false |
| 2005 天降美食 | 34 / 27 / 27 / 0 / 1 | 附着0；标准Timeline资产7（3轨+3clip+Timeline） | true | false |
| 2007 烈焰之息 | 19 / 17 / 17 / 0 / 0 | 附着0；无Timeline资产 | true | false |

三根 MeshRenderer/SkinnedMeshRenderer 均0；2004原Animator controller/avatar都为空，保持原状。sourceReady只表示本轮已核结构契约，不代表编译/运行通过。完整原包索引递归闭包合并 **9包，7包已持有**；以下两原Wwise GameParameter文件仅观察到、未持有，因此三款 `packageReady=false`：

- `ABAsset/assets_wwise_scriptableobjects_gameparameter_71970553-b28f-4b0c-a487-f2a91255a91e_asset.assetbundles`
- `ABAsset/assets_wwise_scriptableobjects_gameparameter_a90bf242-00a5-4e3e-a2ef-df5315a16a29_asset.assetbundles`

它们是原完整bundle索引递归闭包的一部分；本轮未假定“目标渲染PPtr可能用不到”就可忽略，也未声称实际Unity一定需要它们。未持有项的SHA/本机路径明确为空、ready=false，不能编造。**未取得缺包证据及2004 SubEmitter ownership证据前，不安排运行。** 见 [原依赖ready状态.json](原依赖ready状态.json)。

## 源码行为

- 只允许原2004/2005/2007完整 AssetPath + 字符串 rootPathId，精确根/绑定/计数/标准轨道类检查；不接Spine三款、不加载任意城堡搭配。
- 2004/2005使用真正 `Unity.Timeline` 的 ControlTrack/ControlPlayableAsset；运行时周期直接读 `Director.duration`，不固定旧6秒或静态轨末端。Timeline管理的粒子不重复手工Simulate。
- 2007没有Director，`captureMode=cycle` 在这里表示 **8秒原PS观察区间**，completion模式是 `native_particle_observation_interval`，绝不称完整游戏周期。请求可改观察秒数，但不能提升验收范围。
- 原TRS、材质/Shader、粒子参数与可见状态不改。环境粒子固定当前段seed一次，增量推进；原playOnAwake关闭者不强制发射。原enabled SubEmitter未核则 fail / ready=false，不禁模块、不断引用。
- Gamma / 原WorldScene globals / WorldCamera公式逐字继承冻结v5。原FX独立挂载与游戏具体取景、城堡搭配仍未核；`complete_game_scope/game_camera_verified/game_pairing_verified/game_presentation_accepted=false`。
- 沿用v5实际用槽校验，并在每帧原推进后、Render/PNG前复查；使用中的缺材质/不支持原Shader、未知脚本/缺组件、未知外部Control目标及当前enabled SubEmitter均失败，不补假材质或停用组件凑过。

## 交付请求与协议

[default_probe.json](default_probe.json) 选结构已核的2005、capture关闭。完整请求：[2004](2004_完整原FX请求.json)、[2005](2005_完整原FX请求.json)、[2007](2007_完整原FX请求.json)，均带完整9包已知清单；它们当前明确未就绪，不是可立即运行包。

协议沿用现有 viewer：persistentDataPath 下 `request.json/probe.json/completion.json`；逐run `runs/<run_id>/frames/<id>_<原根名>/frame_*.png`、`frames.jsonl`、`frame_metadata.json`。完成JSON仍有done/ok/capture_requested/capture_complete，实际回收路径看 `frames_relative_dir`。部分失败不报完整完成。

## 未来构建入口（本轮不执行）

`AuraStandardBuild.Build`；只在隔离D工程，**最低3GiB磁盘检查保留**。真正Timeline1.7.7 Runtime源必须在Assets且只一份asmdef，不接受Editor导出的Timeline DLL；NDK临时偏好覆盖后在finally恢复。环境变量：`AURA_PREVIEW_CONFIG`、`AURA_PREVIEW_APK`、沿用 `ORIGINAL_PREVIEW_NDK`；可指定 `AURA_PREVIEW_APP_VERSION/CODE`，默认0.7.0/code7。包名仍 `com.tap4fun.competitorpreview`、Gamma/GLES3/MonoARMv7/Development。

Builder先检查源/包ready与现有文件、SHA；不会因这是备用源就删除磁盘或NDK门禁。未来取得缺件的新机器证据后，需重新生成精确表及完整请求；2004还需另版本明确接入已核的SubEmitter ownership，不能只把false手改true。

[最小静态核验.json](最小静态核验.json) 仅验证三根、9项JSON、当前ready分层、v5镜头/材质分支保留及门禁结构，不是C#/Unity编译证据。[v5源码差异](v5到独立特效模板.patch) 供主对话快速审。脚本prepare_sources/runtime/builder只在本独占源目录生成，未触运行资源。
