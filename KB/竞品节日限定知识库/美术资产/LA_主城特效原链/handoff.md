# LA 主城特效原链交接

- **结论**：2004/05原标准Timeline、2007纯PS可复用真实播放模板；2006/08/09原SkeletonData均4.2.43，不能用现成4.1系列顶上，还缺匹配Spine C#/Unity/Timeline实现。六款原源均已定位；全部未实际渲染，未补GIF。
- **实际改动**：仅本目录与 `scripts/la_aura_*`。新增六个0.5–1.97MB原小root包及已观察小依赖，总新增7,127,970字节在D；13MB shader_a复用旧缓存。未改播放器、图库、共享X3或设备。
- **验证**：六原根完整本地子树计数/零外部transform、所有原组件typetree无错；三原skel版本按二进制头核4.2.43；材质Shader引用全部解析，10Shader原GLES3/Vulkan；两JSON严格reload、PathID保留字符串。原容器多type按GameObject取根，已避免缓存字典Mesh误指。
- **未决**：匹配Spine4.2 runtime与原字段/程序集契约，UI挂载/宿主/原镜头、同热更绑定、实际Shader支持、Director.duration和完整视觉均未实测；7秒只是静态轨道末端，旧6秒只算额外截短因素。
- **主对话下一步**：沿原客户端/四城优先主线；保留本入口作后续真Timeline/PS/匹配Spine模板。当前不新排Editor/手机/大下载。根、原PPtr、精确Shader及依赖文件/SHA均在两份JSON，见README链接。
