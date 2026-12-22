# v5：逐帧按原粒子当前绘制状态校验

**交付目标**：允许不绘制的原粒子容器保留空材质；期间一旦实际需要该材质必须严格通过，避免初始状态成为整周期豁免。v5 源已交主对话复制编译，本子任务未启动 Unity 或设备。

唯一 Runtime 源：`scripts/android_original_preview/v5/OriginalBundlePlayer.cs`，替换旧同名类，不和旧版同时编译。v4 冻结未改。继续复用 [v3 四份完整22包 override](../v3/README.md)，Builder、原包和对象不变。

## 根因与原证据

1005 七幽灵为原 None 主体 + Trail 绘制（见 v4）；1013 则有四个原空主槽：三个 Renderer 原 disabled；xulipao Renderer 启用但 Emission 和 Trails 原禁用，仅作为子特效容器。后者运行时是否动态 Emit/启用不能只从 prefab 推断，所以每帧须复查当前值。证据：`美术资产/LA_游戏展示资源链/1013_原生空材质容器核查.md/json`。

## 通用用槽规则

- 粒子 Renderer 当前绘制开关：`activeInHierarchy && enabled`。
- 主槽必需：绘制开关开启、renderMode 非 `None`，且 `emission.enabled || particleCount>0`。
- Trail 槽必需：绘制开关开启且 `trails.enabled`。
- 所用原材质仍严格非空、Shader 存在且运行时支持、非错误 Shader。非 Particle Renderer 仍严格检查所有原槽。

Probe/每帧 Renderer 增加 `current_enabled`、`emission_enabled`、`particle_count`；保留 v4 的模式、Trails、主/Trail 材质名、required 状态和未绘制槽。`shaders`/`shader_supported` 仍显示原序列槽，未使用空槽 false 本身不是当前错误。

## 每帧失败行为

调用方先推进原 Director/环境粒子；`CaptureFrame` 入口再执行同一材质检查，发生于 `view.Render` 和保存 PNG 之前。如果此帧出现 Renderer/Emission 开启、存活粒子或 Trail 开启却缺少所需材质，会把当前 Renderer 诊断写入 probe，返回失败并停止循环；保留先前已成功帧，completion 的 `ok/capture_complete` 不会报成功。不堆重复警告，不填替换材质，不禁原对象/PS，不改采样或相机。

## 验证和接管

静态核验通过：当前使用条件、非粒子严格分支、逐帧检查先于 Render/PNG、四 root 和帧数函数保留。diff 见 [OriginalBundlePlayer.patch](OriginalBundlePlayer.patch)，报告见 [静态核验.json](静态核验.json)。v5 尚未编译/实机，不能声称 1005/1013 已完成。

下一步由主对话单 batch 编译 v5，设备组重跑 1005/1013 的 probe 和全周期；核对动态 required/粒子数及完成状态，再目视验图。`game_presentation_accepted` 继续 false。
