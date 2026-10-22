# Chrome dump-dom 未取得动态分享页高度

- 日期：2026-08-12
- 任务：批量导出 D1-D7 分享图
- 现象：脚本预期标题包含 SHARE_HEIGHT，但 dump-dom 未匹配，首日即中止
- 根因：本机 Chrome 在 PowerShell 捕获 `file URL + share 参数` 的 `--dump-dom` 输出时返回空串，动态标题高度无法作为稳定接口。
- 处理：改用自包含 HTML 的纯英文临时路径，以预设视口逐日渲染，再通过图片尺寸与逐张视觉检查收口。
- 状态：已修正
