# PowerShell New-Object 未求值枚举参数导致 Bitmap 构造失败

- 日期：2026-08-14
- 现象：New-Object System.Drawing.Bitmap 540,960,[PixelFormat]::Format24bppRgb 把枚举表达式当字符串，Bitmap 为 null 并引发后续连锁报错。
- 根因：New-Object 的位置参数未按预期求值静态枚举表达式。
- 处理：改用 [System.Drawing.Bitmap]::new(540,960,[System.Drawing.Imaging.PixelFormat]::Format24bppRgb)，并在后续调用前确认对象非空。
- 状态：已修正

- 再犯 2026-08-17：New-Object Bitmap 接收 Resolve-Path 的 PathInfo，构造失败并连锁除零

- 再犯 2026-08-21：用 New-Object System.Drawing.Bitmap 传 PixelFormat 静态枚举时被当作字符串，导致整段图像后处理失败。

- 再犯 2026-08-25：Add-Type编译使用System.Drawing.Bitmap失败，提示类型转发到System.Drawing.Common

- 再犯 2026-08-28：用 New-Object System.Drawing.Bitmap 540,960,[PixelFormat]::Format32bppArgb 时把枚举表达式当字符串，导致 Bitmap 创建失败并连锁空对象错误。

- 再犯 2026-08-31：用New-Object System.Drawing.Bitmap传PixelFormat静态枚举时被当成字符串，导致后续图像后处理全链路空对象报错

- 再犯 2026-08-31：New-Object System.Drawing.Bitmap 1080,1920,[PixelFormat]::Format32bppArgb 将枚举表达式当字符串，导致画布创建失败
