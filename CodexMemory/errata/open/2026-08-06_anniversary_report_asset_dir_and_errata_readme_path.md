# 周年汇报素材目录与 errata README 路径误判

- 日期：2026-08-06
- 任务：制作 X3 皮肤分层与至尊升级汇报 HTML
- 现象：素材盘点命令误用不存在的 `至尊获取与晋升Demo\assets`，随后又误读不存在的 `errata\open\README.md`，两次命令返回路径不存在。
- 根因：未先枚举目录就沿用惯用子目录名；同时忽略了 errata README 实际位于 `errata\README.md`。
- 处理：先枚举父目录确认实际为 `至尊获取与晋升Demo\_assets`；errata 格式改从 `C:\ADHD_agent\CodexMemory\errata\README.md` 读取。后续对可选素材目录先 `Test-Path`/枚举再批量读取。
- 复发：收口时又直接读取主方案目录下并不存在的 `_目录说明.md`；实际只有 Demo 子目录含该文件。已改为新建主方案统一入口，后续可选说明文件同样先枚举或 `Test-Path`。
- 状态：open

- 再犯（由 2026-08-06_native_css_long_line_patch_mismatch.md 合并，2026-08-11）

- 再犯（由 2026-08-07_demo_rg_quoting_and_errata_readme_path.md 合并，2026-08-11）

- 再犯（由 2026-08-10_memcard_html_cleanup_rg_quote_and_errata_path.md 合并，2026-08-11）

- 再犯（由 2026-08-11_x3_memcard_helper_path_and_errata_readme.md 合并，2026-08-11）
