# 骨基准诊断对静态Mesh误做BindPose批乘

- 日期：2026-11-19
- 现象：LastZ静止基准probe把非蒙皮Mesh空bindpose数组传入矩阵批乘，触发维度错误
- 根因：混合renderer清单未先按原类型区分SkinnedMeshRenderer和MeshRenderer
- 处理：诊断只对原SkinnedMeshRenderer执行bindpose检查，静态原件仍由实际Transform链保留
- 状态：已修正
