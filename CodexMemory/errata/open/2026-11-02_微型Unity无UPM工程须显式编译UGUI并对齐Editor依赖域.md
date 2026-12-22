# 微型Unity无UPM工程须显式编译UGUI并对齐Editor依赖域

- 日期：2026-11-02
- 现象：首轮微型Unity报UGUI与Odin框架类型缺失，原生测试尚未执行
- 根因：noUpm不加载Packages内UGUI，而依赖DLL放Editor目录导致默认运行程序集不能引用
- 处理：在隔离工程Assets内带原生UGUI源及原meta，目标控件及Probe声明Editor限定asmdef；保留首轮日志后独立重跑，不改共享工程
- 状态：已修正

- 再犯 2026-11-02：独立工程编译成功后在BurstCompilerService CompileAsync原生崩溃，尚未执行布局测量

- 再犯 2026-11-20：冻结源码已准备完成但log4net DLL依赖白名单拒绝导致编译未启动

- 再犯 2026-12-11：实际点击原生气泡后回调执行但气泡未到位，测试端启用真实 DX11 也会发生
