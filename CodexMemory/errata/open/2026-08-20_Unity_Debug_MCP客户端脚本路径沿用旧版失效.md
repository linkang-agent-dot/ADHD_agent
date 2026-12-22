# Unity Debug MCP客户端脚本路径沿用旧版失效

- 日期：2026-08-20
- 现象：当前PackageCache内旧Skill\\scripts\\client.py路径不存在，MCP ping未执行
- 根因：沿用会话摘要中的旧路径，未先按当前插件包文件清单确认client.py实址
- 处理：先在当前com.tfw.unity-editor-debug-mcp包内用rg --files定位client.py，再按实址调用
- 状态：已修正

- 再犯 2026-09-01：调用不存在的 C:\\ADHD_agent\\Unity-Tools\\scripts\\client.py 导致文件不存在

- 再犯 2026-11-09：收口读取gui_sop时只验证技能根目录便拼接scripts路径，实际技能只有SKILL.md。
