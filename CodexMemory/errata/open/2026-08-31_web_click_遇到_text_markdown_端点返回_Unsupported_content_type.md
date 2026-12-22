# web click 遇到 text/markdown 端点返回 Unsupported content-type

- 日期：2026-08-31
- 现象：web 工具点击 Atlas H3 Developer 模型页时返回 Internal Error 400 Unsupported content-type: text/markdown
- 根因：目标页面以 text/markdown 响应，web click 抓取器不支持该 content-type
- 处理：改用模型目录与定价页的已抓取结构化信息交叉核对，不把 click 失败误判为页面不存在
- 状态：已修正
