# GPUSkin数据资产不能套内置资源严格读取helper

- 日期：2026-11-19
- 现象：原GPUSkinningAnimator指向的239316B自定义资产用通用resolve读取时报Expected239316/read76
- 根因：该resolve仅验证过内置Mesh材质与Avatar/Clip，未对自定义Mono资产保留base-only边界
- 处理：仅对该GPUSkin资产读取原base及原始字节，先核脚本类/矩阵材质引用再逐字段解析；不放宽后称完整解析，不改业务worker
- 状态：已修正
