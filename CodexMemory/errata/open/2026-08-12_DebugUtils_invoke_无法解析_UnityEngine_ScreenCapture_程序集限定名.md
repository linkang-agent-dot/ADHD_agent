# DebugUtils invoke 无法解析 UnityEngine.ScreenCapture 程序集限定名

- 日期：2026-08-12
- 现象：以 UnityEngine.ScreenCapture, UnityEngine.CoreModule 调用截图时报 TypeAccessException。
- 根因：当前 ReflectionDispatcher 的类型解析表不接受该 Unity 引擎程序集限定名。
- 处理：改用 eval 加 UnityEngine using 调用截图；若仍不支持，再通过已有 Editor-only probe 暴露窄截图方法。
- 状态：已修正

- 再犯 2026-08-14：invoke FrostCraftingFeatureInstaller 返回 TypeAccessException 无法解析类型。

- 再犯 2026-08-20：按CoreModule解析ScreenCapture报TypeAccessException

- 再犯 2026-08-26：Unity HTTP invoke 用 UnityEngine.ScreenCapture, UnityEngine.CoreModule 报 TypeAccessException

- 再犯 2026-08-26：ScreenCapture invoke 使用 UnityEngine.CoreModule 后 TypeAccessException

- 再犯 2026-08-27：以 UnityEngine.ScreenCapture, UnityEngine.CoreModule 调用截图，MCP 报 TypeAccessException

- 再犯 2026-08-28：用 UnityEngine.ScreenCapture, UnityEngine.CoreModule 调 CaptureScreenshot，MCP 报 TypeAccessException 无法访问类型。

- 再犯 2026-08-31：invoke UnityEngine.ScreenCapture, UnityEngine.CoreModule 返回 TypeAccessException 无法解析类型
