# Start-Process Wait等待Unity编译器驻留子进程挂住

- 日期：2026-11-20
- 现象：独立SS批处理Unity编译退出1后wrapper仍等待，编辑器进程已消失
- 根因：Start-Process -Wait等待整个子进程树，Roslyn共享VBCSCompiler驻留
- 处理：核NDK偏好与启动前完全一致，只停自己92680 wrapper；不动共享Compiler/桌面Unity；新launcher用进程对象WaitForExit
- 状态：已修正
