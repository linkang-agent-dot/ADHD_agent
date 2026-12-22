# v3 交接

- **结论**：四个 LA 普通 world root 的最短配置化源码和四份完整 override 已可供主对话复制编译；v3 编译、真机未验。
- **实际改动**：仅 `scripts/android_original_preview/v3/OriginalBundlePlayer.cs` 与本目录。精确 path+字符串 PathID 表、各 root 的 PS/PSRenderer/Animator/Director/Skinned/Mesh 数量、Timeline 名/周期门禁、按 root 输出帧目录；全周期播放沿用 v2。
- **验证**：`静态核验.json` 为 PASS；四 root 与原装配表及 D manifest 相符，四配置均严格 JSON reload / 22 包，帧数方法与实际 v2 完全一致；diff 已生成。四款 12fps 预期 160/128/120/208 帧。未运行 Unity 或占用设备。
- **未决**：v3 未编译；三款 Shader/绑定/实际计数/粒子 ownership 是否通过须由 Android probe 证明，动态是否完整由帧及目视证明。现有 `game_presentation_accepted=false`。
- **主对话下一步**：复制 v3 唯一 Runtime 类，保留现有 Builder 和默认黑鸦配置编译；设备用本目录完整 override 逐款试 probe/全周期；按 completion 的动态路径回收。先诡奇小屋，再幻想之城、惊魂号，失败回报原 probe，不用近似效果替代。

入口与四份 JSON 见 [README.md](README.md)，精确改动见 [OriginalBundlePlayer.patch](OriginalBundlePlayer.patch)。
