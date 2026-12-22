# yt-dlp 仅作为 Python 模块存在却误用裸命令

- 日期：2026-08-11
- 任务：抖音 DY-0005 单条下载验证
- 现象：版本探测已显示应使用 `python -m yt_dlp`，随后下载仍调用裸 `yt-dlp`，PowerShell 报命令不存在。
- 根因：探测分支结果没有固化为后续统一调用入口。
- 处理：本轮后续全部改用 `python -m yt_dlp`；自动脚本应在开头解析并保存 executable route，禁止探测后重新猜命令名。
- 状态：已修正

- 再犯 2026-08-15：直接调用yt-dlp命令报未识别，但python -m yt_dlp --version正常。

- 再犯 2026-08-31：通过powershell -Command执行含.Name和多变量的脚本时变量被外层解释，造成.Name命令错误；另一次搜索夹带未验证Path目录导致rg失败
