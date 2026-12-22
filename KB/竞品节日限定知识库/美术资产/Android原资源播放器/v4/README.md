# v4：按原粒子实际绘制槽校验

**用途**：修正 v3 将未绘制的空主槽误判缺件。v4 源已交主对话复制编译；本轮未编译、未运行设备。唯一 Runtime 源：`scripts/android_original_preview/v4/OriginalBundlePlayer.cs`，替代旧同名类，不能同时编译。

原包组已确认诡奇小屋 7 幽灵：原 ParticleSystemRenderer `renderMode=None`、关联 ParticleSystem `trails.enabled=true/ratio=1`，原 slot0 空、slot1 为 `16_linhun_01` / `IH/IH_trail` 且依赖在 22 包内。原 Renderer/粒子均启用。证据：`美术资产/LA_游戏展示资源链/1005_幽灵空材质槽核查.json`。因此空主槽是原表现设计，不能填替换材质或禁用整粒子。

最小通用修正：

- ParticleSystemRenderer 的 `renderMode != ParticleSystemRenderMode.None` 时校验主 `sharedMaterial`。
- 关联 ParticleSystem 的 Trails 启用时校验原 `trailMaterial`。
- 实际使用材质仍严格要求非空、Shader 非空且运行时支持、非错误 Shader。非 Particle Renderer 继续严格校验全部原槽。
- 不按皮肤 ID 特判。Probe 和每帧 Renderer 信息增加模式、Trails 状态、主/Trail 材质名、两槽是否必需和 `unrendered_material_slots`。原 `shaders` / `shader_supported` 数组保留全部原序列槽信息，未绘制槽中的 false 不等于当前 probe 错误。

未改变四 root 白名单、配置协议、Timeline/粒子推进、Shader/材质、原 TRS、镜头或完整周期。继续使用 [v3 配置](../v3/README.md)。

交接：先由主对话编译，重新跑诡奇和幻想 probe；以实际 Renderer 模式和 Trails 信息核空槽是否不参与绘制，再取全周期。不预先宣称幻想同根因已通过。`game_presentation_accepted` 仍 false，动态需目视验收。

文件：[源码差异](OriginalBundlePlayer.patch)、[静态核验](静态核验.json)、[handoff](handoff.md)。
