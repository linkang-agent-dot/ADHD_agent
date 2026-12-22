# X3 项目宽范围 rg 扫描卡住

- 日期：2026-08-11
- 场景：排查 Unity MCP Editor 侧连接配置时，在 `client/ ProjectSettings/ Packages/ .claude/` 上做宽范围全文扫描。
- 错误：即使排除了部分生成目录，命令仍超过 90 秒无输出，只能终止。
- 影响：没有修改业务文件，但延误了连接排查。
- 教训：X3 仓库查 Editor 插件配置应先按文件名、进程命令行和已知 Packages/ProjectSettings 入口定点搜索；不要从 `client` 根目录做宽范围全文扫描。
- 后续防线：先 `rg --files <窄目录> | rg <关键词>`，再只对命中的少量文件 `rg -n`。

- 复核：LESSONS 已收录，计入再犯（2026-08-14 周蒸馏）
