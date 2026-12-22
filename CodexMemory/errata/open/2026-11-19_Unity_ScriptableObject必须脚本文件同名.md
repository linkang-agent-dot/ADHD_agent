# Unity ScriptableObject必须脚本文件同名

- 日期：2026-11-19
- 现象：LW独立构建日志No script asset for LwNativePipelineAsset，asset的m_Script为0，尚未发真机
- 根因：把RenderPipelineAsset类与RenderPipeline实现放在后者命名的.cs中
- 处理：文件改LwNativePipelineAsset.cs，并在Build中检验MonoScript.FromScriptableObject非空；旧构建不交付
- 状态：已修正
