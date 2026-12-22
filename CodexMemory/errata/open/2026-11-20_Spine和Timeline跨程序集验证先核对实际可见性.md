# Spine和Timeline跨程序集验证先核对实际可见性

- 日期：2026-11-20
- 现象：2009宿主首次编译CS0122，AnimationReferenceAsset.skeletonDataAsset受保护、ActivationPlayableAsset内部类不能在宿主程序集typeof。
- 根因：沿序列化字段名猜外部API可访问性，没有先看官方当前声明。
- 处理：核对真实源码后用公开SkeletonDataAsset getter；内部真实ActivationPlayableAsset按GetType().FullName精确核验，不造空类、不改SDK访问级别。失败R9日志保留，R9b单独输出重编。
- 状态：已修正
