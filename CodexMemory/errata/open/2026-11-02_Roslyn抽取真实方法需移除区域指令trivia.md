# Roslyn抽取真实方法需移除区域指令trivia

- 日期：2026-11-02
- 现象：玫瑰隔离源码探针首次动态编译报CS1038缺endregion
- 根因：MethodDeclaration.ToFullString带入区域trivia，抽取的方法子集不保证region成对；已有10月30日先例使用过滤但首轮漏用
- 处理：沿用已验证方法，抽取后仅剔除region和endregion行，方法体不改；15项真实源码探针通过
- 状态：已修正

- 再犯 2026-11-02：首次隔离Roslyn探针编译缺ErrorCode/Key命名空间及残留region
