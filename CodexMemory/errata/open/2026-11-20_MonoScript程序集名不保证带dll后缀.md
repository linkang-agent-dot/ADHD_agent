# MonoScript程序集名不保证带dll后缀

- 日期：2026-11-20
- 现象：SS Sorting字段审计断言程序集字符串失败，实际源记录Assembly-CSharp-firstpass无后缀
- 根因：未先检查原字段就按Cpp2IL目录名假定MonoScript程序集带dll
- 处理：已核原字段全4个无后缀，严格按原assembly identity去可选dll末尾后匹配，不放宽类名或命名空间
- 状态：已修正
