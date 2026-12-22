# 离线Unity宿主新增embedded UGUI须启用包解析

- 日期：2026-11-20
- 现象：R5首次编译报UnityEngine.UI/MaskableGraphic不存在，UGUI原包和asmdef引用均在D工程，但没有packages-lock。诊断曾直接读取不存在的lock路径。
- 根因：延用了纯内置模块宿主的-noUpm，新增embedded包未解析；缺省输出路径仍须先Test-Path。
- 处理：保留失败R5日志，另建R5b输出，仅移除-noUpm以解析本地embedded UGUI，UPM缓存仍定向D；不改官方Spine源码，后续可选文件先验证。
- 状态：已修正
