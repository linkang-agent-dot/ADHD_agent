# X3 媒体验图：直接调用 ImageMagick 失败

- 日期：2026-08-10
- 场景：核对柳柳至尊 UI 透明 PNG 的尺寸与通道。
- 现象：PowerShell 调用 `magick identify`，系统提示 `magick` 不是可识别的命令。
- 根因：当前 Windows 环境未安装 ImageMagick，执行前也没有先做 `Get-Command magick` 能力探测。
- 影响：仅尺寸/通道补充检查失败；媒体 worker 自带的透明度验证已成功，不影响生成产物。
- 修正：后续先 `Get-Command magick -ErrorAction SilentlyContinue`；不可用时改用 PowerShell `System.Drawing.Bitmap` 读取 Width/Height/PixelFormat，透明度仍以 x3-media worker 的验证结果为准。

- 再犯 2026-08-13：检查 PNG 元数据时假设 magick 可用，PowerShell 报命令不存在

- 再犯 2026-08-14：尝试用 magick identify 检查 PNG 尺寸与 Alpha，命令不存在。

- 再犯 2026-08-14：为读取PNG通道直接调用magick，当前环境未安装导致命令失败

- 再犯 2026-08-14：对GRFal返图读取PNG alpha统计时，PowerShell提示magick命令不存在。

- 再犯 2026-08-14：返图尺寸测量调用magick identify但本机无magick命令，文件被错误命名为无尺寸后缀

- 再犯 2026-08-14：运行 magick identify 测量返图尺寸时报命令不存在

- 再犯 2026-08-14：执行 magick identify 读取返图尺寸时报命令不存在

- 再犯 2026-08-14：在Windows环境调用magick identify批量读取纪念卡PNG尺寸，命令不存在，整批产生错误输出。

- 再犯 2026-08-17：magick identify 报命令不存在

- 再犯 2026-08-17：运行 magick identify 读取返图尺寸时命令不存在

- 再犯 2026-08-19：执行 magick -version 报命令不存在，后处理改用 Pillow。

- 再犯 2026-08-20：执行 magick -version 报命令不存在，无法直接生成主城皮肤联系表

- 再犯 2026-08-20：检查皮肤PNG透明通道时直接调用magick，命令不存在导致整组检查中断

- 再犯 2026-08-20：执行 magick identify 检查返图尺寸时命令不存在

- 再犯 2026-08-20：执行 magick -version 返回 CommandNotFoundException

- 再犯 2026-08-20：尝试用 magick 生成透明视频验收拼图时命令不存在。

- 再犯 2026-08-20：检查凌霜PNG通道时直接调用magick identify，系统提示命令不存在。

- 再犯 2026-08-21：执行 magick -version 报命令不存在

- 再犯 2026-08-21：执行magick identify时报命令不存在

- 再犯 2026-08-21：执行magick identify读取返图尺寸时报命令不存在。

- 再犯 2026-08-21：在Windows媒体worker中调用magick失败，命令不存在。

- 再犯 2026-08-21：调用magick identify测量返图尺寸时报命令不存在

- 再犯 2026-08-27：magick identify 被 PreToolUse hook 拦截

- 再犯 2026-08-27：媒体任务用 magick identify 检查PNG模式时报命令不存在

- 再犯 2026-08-28：调用magick identify被PreToolUse拦截，机器未安装ImageMagick。

- 再犯 2026-08-31：调用magick identify被PreToolUse拦截

- 再犯 2026-09-01：执行magick identify读取图片尺寸时被PreToolUse拦截，本机未安装ImageMagick。
