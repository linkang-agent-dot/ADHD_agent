# UnityPy全局container隐式追外部依赖遍历用户目录

- 日期：2026-11-19
- 现象：十款主城审查卡住，faulthandler显示fsspec.walk经ContainerHelper.parse_preload_table
- 根因：env.container构造全局索引自动deref外部预加载引用，字节流环境默认根为当前用户目录
- 处理：改为直接读原AssetBundle.m_Container和本文件对象表，仅按FileID0解析精确root；外部引用标缺口，不隐式遍历
- 状态：已修正
