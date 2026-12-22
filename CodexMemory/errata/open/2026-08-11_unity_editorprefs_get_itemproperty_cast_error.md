# PowerShell 读取 Unity EditorPrefs 注册表时类型转换报错

- 日期：2026-08-11
- 场景：查询 MCP for Unity 的 EditorPrefs。
- 错误：`Get-ItemProperty` 枚举整个 `Unity Editor 5.x` 键时，对若干 64 位值重复报 `Int64` 到 `Int32` 转换错误，并产生大量噪音。
- 影响：目标 MCP 值虽部分显示，但命令失败且输出失控。
- 教训：不要枚举 Unity EditorPrefs 整键；改用 `reg query ... /f <精确前缀>`，字符串值按 Unity 的 `_h<djb2-xor>` 后缀和 `REG_BINARY` 格式定点处理。

- 再犯 2026-08-18：读取Unity Editor 5.x整键时大量Int64到Int32转换错误且输出过量

- 再犯 2026-08-24：扫描Unity全局包缓存时在foreach循环体里直接把Get-ChildItem接管道，触发PreToolUse拦截
