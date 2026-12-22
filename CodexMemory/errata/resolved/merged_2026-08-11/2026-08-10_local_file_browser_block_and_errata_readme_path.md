# 本地 file URL 被浏览器策略拦截 + errata README 路径误判

- 日期：2026-08-10
- 任务：梳理 X3 纪念卡升级 Demo 所需美术/UI 资源
- 现象：Browser 对 `file:///C:/.../02_X3_纪念卡升级反馈Demo.html` 导航返回 URL policy blocked；随后按 AGENTS 文案读取 `errata/open/README.md` 又报文件不存在；一次 `rg --files ... | rg ...` 零匹配因组合命令末段退出码 1 被包装成失败；首次派 `task-checker` 时同时用了 `fork_turns=all` 与 agent type override，被协作工具拒绝。
- 根因：浏览器安全策略不允许访问本地 `file://`；errata 的实际说明文件位于 `CodexMemory/errata/README.md`，不在 `open/` 下。
- 处理：停止浏览器绕道，改用本地文件只读解析与已有参考图检查；通过 `rg --files` 定位并读取实际 README；后续零匹配搜索改为显式吞掉预期的 exit 1 或使用 PowerShell 对结果判空；角色覆盖型子代理改用有限历史 fork。
- 状态：open

- 再犯 2026-08-13：rg --files -g AGENTS.md 零命中返回 exit 1，Promise.all 将整组资料读取判失败

- 再犯 2026-11-17：Kingshot已完成报告但README主推荐段和可得性仍称未找到可读配置

- 再犯 2026-11-19：rg读取不存在的resource_hub_template.html
