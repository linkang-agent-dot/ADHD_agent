# Unity Mono 4.5 csc缺Encoding.CodePages依赖

- 日期：2026-08-17
- 现象：直接运行MonoBleedingEdge\lib\mono\4.5\csc.exe无法加载System.Text.Encoding.CodePages
- 根因：该csc所在目录不含Roslyn完整运行时依赖
- 处理：改用MonoBleedingEdge\lib\mono\msbuild\Current\bin\Roslyn\csc.exe
- 状态：已修正

- 再犯 2026-08-17：msbuild Roslyn csc.exe直接由Windows启动仍缺System.Text.Encoding.CodePages

- 再犯 2026-08-17：mono.exe运行csc因System.Native缺失崩溃

- 再犯 2026-08-20：直接用 Unity csc 编译 EditMode 测试，只加 NUnit 引用，先报 mscorlib/System.Object 未导入，无法形成目标失败证据

- 再犯 2026-11-23：4078重测开工探测使用typeof(GameBoot)，真实类型不在全局命名空间，Roslyn报类型找不到
