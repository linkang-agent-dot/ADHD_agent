# 稀疏Unity提交引用UPM脚本缺PackageCache导致GUID拦截

- 日期：2026-10-31
- 现象：黑金礼包正常commit被Gradient2脚本GUID45fac拦截，DK检查因未检出skill脚本降级
- 根因：隔离WT未经过Unity包解析，缺Library/PackageCache；GUID属于HEAD已声明com.tfw.unity-ui-extensions2.2.7，主工程同版Gradient2.cs.meta实际存在，不是新悬空引用。最初只检出hooks/scripts，缺DK校验器
- 处理：读取主工程共享GUID索引定位，核HEAD manifest版本和真实meta；只镜像同版本UPM包到WT被忽略Library缓存，sparse补displaykey校验脚本，不改28份已验文件、不跳hook，重新普通提交
- 状态：已修正

- 再犯 2026-11-09：3740新Shop从TaskTemplate复制的标题渐变组件在pre-commit被GUID闸拦截。

- 再犯 2026-11-23：4078冲突接手时QA回归脚本读不到，HEAD仍含6文件；此前sparse新增hooks/scripts但未将新提交qa目录列入投影

- 再犯 2026-12-03：原生复用组件在 Unity 中无缺失引用，但提交时 hook 无法解析 Gradient 和 Gradient2 的 GUID。
