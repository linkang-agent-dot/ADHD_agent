# CollectCard原生任务跳转需限定GameApp命名空间

- 日期：2026-12-08
- 现象：Unity编译报告 CS0103 GameApp 找不到。
- 根因：官方任务SlotItem已有using Logic，CollectCard Festival partial没有，其他partial中的using不跨文件。
- 处理：使用Logic.GameApp与Logic.FunctionJump并重跑真实增量编译。
- 状态：已修正
