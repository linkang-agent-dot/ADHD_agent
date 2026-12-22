# Unity Mono ARMv7构建也先检查Android NDK

- 日期：2026-11-17
- 现象：独立D盘原资源播放器Mono ARMv7已编译Timeline，但Android构建被CheckAndroidNDK以NDK not found挡住
- 根因：ABI与Mono可用不等于完整工具链可用，Unity2022.3还会执行NDK前置检查
- 处理：不盲重试；核官方版本与SHA后仅在D准备portable NDK，构建过程临时指定并finally恢复NDK偏好，所有依赖齐备再启动单batch
- 状态：open
