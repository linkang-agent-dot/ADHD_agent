# Timeline名称必须取原序列化m_Name不能按prefab名推测

- 日期：2026-11-20
- 现象：2008 R6原生已真实初始化4.2.43 SkeletonAnimation和BoneFollower，随后Timeline精确名称检查失败，未采帧。
- 根因：生成RootSpec.timelineName时按prefab名硬写shijie_zhongqiujie，原MonoBehaviour.m_Name实际为shijie_zhongqiujie_Timeline。
- 处理：从既有原组件审计JSON直接读取TimelineAsset.data.m_Name生成R7元数据，严格检查不放宽；补实际类型/名称诊断。原SDK和游戏bundle不改，失败输入保留，手机已卸载归还。
- 状态：已修正
