# Unity序列化动画参数按原typetree字段读取

- 日期：2026-11-17
- 现象：DW加载契约脚本假设存在m_AnimationClipSettings导致KeyError
- 根因：混用了Unity编辑器动画设置接口名与原二进制AnimationClip类型树，原数据位于m_MuscleClip
- 处理：按本轮原typetree读取m_MuscleClip.m_StartTime/m_StopTime/m_LoopTime并原SHA验证，不用猜字段兼容兜底
- 状态：已修正
