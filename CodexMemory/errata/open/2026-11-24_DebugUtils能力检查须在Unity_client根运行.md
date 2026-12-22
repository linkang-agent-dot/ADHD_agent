# DebugUtils能力检查须在Unity client根运行

- 日期：2026-11-24
- 现象：在C:\Users\linkang执行能力检查得到generic-unity缺依赖，实际HTTP preflight正常
- 根因：capabilities以cwd寻找client/.debugutils.json，未指定workdir会错判工程
- 处理：在C:\x3-project\client重跑，editor_http available且无action_required；不安装或修改已有桥
- 状态：已修正
