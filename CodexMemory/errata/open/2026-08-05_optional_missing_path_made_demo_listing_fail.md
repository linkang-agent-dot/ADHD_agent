# 必需目录与可选目录混查导致已取得结果仍标失败

- 日期：2026-08-05
- 任务：定位挖孔参考 Demo
- 现象：第一条 `Get-ChildItem` 已成功列出 KB 内三份 Demo，第二条尝试读取可选的 `C:\x3-project\AIDocs\dig-keys\interactive-demo` 因路径不存在，使整次调用 exit 1。
- 根因：将已知必需目录与未经验证的可选仓库目录放在同一命令，且没有先 `Test-Path` 分流。
- 处理：后续直接使用已确认存在的 `挖孔竖屏交互demo_v02_单文件版.html`；可选路径一律先单独解析存在性，不再影响主查询退出码。
- 复发：2026-08-07 本次 GM 下发准备时，把读取 `send_gm.py` 与读取未经确认存在的 memory `index.md` 放在同一命令；脚本内容虽已取得，整次调用仍因后者不存在而 exit 1。已拆开处理；以后可选文件先 `Test-Path`，不与必需读取串在同一调用。
- 状态：open

- 再犯 2026-08-13：探测 du/gdu 是否安装时无结果，shell_command 因最终退出码 1 报失败。

- 再犯 2026-08-15：直接拼接缓存路径导致 Get-Content 路径不存在

- 再犯 2026-08-20：为查GitLab project id，把不存在的 .gitlab-ci.yml 与 .gitmodules 直接作为 rg 路径，导致命令 exit 1

- 再犯 2026-08-24：ffmpeg 写 C:\x3-project\client\AIDocs\city_skin_poc 失败 No such file or directory

- 再犯 2026-08-31：读取 ui-helper-facade-client.md 时直接拼到 client/AIDocs，路径不存在。

- 再犯 2026-10-29：将 x3-docs 项目 ID 猜成 2860，GET MR 5 返回 404

- 再犯 2026-11-06：只读Get-ChildItem旧A WT下temp_dev报路径不存在

- 再犯 2026-11-19：八款索引主城列表已输出后，后续活动参考行无project键而KeyError。

- 再犯 2026-11-20：StoreHouseModule.cs不存在，StoreHouseModule实际在缓存Lua
