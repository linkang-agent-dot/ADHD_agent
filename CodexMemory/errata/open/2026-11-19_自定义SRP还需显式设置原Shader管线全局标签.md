# 自定义SRP还需显式设置原Shader管线全局标签

- 日期：2026-11-19
- 现象：v4原生UniversalForward绘制后仍粉，probe.globalRenderPipeline为空；asset属性不是运行时全局设置
- 根因：遗漏URP构造函数设置Shader.globalRenderPipeline的步骤
- 处理：按URP原源码在构造/绘制时设置UniversalPipeline；v5取60原生帧、v6六原根420帧全部0粉；同时保留原pass绘制，二者缺一不可
- 状态：已修正
