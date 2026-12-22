# v4 交接

- **结论**：v3 误把原 None 粒子 Renderer 未绘制主槽当成缺件；已按实际主/Trail 使用方式修正并增加 probe 信息。
- **改动**：仅 `scripts/android_original_preview/v4/OriginalBundlePlayer.cs` 和本 v4 文档。非粒子仍严格全槽；所用主/Trail 槽仍严格检查 Shader，不改原材质/PS/启用状态，不按 ID 特判。
- **验证**：原包组七幽灵证据吻合；静态检查实际分支、非粒子原严格条件、四root与帧数方法保留，diff已生成。无 Unity 或设备操作。
- **未决**：v4 未编译/真机；幻想 Head/xulipao 的实际模式和 Trails 以新 probe 为准，不能直接宣称已解决；完整动态仍待图像验收。
- **下一步**：主对话复制唯一 Runtime 源编译；设备组先重跑1005和1013 probe，再采全周期，复用 v3 完整22包 override。
