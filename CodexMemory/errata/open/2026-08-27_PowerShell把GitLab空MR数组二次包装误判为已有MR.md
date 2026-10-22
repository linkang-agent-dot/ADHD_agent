# PowerShell把GitLab空MR数组二次包装误判为已有MR

- 日期：2026-08-27
- 现象：GET opened MR实际返回System.Object[] Count=0，但用 @(Invoke-RestMethod ...) 后被当成Count=1并取到空iid
- 根因：Invoke-RestMethod对空JSON数组已返回空Object[]，外层@()在该运行时把它作为单一对象包装
- 处理：保留Invoke-RestMethod原返回值，直接检查其.Count；仅在Count大于0时索引
- 状态：已修正
