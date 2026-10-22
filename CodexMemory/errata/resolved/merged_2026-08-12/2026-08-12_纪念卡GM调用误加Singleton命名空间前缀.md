# 纪念卡GM调用误加Singleton命名空间前缀

- 日期：2026-08-12
- 任务：运行通用纪念卡重置GM
- 现象：保留反引号后仍TypeAccessException，类型名为TFW.Singleton1；GM未执行
- 根因：项目Singleton泛型类型位于全局命名空间，程序集是TFW.Common；正确AQN不带TFW.前缀。上一条将失败归因于PowerShell仅解释了第一次字符串损坏，未覆盖第二个类型事实
- 处理：使用Singleton1[[GMDebug.GMDebug, GameMainLogic]], TFW.Common调用；保留单引号避免反引号损坏
- 状态：open
- 强制新建理由：true
