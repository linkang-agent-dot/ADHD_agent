# X3 视频落库被播放器占用

- 日期：2026-08-11
- 场景：将提亚马特新版 `_0/_1` 待机视频替换进 `x3-project/dev_festival`。
- 错误：`siren_purple_tiamat_pirate_1.mp4` 仍被此前打开的播放器占用，`Copy-Item` 报文件正在使用；随后压缩脚本对旧 `_1` 生成 `_compressing.mp4`，但 `os.replace` 因目标锁定再次失败。
- 影响：`_0` 已正确替换并压缩；`_1` 尚未替换，目录留下 `_1_compressing.mp4` 临时文件，提交前必须明确清理。
- 纠正：落库前先关闭由本任务启动的播放器并验证目标文件可写；复制成功后再逐个调用压缩脚本；每一步失败立即停止，不继续处理同一目标。
- 验收：核对 `_0/_1` 各自 SHA/ffprobe；确认不存在 `*_compressing.mp4`；暂存区仅含 `_0/_1` 两个正式视频。
- 诊断绕道：首次内联 Restart Manager C# 时把 here-string 直接管给 `Add-Type`，PowerShell 未绑定 `TypeDefinition` 而失败；正确写法是先赋给变量，再显式 `Add-Type -TypeDefinition $source`。复杂内联诊断必须显式传参，避免依赖管道绑定。
- 用户停止 Play Mode 后再次独占写测试仍失败，说明 Unity 的 VideoPlayer/预览资源可能在退出 Play 后继续持有文件句柄；不能把“已停止播放”等同于“文件已解锁”。必须以独占写测试为准，必要时关闭 Unity Editor 本体。
