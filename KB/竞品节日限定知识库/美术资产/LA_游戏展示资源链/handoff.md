# LA 原包展示链子任务交接

结论：已取得四款真实 UI / 世界根、单根粒子挂点与完整 Timeline 装配参数；世界相机源参数已核。UI 专用镜头和完整运行时视觉仍未验，不报完整展示完成。

实际改动：只新增本目录的装配 JSON、静态核验、README / 本交接，以及 `scripts/la_display_*` 只读解析脚本。下载与大数据在 `D:\gamelab_cache\la_display_chain_20261117\`；共享图库 / 主索引 / 原包 / Editor 未改。

验证：4款、8根、目标子树闭合、四 Timeline 图无解析错误、每个 context 86 ParticleSystem、strict JSON 重读六项 PASS。四周期为黑鸦10.6667秒、诡奇13.3333秒、幻想10秒、惊魂17.26385秒。

未决：UIModelPreview 专用 Camera / UI Root 缩放运行值；22包与实机资源1.0.789同版绑定；原材质 / Shader 的真实运行效果；完整组合 GIF。现成成品 Unity/Prefab 是静态替身，粒子与 Director 均为0，不能当动态还原。

主对话下一步：读取 `LA_四款_游戏展示装配.json`；在已授权的隔离运行环境中加载完整原根与22依赖，按原 Director 绑定/原时间轨播放，不使用静态导出替代动态根。实际世界 camera FOV10，默认距离100对应44.375°，同步 `_worldCamAngle`；UI Camera 未核时不要套用世界镜头冒认。由真机组补 UI 镜头与当前热更版画面，再交图库。

## 平台补核交接

正式证据 `Shader与Timeline平台核查.md/.json` 已新增，JSON含源 Lua / 原GLES编译文本 / 正确108 APK的SHA256与确切路径。四 Timeline 图只依赖标准 Unity.Timeline 的五类，不需给普通根编造自定义脚本；144个原Shader对象只有GLES3Plus/Vulkan编译码，53个目标材质引用已解析。普通8根没有AOTMain组件，另一个_world_gpu才需要GpuInstancingSyncBonePos与动画纹理驱动。

正确108 base.apk内globalgamemanagers独立核实m_ActiveColorSpace=0（Gamma），成员SHA在报告。WorldScene原Shader globals、白色Flat ambient / fog关闭、_worldCamAngle以度为单位已交Android源码组。IH dissolve/trail没有发现额外游戏业务global，保留原材质与粒子顶点流即可，不新造Shader。矩阵研究已按主对话要求停止延伸；Android GPU支持、实际Timeline播放和最终完整画面仍待主线验证。本子任务只读源并写独占文档，没有启动Editor或占设备。
# 补充：1005/1013 材质槽核查

本阶段原包静态核查正式证据：`1005_幽灵空材质槽核查.md/.json`、`1013_原生空材质容器核查.md/.json`。

1005的7个幽灵是原生仅拖尾渲染：renderMode=None(5)，TrailModule启用、主材质源null、trailMaterial是16_linhun_01/IH/IH_trail，22包闭包已含依赖并复核源SHA。1013不同：4个原null主槽均Billboard(0)、trails关闭，3个原Renderer禁用，xulipao父Renderer启用但Emission源禁用；动态手动Emit未核，不能一概忽略。播放器组已收到，不改原资源、不关闭整套PS。

