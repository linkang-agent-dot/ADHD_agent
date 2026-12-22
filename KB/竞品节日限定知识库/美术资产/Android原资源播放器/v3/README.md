# LA 四款原 world Android 播放器 v3

用途：沿黑鸦 v2 已实测的 Android GLES3 路线，给其余三款加载各自完整原 world prefab / Timeline / 粒子。**v3 已交源码和完整配置，尚未编译或真机运行。** 黑鸦 v2 的 128 帧成功来自主对话回报，不代表其余三款已通过。

## 主对话现在怎么用

1. 将 `scripts/android_original_preview/v3/OriginalBundlePlayer.cs` 作为原 Runtime 文件的备选更新复制到主对话控制的工程；同命名空间、同类名，不能和旧版同时编译。Builder 不需改，仍使用黑鸦内置默认配置。
2. 主对话编译 APK，设备组用下方任一**完整** JSON 覆盖新 viewer 的 `persistentDataPath/request.json`。不要仅传部分字段。
3. 先看本 root 的 probe：真实 GLES3 / Gamma、22 包、对应组件数量、Timeline 名和周期、材质 Shader 支持、绑定和粒子 ownership。probe 失败保留诊断，不硬渲染。
4. 全周期完成后回收 `completion.frames_relative_dir` 和 `frames.jsonl`，再编码并目视检查完整主体、动画和配套粒子。`game_presentation_accepted` 保持 false，等待主对话验收。

| 游戏皮肤 | 完整 override | 粒子 / PSRenderer | Animator | Director / SkinnedMesh / MeshRenderer | 原 Timeline | 原周期 / 12fps帧数 |
|---|---|---:|---:|---|---|---|
| 诡奇小屋 1005 | [1005_诡奇小屋_cycle.json](1005_诡奇小屋_cycle.json) | 19 / 19 | 1 | 1 / 1 / 0 | 16guiyixiaowu | 13.333333333333334s / 160 |
| 黑鸦堡垒 1002 | [1002_黑鸦堡垒_cycle.json](1002_黑鸦堡垒_cycle.json) | 5 / 5 | 1 | 1 / 1 / 0 | 08shuishanghuati | 10.666666666666666s / 128 |
| 幻想之城 1013 | [1013_幻想之城_cycle.json](1013_幻想之城_cycle.json) | 36 / 36 | 3 | 1 / 1 / 0 | 17huanxiangzhicheng_Timeline | 10s / 120 |
| 惊魂号 1017 | [1017_惊魂号_cycle.json](1017_惊魂号_cycle.json) | 26 / 26 | 1 | 1 / 1 / 0 | 18haidaochuan_skinTimeline | 17.26385436939698s / 208 |

四份均包含同一份原 manifest 的完整 22 包、原 bundle SHA256，默认 `captureRequested=true`、`captureMode=cycle`、2048、12fps、原世界默认 `cameraDistance=100`。需要原游戏允许近景时可由主对话把 distance 改成 50，角度依旧使用原公式 35°；不得任意拟合角度。

## 精确选择与证据

`prefabPath` + **字符串** `rootPathId` 必须同时命中源内四项精确允许表；兼容旧默认配置的 `rootAssetPath`。UI、GPU root、未知 root 或错配路径/ID 都不通过。匹配后 bundle、Timeline 名/周期和期望组件计数取代码中的原表，外部 `expectedRoot` 只是可读镜像，不决定验收阈值。

- 路径、根 PathID、完整子树计数来自 `美术资产/LA_游戏展示资源链/LA_四款_游戏展示装配.json`。
- 四个 root 均与 `D:\gamelab_cache\la_display_awm_20261117\manifest.json` 的 `world_map` 项核对，所有大 PathID 作为字符串输出。
- 精确表导出：[exact_world_roots.json](exact_world_roots.json)。C# diff：[OriginalBundlePlayer.patch](OriginalBundlePlayer.patch)。静态检查：[静态核验.json](静态核验.json)。
- `prepare_v3.py` 可重建表、配置和 diff；只写本 v3 源与本目录，读取上面两份来源。

## 不变的原播放机制

沿用 v2 的完整周期和最后帧时长语义：采样 `t=i/fps`，最后一帧仅持有到原 Director duration。惊魂号第 208 帧起点 17.25s，末帧持有 **0.013854369396980815s**，不补整帧或伪造循环。

Timeline 管理的粒子不重复手动 Simulate；环境粒子固定本段随机 seed 后增量推进。原根和所有子级 TRS、原材质/Shader/贴图、Timeline 绑定、原 WorldScene globals、Gamma、固定世界相机、环境光保持 v2。未加载地形、游戏 UI、后处理，仍属原资源组合诊断，不能直接冒称完整游戏实机。

## 本轮验证与范围

静态核对通过：4 个精确 root、各配置 22 包且 JSON 严格可解析、原 manifest 路径/ID/bundle 对齐、全周期帧数纯函数与 v2 原文一致、完整 diff 可审。未启动 Unity、未接管设备；未修改 v1/v2、Builder、D 工程、图库或原包。下一步由主对话复制并编译 v3，再让设备组逐款取 probe/全周期。

## 接管决策

采用精确四 root 配置，原因是幻想之城 Animator3、各款粒子数量和周期明显不同，固定黑鸦参数会错误阻断或误验。保留原 Timeline 驱动，拒绝静态模型转圈、替换 Shader 或人工淡化闭环。换皮只更换本目录完整 override 中的明确 root 选择；不改播放骨架。后续新增款式必须先补原 root / 子树计数 / Timeline 名和周期证据，再扩允许表。
