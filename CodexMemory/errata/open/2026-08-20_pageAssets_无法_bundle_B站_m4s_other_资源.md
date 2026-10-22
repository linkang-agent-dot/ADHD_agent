# pageAssets 无法 bundle B站 m4s other 资源

- 日期：2026-08-20
- 现象：已识别 B站音视频 m4s，但 bundle 按 assetIds 返回 unsupported asset kinds
- 根因：B站分离流在清单中归类为 other，而 pageAssets 仅支持导出 font/image/stylesheet/video
- 处理：停止使用 bundle；如确需核对原话，使用已观察到的官方流 URL 只读下载或依赖公开视频语音与评论交叉验证
- 状态：已修正
