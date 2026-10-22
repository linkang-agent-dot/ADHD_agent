# Media worker PowerShell secret interpolation blocked

- 日期：2026-08-07
- 任务：x3-media worker 下载并后处理 GRFal 视频
- 现象：将 bearer token 读入 PowerShell 变量并内插到 `Authorization` 请求头的整段命令被工具策略拒绝；随后误读了不存在的 `errata/open/README.md`；将 ffmpeg 后处理与 `Remove-Item` 清理合并成一条命令、以及单独删除明确的临时文件，均被策略拒绝。
- 根因：命令文本包含敏感令牌拼接模式，触发执行策略；errata README 的真实位置是 `errata/README.md`；带覆盖写入和删除的复合命令会被安全策略拦截。
- 处理：改用无需鉴权的内网 output URL 下载；ffmpeg 单独处理成功，临时文件因删除策略限制暂留系统 Temp；按父目录 README 记录本条。
- 状态：open

- 再犯 2026-08-25：循环拼color=c=$bg:s=1080x1920时PowerShell把$bg:s识别为带作用域变量，实际变成color=c==1080x1920。

- 再犯 2026-08-26：三底合成循环把颜色值展开错，ffmpeg收到color=c==1080x1920并失败

- 再犯 2026-08-26：color=c==... 被解析成作用域变量，FFmpeg收到 color==608x1080
